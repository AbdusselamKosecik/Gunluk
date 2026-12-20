"""Zep Cloud API'sinin MiroFish'in kullandigi bolumunu yerel Graphiti + FalkorDB ile karsilar.

MiroFish resmi zep-cloud istemcisiyle buraya baglanir. Her Zep grafigi ayri bir
FalkorDB grafigidir. Is kuyrugu SQLite'ta tutulur; yeniden baslatmada kaldigi
yerden surer. Bir grafigin bolumleri sirayla islenir (Graphiti'nin onerisi).
"""

import asyncio
import json
import logging
import os
import re
import sqlite3
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any, Optional

import openai
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from graphiti_core import Graphiti
from graphiti_core.cross_encoder.openai_reranker_client import OpenAIRerankerClient
from graphiti_core.driver.falkordb_driver import FalkorDriver
from graphiti_core.edges import ENTITY_EDGE_RESERVED_KEYS
from graphiti_core.embedder.openai import OpenAIEmbedder, OpenAIEmbedderConfig
from graphiti_core.errors import NodeNotFoundError
from graphiti_core.llm_client import LLMRuntime, LLMTransport, OpenAIClient
from graphiti_core.llm_client.config import LLMConfig
from graphiti_core.llm_client.openai_generic_client import OpenAIGenericClient
from graphiti_core.nodes import EntityNode, EpisodeType, EpisodicNode
from pydantic import BaseModel, Field, create_model

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logging.getLogger("graphiti_core").setLevel(logging.WARNING)
for name in ("httpx", "httpx2"):
    logging.getLogger(name).setLevel(logging.WARNING)
log = logging.getLogger("kopru")


def env(*names: str, default: str = "") -> str:
    return next((v for n in names if (v := os.environ.get(n, "").strip())), default)


LLM_KEY = env("GRAPHITI_LLM_API_KEY", "LLM_API_KEY")
LLM_URL = env("GRAPHITI_LLM_BASE_URL", "LLM_BASE_URL", default="https://api.openai.com/v1")
LLM_MODEL = env("GRAPHITI_LLM_MODEL", "LLM_MODEL_NAME", default="gpt-6-luna")
EMB_KEY = env("GRAPHITI_EMBEDDER_API_KEY", default=LLM_KEY)
EMB_URL = env("GRAPHITI_EMBEDDER_BASE_URL", default=LLM_URL)
EMB_MODEL = env("GRAPHITI_EMBEDDER_MODEL", default="text-embedding-3-small")
MAX_COROUTINES = int(env("GRAPHITI_MAX_COROUTINES", default="5"))
MAX_ATTEMPTS = 3
CONTEXT_EPISODES = 3

# Yeniden denemenin ise yaramayacagi hatalar: gecersiz anahtar, yetki, yanlis model.
FATAL = (openai.AuthenticationError, openai.PermissionDeniedError, openai.NotFoundError)


# --- Kalici durum -----------------------------------------------------------

db = sqlite3.connect(env("KOPRU_DB", default="/data/kopru.db"), isolation_level=None)
db.row_factory = sqlite3.Row
db.executescript("""
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS graphs(
  graph_id TEXT PRIMARY KEY, name TEXT, description TEXT, created_at TEXT NOT NULL, ontology TEXT);
CREATE TABLE IF NOT EXISTS batches(
  id INTEGER PRIMARY KEY AUTOINCREMENT, batch_id TEXT UNIQUE NOT NULL, metadata TEXT,
  processed_at TEXT, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS episodes(
  id INTEGER PRIMARY KEY AUTOINCREMENT, uuid TEXT UNIQUE NOT NULL, graph_id TEXT NOT NULL,
  batch_id TEXT, seq INTEGER, type TEXT NOT NULL, content TEXT NOT NULL, source_description TEXT,
  metadata TEXT, reference_time TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
  status TEXT NOT NULL, error TEXT);
CREATE INDEX IF NOT EXISTS ix_ep_graph ON episodes(graph_id, status, id);
CREATE INDEX IF NOT EXISTS ix_ep_batch ON episodes(batch_id, seq);
""")


def now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def iso(value: Any) -> Optional[str]:
    return value.isoformat() if value else None


def parse_time(value: Optional[str]) -> datetime:
    if not value:
        return datetime.now(timezone.utc)
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def one(sql: str, *args: Any) -> Optional[sqlite3.Row]:
    return db.execute(sql, args).fetchone()


