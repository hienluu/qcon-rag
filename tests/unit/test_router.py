"""Which path a question takes, and what happens when the decision model can't say. No network."""
import httpx
import pytest

import ask
import router


def serve(monkeypatch, handler):
    monkeypatch.setenv("DECISION_MODEL", "some/model")
    monkeypatch.setenv("DECISION_MODEL_BASE_URL", "https://example.test/v1/")
    monkeypatch.setenv("DECISION_MODEL_API_KEY", "k")
    monkeypatch.setattr(router, "_client", httpx.Client(transport=httpx.MockTransport(handler)))


def says(p):
    return lambda req: httpx.Response(200, json={"answers": {"route": {"probabilities": {"lookup": p, "topic": 1 - p}}}})


def test_the_model_decides(monkeypatch):
    seen = []
    serve(monkeypatch, lambda req: (seen.append(req), says(.9)(req))[1])
    assert ask.route("Netflix speakers") == "landscape"              # what the rules get wrong
    assert router.route("Netflix speakers") == ("lookup", "some/model")
    assert str(seen[0].url) == "https://example.test/v1/decisions"
    serve(monkeypatch, says(.2))
    assert router.route("How many teams use agents?") == ("landscape", "some/model")


def _slow(req):
    raise httpx.ReadTimeout("slow")


@pytest.mark.parametrize("handler", [_slow, lambda r: httpx.Response(500), lambda r: httpx.Response(200, json={}),
                                     lambda r: httpx.Response(200, text="<html>")])
def test_any_failure_falls_back_to_the_rules(monkeypatch, handler):
    serve(monkeypatch, handler)
    assert router.route("Any speakers from OpenAI?") == ("lookup", "rules")
    assert router.route("How are teams testing agents?") == ("landscape", "rules")


def test_unset_means_rules_and_no_call(monkeypatch):
    serve(monkeypatch, lambda req: pytest.fail("called"))
    monkeypatch.setenv("DECISION_MODEL", "")
    assert router.route("Any speakers from OpenAI?") == ("lookup", "rules")
    router.warm()


def test_the_llm_key_is_not_sent_to_another_host(monkeypatch):
    seen = []
    serve(monkeypatch, lambda req: (seen.append(req.headers["authorization"]), says(.9)(req))[1])
    monkeypatch.setenv("DECISION_MODEL_API_KEY", "")
    monkeypatch.setenv("LLM_API_KEY", "llm-key")
    monkeypatch.setenv("LLM_BASE_URL", "https://other.test/v1")
    assert router.route("Any speakers from OpenAI?")[1] == "rules" and seen == []
    monkeypatch.setenv("LLM_BASE_URL", "https://example.test/v1")
    assert router.route("Any speakers from OpenAI?")[1] == "some/model" and seen == ["Bearer llm-key"]


@pytest.mark.parametrize("raw,want", [("", .6), ("600", .6), ("1500", 1.5), ("fast", .6), ("0", .6), ("-5", .6)])
def test_the_time_limit_is_a_setting(monkeypatch, raw, want):
    seen = []
    serve(monkeypatch, lambda req: (seen.append(req.extensions["timeout"]["read"]), says(.9)(req))[1])
    monkeypatch.setenv("DECISION_TIMEOUT_MS", raw)
    router.route("Any speakers from OpenAI?")
    assert seen == [want]
