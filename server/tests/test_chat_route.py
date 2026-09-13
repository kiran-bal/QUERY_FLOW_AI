import json

from fastapi.testclient import TestClient

from app.main import create_app


def _events(text: str) -> list[dict]:
    out = []
    for line in text.splitlines():
        if line.startswith("data: "):
            out.append(json.loads(line[6:]))
    return out


def _client():
    app = create_app()
    return TestClient(app), app


def test_rag_only_without_context_says_it_does_not_know():
    client, _ = _client()
    r = client.post("/api/chat", json={
        "messages": [{"role": "user", "content": "what is the airspeed of a swallow"}],
        "model": "local:echo", "rag_only": True,
    })
    events = _events(r.text)
    tokens = "".join(e["payload"] for e in events if e["type"] == "token")
    assert tokens.startswith("I don't know")
    metrics = [e for e in events if e["type"] == "metrics"][0]["payload"]["retrieval"]
    assert metrics["num_relevant"] == 0


def test_context_is_injected_and_cited():
    client, app = _client()
    client.post("/api/sources", json={"title": "Returns policy",
                                      "content": "Items can be returned within 30 days for a full refund."})
    r = client.post("/api/chat", json={
        "messages": [{"role": "user", "content": "can I return an item for a refund?"}],
        "model": "local:echo",
    })
    events = _events(r.text)
    retrieval_end = [e for e in events if e["type"] == "retrieval_end"][0]["payload"]
    assert retrieval_end["contexts"][0]["title"] == "Returns policy"
    assert retrieval_end["contexts"][0]["relevant"] is True
    assert retrieval_end["metrics"]["backend"] == "hashing"