def graph_row(graph_id: str) -> sqlite3.Row:
    row = one("SELECT * FROM graphs WHERE graph_id=?", graph_id)
    if row is None:
        raise HTTPException(404, f"graph {graph_id} not found")
    return row


# --- Graphiti ---------------------------------------------------------------

def reasoning_effort(model: str) -> Optional[str]:
    """Graphiti MCP sunucusuyla ayni kural: 5.1 ve sonrasi 'none', onceki gpt-5 'minimal'."""
    match = re.match(r"gpt-(\d+)(?:\.(\d+))?", model)
    if not match or int(match[1]) < 5:
        return None
    return "none" if int(match[1]) > 5 or int(match[2] or 0) >= 1 else "minimal"


def make_llm() -> LLMRuntime:
    config = LLMConfig(api_key=LLM_KEY, model=LLM_MODEL, small_model=LLM_MODEL, base_url=LLM_URL)
    if "api.openai.com" not in LLM_URL:
        mode = env("GRAPHITI_STRUCTURED_OUTPUT", default="json_schema")
        client = OpenAIGenericClient(config=config, structured_output_mode=mode)
    elif effort := reasoning_effort(LLM_MODEL):
        client = OpenAIClient(config=config, reasoning=effort, verbosity="low")
    else:
        client = OpenAIClient(config=config)
    return LLMRuntime(model=LLMTransport(client).model(LLM_MODEL))


class Engine:
    """Grafik basina bir Graphiti nesnesi; veritabani baglantisi ve istemciler ortaktir."""

    def __init__(self) -> None:
        self.root = FalkorDriver(
            host=env("FALKORDB_HOST", default="localhost"),
            port=int(env("FALKORDB_PORT", default="6379")),
            password=env("FALKORDB_PASSWORD") or None,
        )
        self.llm = make_llm()
        self.embedder = OpenAIEmbedder(
            OpenAIEmbedderConfig(api_key=EMB_KEY, base_url=EMB_URL, embedding_model=EMB_MODEL)
        )
        # Kurucu bir siralayici ister; aramalar RRF kullandigi icin cagrilmaz.
        self.reranker = OpenAIRerankerClient(config=LLMConfig(api_key=LLM_KEY, base_url=LLM_URL))
        self.graphs: dict[str, Graphiti] = {}
        self.lock = asyncio.Lock()

    async def get(self, graph_id: str) -> Graphiti:
        async with self.lock:
            if graph_id not in self.graphs:
                driver = FalkorDriver(falkor_db=self.root.client, database=graph_id)
                if driver._init_task is not None:
                    await driver._init_task  # dizinler hazir olmadan arama yapilmasin
                self.graphs[graph_id] = Graphiti(
                    driver,
                    llm_runtime=self.llm,
                    embedder=self.embedder,
                    cross_encoder=self.reranker,
                    max_coroutines=MAX_COROUTINES,
                )
            return self.graphs[graph_id]

    async def drop(self, graph_id: str) -> None:
        async with self.lock:
            self.graphs.pop(graph_id, None)
            if graph_id in await self.root.client.list_graphs():
                await self.root.client.select_graph(graph_id).delete()


engine: Engine


# --- Ontoloji ---------------------------------------------------------------

def build_types(raw: Optional[str]) -> dict[str, Any]:
    if not raw:
        return {}
    data = json.loads(raw)

    def model(item: dict, reserved: set[str]) -> type[BaseModel]:
        fields: dict[str, Any] = {}
        for prop in item.get("properties") or []:
            name = prop["name"]
            safe = f"attr_{name}" if name in reserved or name.startswith("_") else name
            fields[safe] = (Optional[str], Field(default=None, description=prop.get("description") or name))
        created = create_model(item["name"], **fields)
        created.__doc__ = item.get("description") or item["name"]
        return created

    entity_reserved, edge_reserved = set(EntityNode.model_fields), set(ENTITY_EDGE_RESERVED_KEYS)
    entities = {i["name"]: model(i, entity_reserved) for i in data.get("entity_types") or []}
    edges = {i["name"]: model(i, edge_reserved) for i in data.get("edge_types") or []}
    result: dict[str, Any] = {"entity_types": entities or None}
    if edges:
        edge_map: dict[tuple[str, str], list[str]] = {}
        for item in data["edge_types"]:
            for pair in item.get("source_targets") or [{}]:
                key = (pair.get("source") or "Entity", pair.get("target") or "Entity")
                edge_map.setdefault(key, []).append(item["name"])
        result.update(edge_types=edges, edge_type_map=edge_map)
    return result


