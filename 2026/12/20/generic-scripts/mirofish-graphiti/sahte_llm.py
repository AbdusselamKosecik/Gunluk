"""Test icin sahte OpenAI uyumlu sunucu: ucretli anahtar olmadan tum akisi calistirir."""

import asyncio
import base64
import hashlib
import json
import re
import struct

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()
NAMES = ["Ayse Demir", "Modfex", "Kahire"]
STATE = {"mode": ""}
SEEN: dict = {}


@app.post("/mode/{mode}")
async def set_mode(mode: str):
    STATE["mode"] = "" if mode == "ok" else mode
    return STATE


@app.get("/seen")
async def seen():
    return SEEN


@app.post("/v1/embeddings")
async def embeddings(request: Request):
    body = await request.json()
    inputs = body["input"] if isinstance(body["input"], list) else [body["input"]]

    def vector(text):
        values = [0.001] * 1536
        for word in re.findall(r"\w+", str(text).lower()):
            values[int(hashlib.md5(word.encode()).hexdigest(), 16) % 1536] += 1.0
        if body.get("encoding_format") == "base64":
            return base64.b64encode(struct.pack("1536f", *values)).decode()
        return values

    return {"object": "list", "model": "m", "usage": {"prompt_tokens": 1, "total_tokens": 1},
            "data": [{"object": "embedding", "index": i, "embedding": vector(t)} for i, t in enumerate(inputs)]}


def default(schema, root):
    if "$ref" in schema:
        schema = root["$defs"][schema["$ref"].split("/")[-1]]
    if "anyOf" in schema:
        return None
    if schema.get("type") == "object":
        return {k: default(v, root) for k, v in schema.get("properties", {}).items()}
    return {"array": [], "string": "", "integer": 0, "number": 0, "boolean": False}.get(schema.get("type"))


@app.post("/v1/chat/completions")
async def chat(request: Request):
    if STATE["mode"] == "401":
        return JSONResponse({"error": {"message": "bad key", "code": "invalid_api_key"}}, 401)
    if STATE["mode"] == "yavas":
        await asyncio.sleep(1)
    body = await request.json()
    spec = body.get("response_format", {}).get("json_schema", {})
    name, schema = spec.get("name", "?"), spec.get("schema", {"type": "object"})
    text = "\n".join(m["content"] for m in body["messages"] if isinstance(m["content"], str))
    SEEN[name] = {"count": SEEN.get(name, {}).get("count", 0) + 1, "schema": schema, "prompt": text[-6000:]}
    found = [n for n in NAMES if n in text.split("<CURRENT", 1)[-1]]
    out = default(schema, schema) or {}
    if name == "ExtractedEntities":
        out = {"extracted_entities": [
            {"name": n, "entity_type_id": {"Ayse Demir": 1, "Modfex": 2}.get(n, 0), "episode_indices": [0]} for n in found]}
    elif name == "ExtractedEdges" and len(found) > 1:
        out = {"edges": [{"source_entity_name": found[0], "target_entity_name": found[1],
                          "relation_type": "WORKS_FOR", "fact": f"{found[0]} {found[1]} icin calisiyor",
                          "valid_at": None, "invalid_at": None, "episode_indices": [0]}]}
    return {"id": "x", "object": "chat.completion", "created": 0, "model": "m",
            "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
            "choices": [{"index": 0, "finish_reason": "stop",
                         "message": {"role": "assistant", "content": json.dumps(out)}}]}
