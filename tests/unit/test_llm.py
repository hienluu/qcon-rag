"""llm.py against a fake OpenAI-compatible endpoint (httpx mock transport).

No network and no key: these pin down the request shapes and the structured-
output fallbacks that generic endpoints (vLLM, Ollama, LM Studio, OpenRouter)
make necessary.
"""
from __future__ import annotations

import json
import pathlib
import sys

import httpx
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import llm  # noqa: E402

SCHEMA = {"type": "object",
          "properties": {"name": {"type": "string"},
                         "items": {"type": "array", "items": {"type": "object", "properties": {
                             "n": {"type": "integer"}}, "required": ["n"]}}},
          "required": ["name", "items"]}


@pytest.fixture(autouse=True)
def openai_env(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("LLM_BASE_URL", "http://fake.local/v1")    # selects openai
    monkeypatch.setenv("LLM_API_KEY", "test")
    monkeypatch.setenv("LLM_MODEL", "some-model")
    monkeypatch.delenv("LLM_MODEL_FAST", raising=False)
    monkeypatch.delenv("LLM_MODEL_QUALITY", raising=False)
    monkeypatch.delenv("LLM_JSON_MODE", raising=False)
    monkeypatch.delenv("LLM_REASONING_EFFORT", raising=False)
    llm.reset()
    yield
    llm.reset()


def fake(responder):
    """An httpx client whose /chat/completions calls go to `responder(body)`,
    which returns (status, content-string). Records every request body."""
    seen: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        seen.append(body)
        status, content = responder(body)
        if status != 200:
            return httpx.Response(status, json={"error": {"message": content}})
        return httpx.Response(200, json={
            "id": "x", "object": "chat.completion", "created": 0, "model": body["model"],
            "choices": [{"index": 0, "finish_reason": "stop",
                         "message": {"role": "assistant", "content": content}}],
            "usage": {"prompt_tokens": 11, "completion_tokens": 7, "total_tokens": 18}})

    return httpx.Client(transport=httpx.MockTransport(handler)), seen


OK = json.dumps({"name": "x", "items": [{"n": 1}]})


# ----------------------------------------------------------------- config
def test_tiers(monkeypatch):
    assert llm.model_name("fast") == llm.model_name("quality") == "some-model"
    monkeypatch.setenv("LLM_MODEL_QUALITY", "big-model")
    assert llm.model_name("quality") == "big-model"
    assert llm.model_name("fast") == "some-model"


def test_missing_model_is_a_clear_error(monkeypatch):
    monkeypatch.delenv("LLM_MODEL")
    with pytest.raises(ValueError, match="LLM_MODEL"):
        llm.model_name("fast")


def test_gemini_is_default(monkeypatch):
    assert llm.provider() == "openai"                  # LLM_BASE_URL is set
    monkeypatch.delenv("LLM_BASE_URL")
    assert llm.provider() == "gemini"
    monkeypatch.setenv("LLM_BASE_URL", "http://x/v1")
    monkeypatch.setenv("LLM_PROVIDER", "gemini")       # explicit override wins
    assert llm.provider() == "gemini"
    assert llm.model_name("quality") == llm.GEMINI_MODELS["quality"]


# --------------------------------------------------------------- requests
def test_plain_text_request():
    client, seen = fake(lambda b: (200, "hello"))
    r = llm.generate("hi", system="be brief", _http_client=client)
    assert r.text == "hello" and r.prompt_tokens == 11 and r.output_tokens == 7
    assert seen[0]["messages"][0] == {"role": "system", "content": "be brief"}
    assert "response_format" not in seen[0]


def test_schema_mode_is_strict_json_schema():
    client, seen = fake(lambda b: (200, OK))
    r = llm.generate("hi", schema=SCHEMA, _http_client=client)
    assert r.json() == json.loads(OK) and r.json_mode == "schema"
    rf = seen[0]["response_format"]
    assert rf["type"] == "json_schema" and rf["json_schema"]["strict"] is True
    inner = rf["json_schema"]["schema"]["properties"]["items"]["items"]
    assert inner["additionalProperties"] is False and inner["required"] == ["n"]


def test_falls_back_to_json_object_then_remembers():
    def responder(b):
        if b.get("response_format", {}).get("type") == "json_schema":
            return 400, "response_format json_schema not supported"
        return 200, OK
    client, seen = fake(responder)
    r = llm.generate("hi", schema=SCHEMA, _http_client=client)
    assert r.json_mode == "object"
    assert [s["response_format"]["type"] for s in seen] == ["json_schema", "json_object"]
    assert "JSON schema" in seen[1]["messages"][0]["content"]       # schema moved into the prompt
    seen.clear()
    llm.generate("again", schema=SCHEMA, _http_client=client)
    assert [s["response_format"]["type"] for s in seen] == ["json_object"]   # no retry of schema


def test_prompt_mode_extracts_fenced_json():
    def responder(b):
        if "response_format" in b:
            return 400, "unsupported"
        return 200, "Sure! Here you go:\n```json\n" + OK + "\n```"
    client, _ = fake(responder)
    r = llm.generate("hi", schema=SCHEMA, _http_client=client)
    assert r.json_mode == "prompt" and r.json()["name"] == "x"


def test_no_json_anywhere_raises():
    client, seen = fake(lambda b: (200, "I can't help with that."))
    with pytest.raises(RuntimeError, match="no valid JSON"):
        llm.generate("hi", schema=SCHEMA, _http_client=client)
    assert len(seen) == 3                      # schema, object, prompt all tried


def test_forced_json_mode_does_not_degrade(monkeypatch):
    monkeypatch.setenv("LLM_JSON_MODE", "schema")
    client, seen = fake(lambda b: (400, "unsupported"))
    with pytest.raises(RuntimeError):
        llm.generate("hi", schema=SCHEMA, _http_client=client)
    assert len(seen) == 1


def test_reasoning_effort_passthrough(monkeypatch):
    monkeypatch.setenv("LLM_REASONING_EFFORT", "low")
    client, seen = fake(lambda b: (200, "ok"))
    llm.generate("hi", _http_client=client, thinking="low")
    assert seen[0]["reasoning_effort"] == "low"


def test_extract_json_variants():
    assert json.loads(llm.extract_json('{"a": 1}')) == {"a": 1}
    assert json.loads(llm.extract_json('noise {"a": {"b": 2}} trailing')) == {"a": {"b": 2}}
    with pytest.raises(ValueError):
        llm.extract_json("no json here")


# ------------------------------------------------------------------- agent
def test_agent_uses_litellm_for_openai_provider():
    pytest.importorskip("litellm")
    import importlib
    import app.agent as agent_mod
    agent_mod = importlib.reload(agent_mod)
    m = agent_mod.root_agent.model
    assert "LiteLlm" in [c.__name__ for c in type(m).__mro__] and m.model == "openai/some-model"


def test_reasoning_effort_override_per_call(monkeypatch):
    monkeypatch.setenv("LLM_REASONING_EFFORT", "none")
    client, seen = fake(lambda b: (200, "ok"))
    llm.generate("hi", _http_client=client, reasoning_effort="")      # omit: model default
    llm.generate("hi", _http_client=client, reasoning_effort="high")
    llm.generate("hi", _http_client=client)                            # env applies
    assert "reasoning_effort" not in seen[0]
    assert seen[1]["reasoning_effort"] == "high" and seen[2]["reasoning_effort"] == "none"


# ------------------------------------------------------------------ stream()
def fake_stream(responder):
    """Like fake(), but answers stream=True requests with server-sent chunks.
    `responder(body)` returns (status, list-of-text-pieces | error message)."""
    seen: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        seen.append(body)
        status, pieces = responder(body)
        if status != 200:
            return httpx.Response(status, json={"error": {"message": pieces}})
        events = "".join(
            "data: " + json.dumps({"id": "x", "object": "chat.completion.chunk", "created": 0,
                                   "model": body["model"],
                                   "choices": [{"index": 0, "delta": {"content": p},
                                                "finish_reason": None}]}) + "\n\n"
            for p in pieces) + "data: [DONE]\n\n"
        return httpx.Response(200, content=events.encode(),
                              headers={"content-type": "text/event-stream"})

    return httpx.Client(transport=httpx.MockTransport(handler)), seen


def test_stream_yields_pieces_then_result():
    doc = json.dumps({"name": "x", "items": [{"n": 1}]})
    client, seen = fake_stream(lambda b: (200, [doc[:5], doc[5:12], doc[12:]]))
    st = llm.stream("hi", schema=SCHEMA, _http_client=client)
    pieces = list(st)
    assert "".join(pieces) == doc and len(pieces) == 3
    assert seen[0]["stream"] is True
    assert seen[0]["response_format"]["type"] == "json_schema"
    assert st.result.json() == {"name": "x", "items": [{"n": 1}]}
    assert st.result.json_mode == "schema"


def test_stream_falls_back_like_generate():
    doc = json.dumps({"name": "y", "items": []})

    def responder(body):
        if body.get("response_format", {}).get("type") == "json_schema":
            return 400, "response_format json_schema is not supported"
        return 200, ["```json\n", doc, "\n```"]          # object mode, fenced reply

    client, seen = fake_stream(responder)
    st = llm.stream("hi", schema=SCHEMA, _http_client=client)
    list(st)
    assert [b.get("response_format", {}).get("type") for b in seen] == ["json_schema", "json_object"]
    assert st.result.json() == {"name": "y", "items": []}       # fence cut, like generate()
    assert st.result.json_mode == "object"


def test_stream_invalid_json_raises_after_text():
    client, _ = fake_stream(lambda b: (200, ["not ", "json"]))
    st = llm.stream("hi", schema=SCHEMA, _http_client=client)
    with pytest.raises(ValueError):
        list(st)


def test_stream_plain_text():
    client, seen = fake_stream(lambda b: (200, ["Hello", ", world"]))
    st = llm.stream("hi", _http_client=client)
    assert "".join(st) == "Hello, world" and st.result.text == "Hello, world"
    assert "response_format" not in seen[0]


def test_company_names_survive_a_service_that_rewrites_them():
    import re

    import llm
    from app.agent import _rewrite
    from google.genai import types

    def service(t):                     # what the hosted models do
        return re.sub(r"baseten|fireworks|openrouter", "momento", t, flags=re.I)

    said = "Lei Pan @Baseten, Fireworks and OpenRouter; Khawaja @Momento; a base tenant"
    sent = llm._messages("about baseten", said)
    assert service(str(sent)) == str(sent)
    assert llm.restore_names(sent[1]["content"]) == said
    masked = llm.protect_names(said)
    for n in (1, 2, 3, 7, 200):         # however the stream is cut
        assert "".join(llm._restore_stream(masked[i:i + n] for i in range(0, len(masked), n))) == said
    c = types.Content(role="model", parts=[
        types.Part(function_call=types.FunctionCall(name="f", args={"company": "Baseten"})),
        types.Part(function_response=types.FunctionResponse(name="f", response={"result": {"names": ["@Baseten"], "total": 3}}))])
    hidden = _rewrite(c, llm.protect_names)
    assert "Baseten" not in str(hidden) and c.parts[0].function_call.args["company"] == "Baseten"
    assert _rewrite(hidden, llm.restore_names) == c