# --- Isleyici ---------------------------------------------------------------

workers: dict[str, asyncio.Task] = {}


def set_status(episode_uuid: str, status: str, error: Optional[str] = None) -> None:
    db.execute("UPDATE episodes SET status=?, error=?, updated_at=? WHERE uuid=?",
               (status, error, now(), episode_uuid))


def is_fatal(error: Optional[BaseException]) -> bool:
    """Graphiti istemci hatasini baska hataya sarabilir; zincirin tamamina bakilir."""
    while error is not None:
        if isinstance(error, FATAL) or getattr(error, "code", None) == "insufficient_quota":
            return True
        error = error.__cause__ or error.__context__
    return False


async def ingest(row: sqlite3.Row) -> None:
    graph_id, episode_uuid = row["graph_id"], row["uuid"]
    graphiti = await engine.get(graph_id)
    reference = parse_time(row["reference_time"])
    source = {"json": EpisodeType.json, "message": EpisodeType.message}.get(row["type"], EpisodeType.text)
    # Graphiti uuid'si verilen bolumu veritabanindan okur; MiroFish uuid'yi onceden bildigi icin once kaydedilir.
    await graphiti.driver.episode_node_ops.save(graphiti.driver, EpisodicNode(
        uuid=episode_uuid, name=f"episode-{row['id']}", group_id=graph_id, labels=[], source=source,
        source_description=row["source_description"] or "", content=row["content"],
        created_at=parse_time(row["created_at"]), valid_at=reference))
    previous = [r["uuid"] for r in db.execute(
        "SELECT uuid FROM episodes WHERE graph_id=? AND status='succeeded' AND id<? ORDER BY id DESC LIMIT ?",
        (graph_id, row["id"], CONTEXT_EPISODES))][::-1]
    await graphiti.add_episode(
        name=f"episode-{row['id']}", episode_body=row["content"],
        source_description=row["source_description"] or "", reference_time=reference, source=source,
        uuid=episode_uuid, group_id=graph_id, previous_episode_uuids=previous,
        **build_types(graph_row(graph_id)["ontology"]))


async def discard(row: sqlite3.Row) -> None:
    try:
        graphiti = await engine.get(row["graph_id"])
        await graphiti.remove_episode(row["uuid"], row["graph_id"])
    except Exception as error:  # temizlik basarisizligi asil hatayi gizlemesin
        log.warning("yarim bolum silinemedi %s: %s", row["uuid"], type(error).__name__)


async def work(graph_id: str) -> None:
    while row := one(
        "SELECT * FROM episodes WHERE graph_id=? AND status IN ('queued','processing') ORDER BY id LIMIT 1",
        graph_id,
    ):
        set_status(row["uuid"], "processing")
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                await ingest(row)
                set_status(row["uuid"], "succeeded")
                break
            except Exception as error:
                text = f"{type(error).__name__}: {error}"[:500]
                fatal = is_fatal(error)
                log.warning("grafik %s bolum %s deneme %s/%s: %s",
                            graph_id, row["id"], attempt, MAX_ATTEMPTS, text)
                if not fatal and attempt < MAX_ATTEMPTS:
                    await asyncio.sleep(5 * attempt)
                    continue
                await discard(row)
                set_status(row["uuid"], "failed", text)
                if row["batch_id"]:
                    # MiroFish tek bolum bile dusse isi basarisiz sayar; kalanlara bosuna para harcanmasin.
                    db.execute(
                        "UPDATE episodes SET status='canceled', error=?, updated_at=? "
                        "WHERE batch_id=? AND status='queued'", (text, now(), row["batch_id"]))
                break


def wake(graph_id: str) -> None:
    task = workers.get(graph_id)
    if task is None or task.done():
        workers[graph_id] = asyncio.create_task(work(graph_id))


# --- Zep bicimleri ----------------------------------------------------------

def node_json(node: EntityNode, score: Optional[float] = None) -> dict:
    return {"uuid": node.uuid, "name": node.name, "labels": node.labels, "summary": node.summary or "",
            "attributes": node.attributes, "created_at": iso(node.created_at), "score": score}


def edge_json(edge: Any, score: Optional[float] = None) -> dict:
    return {"uuid": edge.uuid, "name": edge.name, "fact": edge.fact, "episodes": edge.episodes,
            "source_node_uuid": edge.source_node_uuid, "target_node_uuid": edge.target_node_uuid,
            "attributes": edge.attributes, "created_at": iso(edge.created_at),
            "valid_at": iso(edge.valid_at), "invalid_at": iso(edge.invalid_at),
            "expired_at": iso(edge.expired_at), "score": score}


