"""MiroFish'in kendi servisleriyle kopruyu bastan sona dener (sahte_llm.py'ye karsi)."""

import json
import sys
import time
import urllib.request

sys.path.insert(0, "/app/backend")
from zep_cloud import NotFoundError  # noqa: E402

from app.services.graph_builder import GraphBuilderService  # noqa: E402
from app.services.zep_entity_reader import ZepEntityReader  # noqa: E402
from app.services.zep_tools import ZepToolsService  # noqa: E402

FAKE = "http://sahte-llm:9000"
failures = 0


def check(name, ok, info=""):
    global failures
    failures += not ok
    print(("OK   " if ok else "HATA ") + name, info, flush=True)


def mode(value):
    urllib.request.urlopen(urllib.request.Request(f"{FAKE}/mode/{value}", method="POST"))


ontology = {
    "entity_types": [
        {"name": "Person", "description": "Bir kisi", "attributes": [{"name": "role", "description": "Gorevi"}]},
        {"name": "Company", "description": "Bir sirket", "attributes": []},
    ],
    "edge_types": [
        {"name": "WORKS_FOR", "description": "Calisir", "attributes": [],
         "source_targets": [{"source": "Person", "target": "Company"}]},
    ],
}
builder = GraphBuilderService()
start = time.time()
graph = builder.create_graph("Test")
try:
    builder.set_ontology(graph, ontology)
    chunks = ["Ayse Demir Modfex sirketinde calisiyor.", "Ayse Demir Modfex icin Kahire subesine gitti.",
              "Bugun hava guzel."]
    sub = builder.add_text_batches(graph, chunks)
    uuids = builder._wait_for_batch(sub)
    check("toplu yukleme", len(uuids) == 3 and uuids == sub.episode_uuids, f"{time.time() - start:.1f} sn")
    check("bolum bekleme", builder._wait_for_episodes(uuids) is None)

    data = builder.get_graph_data(graph)
    print("   dugumler", [(n["name"], n["labels"]) for n in data["nodes"]])
    print("   iliskiler", [(e["fact_type"], e["fact"], len(e["episodes"])) for e in data["edges"]])
    names = [n["name"] for n in data["nodes"]]
    check("dugumler tek ve tam", sorted(names) == ["Ayse Demir", "Kahire", "Modfex"])
    check("iliski var", any(e["fact_type"] == "WORKS_FOR" for e in data["edges"]))
    check("tarih ve ad alanlari", all(e["created_at"] and e["source_node_name"] for e in data["edges"]))
    person = next(n for n in data["nodes"] if n["name"] == "Ayse Demir")
    check("varlik turu etiketi", "Person" in person["labels"], person["labels"])

    reader = ZepEntityReader()
    filtered = reader.filter_defined_entities(graph, ["Person"])
    check("tur suzgeci", [e.name for e in filtered.entities] == ["Ayse Demir"])
    detail = reader.get_entity_with_context(graph, person["uuid"])
    check("varlik ayrintisi", bool(detail and detail.related_edges), len(detail.related_edges) if detail else None)

    tools = ZepToolsService()
    check("iliski arama", any("Modfex" in f for f in tools.search_graph(graph, "Modfex calisiyor", scope="edges").facts))
    check("varlik arama", any(n["name"] == "Kahire" for n in tools.search_graph(graph, "Kahire", scope="nodes").nodes))
    check("olmayan dugum", tools.get_node_detail("00000000-0000-0000-0000-000000000000") is None)

    episode = builder.client.graph.add(graph_id=graph, type="text", data="Ayse Demir paylasim yapti.",
                                       created_at="2026-12-20T10:00:00Z", metadata={"round": 1})
    check("simulasyon kaydi once islenmemis", episode.processed is False)
    builder._wait_for_episodes([episode.uuid_], timeout=60)
    check("simulasyon kaydi islendi", True)
    cursors = builder.client.graph.node.with_raw_response.get_by_graph_id(graph, limit=2)
    second = builder.client.graph.node.with_raw_response.get_by_graph_id(
        graph, limit=2, cursor=cursors.headers.get("zep-next-cursor"))
    check("sayfalama", len(cursors.data) == 2 and len(second.data) == 1
          and not {n.uuid_ for n in cursors.data} & {n.uuid_ for n in second.data})

    mode("401")
    begin = time.time()
    try:
        builder._wait_for_batch(builder.add_text_batches(graph, ["Ayse Demir A.", "Ayse Demir B."]))
        check("gecersiz anahtar hata verir", False)
    except RuntimeError as error:
        check("gecersiz anahtar hata verir", "Authentication" in str(error), f"{time.time() - begin:.1f} sn: {str(error)[:200]}")
    mode("ok")
    check("hata sonrasi grafik bozulmadi", len(builder.get_graph_data(graph)["nodes"]) == 3)
    seen = json.load(urllib.request.urlopen(f"{FAKE}/seen"))
    print("   model cagrilari", {k: v["count"] for k, v in seen.items()})
finally:
    mode("ok")
    builder.delete_graph(graph)
try:
    builder.client.graph.get(graph)
    check("silme", False)
except NotFoundError:
    check("silme", True)
print("SONUC:", "BASARISIZ" if failures else "HEPSI GECTI", failures)
sys.exit(bool(failures))