def episode_json(row: sqlite3.Row) -> dict:
    return {"uuid": row["uuid"], "content": row["content"], "created_at": row["reference_time"],
            "processed": row["status"] == "succeeded", "source": row["type"],
            "source_description": row["source_description"], "metadata": json.loads(row["metadata"] or "{}")}


def graph_json(row: sqlite3.Row) -> dict:
    return {"graph_id": row["graph_id"], "uuid": row["graph_id"], "name": row["name"],
            "description": row["description"], "created_at": row["created_at"]}


def item_json(row: sqlite3.Row) -> dict:
    return {"item_id": row["uuid"], "episode_uuid": row["uuid"], "source_uuid": row["uuid"],
            "graph_id": row["graph_id"], "kind": "graph_episode", "sequence_index": row["seq"],
            "status": row["status"], "error": {"message": row["error"]} if row["error"] else None,
            "created_at": row["created_at"], "updated_at": row["updated_at"]}


def batch_json(row: sqlite3.Row) -> dict:
    counts = {r[0]: r[1] for r in db.execute(
        "SELECT status, COUNT(*) FROM episodes WHERE batch_id=? GROUP BY status", (row["batch_id"],))}
    total = sum(counts.values())
    done = sum(counts.get(s, 0) for s in ("succeeded", "failed", "canceled"))
    if not row["processed_at"]:
        status = "draft"
    elif done < total:
        status = "processing"
    elif counts.get("succeeded", 0) == total:
        status = "succeeded"
    else:
        status = "partial" if counts.get("succeeded") else "failed"
    return {"batch_id": row["batch_id"], "status": status, "item_count": total,
            "metadata": json.loads(row["metadata"] or "{}"), "created_at": row["created_at"],
            "processed_at": row["processed_at"],
            "progress": {"total_items": total, "succeeded_items": counts.get("succeeded", 0),
                         "failed_items": counts.get("failed", 0), "canceled_items": counts.get("canceled", 0),
                         "processing_items": counts.get("processing", 0),
                         "queued_items": counts.get("queued", 0) + counts.get("pending", 0),
                         "percent_complete": 100.0 * done / total if total else 0.0}}


def batch_row(batch_id: str) -> sqlite3.Row:
    row = one("SELECT * FROM batches WHERE batch_id=?", batch_id)
    if row is None:
        raise HTTPException(404, f"batch {batch_id} not found")
    return row


def insert_episode(graph_id: str, item: dict, status: str, batch_id: Optional[str] = None,
                   seq: Optional[int] = None) -> sqlite3.Row:
    data = item.get("data")
    if not isinstance(data, str) or not data.strip():
        raise HTTPException(400, "data must be a non-empty string")
    try:
        reference = parse_time(item.get("created_at")).isoformat()
    except ValueError:
        raise HTTPException(400, "created_at must be RFC3339")
    episode_uuid, stamp = str(uuid.uuid4()), now()
    db.execute(
        "INSERT INTO episodes(uuid,graph_id,batch_id,seq,type,content,source_description,metadata,"
        "reference_time,created_at,updated_at,status) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (episode_uuid, graph_id, batch_id, seq, item.get("data_type") or item.get("type") or "text", data,
         item.get("source_description"), json.dumps(item.get("metadata") or {}), reference, stamp, stamp, status))
    return one("SELECT * FROM episodes WHERE uuid=?", episode_uuid)


# --- HTTP -------------------------------------------------------------------

@asynccontextmanager
async def lifespan(_: FastAPI):
    global engine
    engine = Engine()
    for row in db.execute(
            "SELECT DISTINCT graph_id FROM episodes WHERE status IN ('queued','processing')").fetchall():
        wake(row["graph_id"])
    log.info("hazir: model=%s embedder=%s adres=%s", LLM_MODEL, EMB_MODEL, LLM_URL)
    yield
    for task in workers.values():
        task.cancel()
    await asyncio.gather(*workers.values(), return_exceptions=True)


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
API = "/api/v2"


@app.exception_handler(HTTPException)
async def http_error(_: Request, error: HTTPException):
    return JSONResponse({"message": error.detail}, error.status_code)


@app.get("/health")
async def health():
    await engine.root.client.list_graphs()
    return {"status": "ok"}


@app.post(API + "/graph/create")
async def graph_create(body: dict):
    graph_id = body.get("graph_id") or ""
    if not re.fullmatch(r"[A-Za-z0-9_-]+", graph_id):
        raise HTTPException(400, "invalid graph_id")
    # FalkorDB Graphiti MCP ile ortak; ona ait bir grafigin uzerine yazilmasin.
    if one("SELECT 1 FROM graphs WHERE graph_id=?", graph_id) or graph_id in await engine.root.client.list_graphs():
        raise HTTPException(409, f"graph {graph_id} already exists")
    db.execute("INSERT INTO graphs(graph_id,name,description,created_at) VALUES(?,?,?,?)",
               (graph_id, body.get("name"), body.get("description"), now()))
    return graph_json(graph_row(graph_id))


@app.post(API + "/graph/search")
async def graph_search(body: dict):
    graph_id, scope = body.get("graph_id") or "", body.get("scope") or "edges"
    graph_row(graph_id)
    if scope not in ("edges", "nodes"):
        raise HTTPException(400, f"unsupported scope {scope}")
    query = (body.get("query") or "").strip()
    if not query:
        raise HTTPException(400, "query is required")
    graphiti = await engine.get(graph_id)
    try:
        # Zep'in cross_encoder siralayicisi her sonuc icin ek model cagrisi demek; RRF ucretsizdir.
        found = await graphiti.search(query, group_ids=[graph_id], scope=scope, reranker="rrf",
                                      limit=min(int(body.get("limit") or 10), 50))
    except openai.APIStatusError as error:
        raise HTTPException(error.status_code, f"embedding: {error}"[:500])
    return {"edges": [edge_json(e, s) for e, s in zip(found.edges, found.edge_reranker_scores)],
            "nodes": [node_json(n, s) for n, s in zip(found.nodes, found.node_reranker_scores)]}


@app.post(API + "/graph")
async def graph_add(body: dict):
    graph_id = body.get("graph_id") or ""
    graph_row(graph_id)
    row = insert_episode(graph_id, body, "queued")
    wake(graph_id)
    return episode_json(row)


@app.put(API + "/entity-types")
async def set_ontology(body: dict):
    raw = json.dumps({k: body.get(k) or [] for k in ("entity_types", "edge_types")}, ensure_ascii=False)
    build_types(raw)  # gecersiz tanim kayittan once patlasin
    graph_ids = body.get("graph_ids") or []
    if not graph_ids:
        raise HTTPException(400, "graph_ids is required")
    for graph_id in graph_ids:
        graph_row(graph_id)
    for graph_id in graph_ids:
        db.execute("UPDATE graphs SET ontology=? WHERE graph_id=?", (raw, graph_id))
    return {"message": "ok"}


async def page(kind: str, graph_id: str, body: dict) -> JSONResponse:
    graph_row(graph_id)
    limit = min(max(int(body.get("limit") or 100), 1), 100)
    driver = (await engine.get(graph_id)).driver
    ops = driver.entity_node_ops if kind == "node" else driver.entity_edge_ops
    items = await ops.get_by_group_ids(driver, [graph_id], limit=limit, uuid_cursor=body.get("cursor"))
    to_json = node_json if kind == "node" else edge_json
    headers = {"Zep-Next-Cursor": items[-1].uuid} if len(items) == limit else {}
    return JSONResponse([to_json(i) for i in items], headers=headers)


@app.post(API + "/graph/node/graph/{graph_id}")
async def nodes_list(graph_id: str, body: dict):
    return await page("node", graph_id, body)


@app.post(API + "/graph/edge/graph/{graph_id}")
async def edges_list(graph_id: str, body: dict):
    return await page("edge", graph_id, body)


async def find_node(node_uuid: str) -> tuple[Graphiti, EntityNode]:
    """Zep dugumu grafik adi olmadan sorar; kayitli grafiklerde aranir (en yeni once)."""
    for row in db.execute("SELECT graph_id FROM graphs ORDER BY created_at DESC").fetchall():
        graphiti = await engine.get(row["graph_id"])
        try:
            return graphiti, await graphiti.driver.entity_node_ops.get_by_uuid(
                graphiti.driver, node_uuid, row["graph_id"])
        except NodeNotFoundError:
            continue
    raise HTTPException(404, f"node {node_uuid} not found")


@app.get(API + "/graph/node/{node_uuid}")
async def node_get(node_uuid: str):
    return node_json((await find_node(node_uuid))[1])


@app.get(API + "/graph/node/{node_uuid}/entity-edges")
async def node_edges(node_uuid: str):
    graphiti, node = await find_node(node_uuid)
    edges = await graphiti.driver.entity_edge_ops.get_by_node_uuid(graphiti.driver, node_uuid, node.group_id)
    return [edge_json(e) for e in {e.uuid: e for e in edges}.values()]


@app.get(API + "/graph/episodes/graph/{graph_id}")
async def episodes_list(graph_id: str, lastn: int = 100):
    graph_row(graph_id)
    return {"episodes": [episode_json(r) for r in db.execute(
        "SELECT * FROM episodes WHERE graph_id=? ORDER BY id DESC LIMIT ?", (graph_id, lastn))]}


@app.get(API + "/graph/episodes/{episode_uuid}")
async def episode_get(episode_uuid: str):
    row = one("SELECT * FROM episodes WHERE uuid=?", episode_uuid)
    if row is None:
        raise HTTPException(404, f"episode {episode_uuid} not found")
    if row["status"] in ("failed", "canceled"):
        # "islenmedi" denirse MiroFish zaman asimina kadar bekler; hata hemen gorunsun.
        raise HTTPException(422, f"episode failed: {row['error']}")
    return episode_json(row)


@app.get(API + "/graph/{graph_id}")
async def graph_get(graph_id: str):
    return graph_json(graph_row(graph_id))


@app.delete(API + "/graph/{graph_id}")
async def graph_delete(graph_id: str):
    graph_row(graph_id)
    if task := workers.pop(graph_id, None):
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
    await engine.drop(graph_id)
    db.execute("DELETE FROM episodes WHERE graph_id=?", (graph_id,))
    db.execute("DELETE FROM graphs WHERE graph_id=?", (graph_id,))
    return {"message": "ok"}


@app.post(API + "/batches")
async def batch_create(body: dict):
    batch_id = str(uuid.uuid4())
    db.execute("INSERT INTO batches(batch_id,metadata,created_at) VALUES(?,?,?)",
               (batch_id, json.dumps(body.get("metadata") or {}), now()))
    return batch_json(batch_row(batch_id))


@app.get(API + "/batches")
async def batch_list(limit: int = 100, cursor: int = 0):
    rows = db.execute("SELECT * FROM batches WHERE id>? ORDER BY id LIMIT ?", (cursor, limit)).fetchall()
    return {"batches": [batch_json(r) for r in rows],
            "next_cursor": rows[-1]["id"] if len(rows) == limit else None}


@app.get(API + "/batches/{batch_id}")
async def batch_get(batch_id: str):
    return batch_json(batch_row(batch_id))


@app.post(API + "/batches/{batch_id}/items")
async def batch_add(batch_id: str, body: dict):
    if batch_row(batch_id)["processed_at"]:
        raise HTTPException(400, "batch is already processing")
    items = body.get("items") or []
    for item in items:
        if item.get("type") != "graph_episode":
            raise HTTPException(400, "only graph_episode items are supported")
        graph_row(item.get("graph_id") or "")
    start = one("SELECT COUNT(*) c FROM episodes WHERE batch_id=?", batch_id)["c"]
    db.execute("BEGIN")
    try:
        rows = [insert_episode(i["graph_id"], i, "pending", batch_id, start + n) for n, i in enumerate(items)]
        db.execute("COMMIT")
    except BaseException:
        db.execute("ROLLBACK")
        raise
    return [item_json(r) for r in rows]


@app.get(API + "/batches/{batch_id}/items")
async def batch_items(batch_id: str, limit: int = 100, cursor: int = -1):
    batch_row(batch_id)
    rows = db.execute("SELECT * FROM episodes WHERE batch_id=? AND seq>? ORDER BY seq LIMIT ?",
                      (batch_id, cursor, limit)).fetchall()
    return {"items": [item_json(r) for r in rows],
            "next_cursor": rows[-1]["seq"] if len(rows) == limit else None}


@app.post(API + "/batches/{batch_id}/process")
async def batch_process(batch_id: str):
    if not batch_row(batch_id)["processed_at"]:
        db.execute("UPDATE batches SET processed_at=? WHERE batch_id=?", (now(), batch_id))
        db.execute("UPDATE episodes SET status='queued' WHERE batch_id=? AND status='pending'", (batch_id,))
        for row in db.execute("SELECT DISTINCT graph_id FROM episodes WHERE batch_id=?", (batch_id,)).fetchall():
            wake(row["graph_id"])
    return batch_json(batch_row(batch_id))
