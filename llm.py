"""Text generation behind one function, on Gemini or any OpenAI-compatible endpoint.

Embeddings are NOT here: see embeddings.py, configured separately (EMBEDDING_*).

Configuration (.env):

  LLM_BASE_URL=...               any OpenAI-compatible endpoint (…/v1); setting
                                 it switches generation off Gemini
  LLM_API_KEY=...                its key (some local servers accept any value)
  LLM_MODEL=...                  model for both tiers, or set them separately:
    LLM_MODEL_FAST=...           answers in the explorer/CLI, and the agent
    LLM_MODEL_QUALITY=...        Atlas synthesis and theme building
    LLM_JSON_MODE=auto           schema | object | prompt | auto (see below)
    LLM_REASONING_EFFORT=        passed through as reasoning_effort if set
  LLM_PROVIDER=gemini|openai     optional override; without it, LLM_BASE_URL
                                 decides. Gemini uses GEMINI_API_KEY.

Two tiers, because the project deliberately spends differently: answers the
explorer compares across modes use the fast model; the Atlas, where the
synthesis IS the product, uses the quality one.

Structured output on generic endpoints. Support varies, so `auto` degrades:
  schema   response_format json_schema, strict  (OpenAI, vLLM, recent Ollama)
  object   response_format json_object + the schema in the system prompt
  prompt   no response_format; the schema in the prompt, JSON cut from the text
The first mode an endpoint rejects with a 4xx is not tried again for that model
in this process.

stream() is generate() with the text delivered as it is written (the Atlas
shows the takeaway and each approach as soon as they are complete).
"""
from __future__ import annotations

import copy
import json
import os
import pathlib
import re
from dataclasses import dataclass

from dotenv import load_dotenv

import tracing

ROOT = pathlib.Path(__file__).parent
load_dotenv(ROOT / ".env")
tracing.sync_env()          # .env must not switch tracing on; see tracing.py

GEMINI_MODELS = {"fast": "gemini-3.5-flash-lite", "quality": "gemini-3.5-flash"}
JSON_MODES = ("schema", "object", "prompt")


def provider() -> str:
    default = "openai" if os.environ.get("LLM_BASE_URL") else "gemini"
    p = (os.environ.get("LLM_PROVIDER") or default).strip().lower()
    if p not in ("gemini", "openai"):
        raise ValueError(f"LLM_PROVIDER={p!r}; use 'gemini' or 'openai'")
    return p


def model_name(tier: str = "fast") -> str:
    if tier not in ("fast", "quality"):
        raise ValueError(f"unknown tier {tier!r}")
    if provider() == "gemini":
        return GEMINI_MODELS[tier]
    name = os.environ.get(f"LLM_MODEL_{tier.upper()}") or os.environ.get("LLM_MODEL")
    if not name:
        raise ValueError("an OpenAI-compatible endpoint needs LLM_MODEL "
                         f"(or LLM_MODEL_{tier.upper()}) in .env")
    return name


def base_url() -> str:
    return os.environ.get("LLM_BASE_URL") or "https://api.openai.com/v1"


def api_key() -> str:
    # local servers (Ollama, LM Studio) ignore the key but the SDK requires one
    return os.environ.get("LLM_API_KEY") or "not-needed"


def describe() -> str:
    """One line for logs and /api/stats."""
    if provider() == "gemini":
        return f"gemini ({GEMINI_MODELS['fast']} / {GEMINI_MODELS['quality']})"
    return f"openai-compatible {base_url()} ({model_name('fast')} / {model_name('quality')})"


@dataclass
class Result:
    text: str
    model: str
    prompt_tokens: int | None = None
    output_tokens: int | None = None
    json_mode: str | None = None          # how structured output was obtained

    def json(self):
        return json.loads(self.text)


# ------------------------------------------------------------ company names
# Momento-hosted models replace these names with "momento" in whatever they
# write, tool arguments included. So the model is sent an invented word for each
# and the real name goes back into its reply. (Splitting the name, "Base ten",
# is not enough: models tidy it to "Base10" or rejoin it.) Every call to an
# OpenAI-compatible endpoint does this, the agent's too (app/agent.py).
_STAND_INS = {"Baseten": "Quorvex", "Fireworks": "Zandrix", "OpenRouter": "Velmora"}
_HIDE = [(re.compile(rf"\b{n}\b", re.I), s) for n, s in _STAND_INS.items()]
_SHOW = [(re.compile(rf"\b{s}\b", re.I), n) for n, s in _STAND_INS.items()]


def _each_string(x, subs):
    if isinstance(x, str):
        for rx, to in subs:
            x = rx.sub(to, x)
        return x
    if isinstance(x, dict):
        return {k: _each_string(v, subs) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_each_string(v, subs) for v in x]
    return x


def protect_names(x):
    """Text (or nested dicts and lists of it) as it should be sent to the model."""
    return _each_string(x, _HIDE)


def restore_names(x):
    """The model's text with the names put back."""
    return _each_string(x, _SHOW)


def _restore_stream(deltas):
    """restore_names over streamed pieces: an ending that may be the start of a
    stand-in waits for the next piece."""
    held = ""
    for d in deltas:
        held += d
        keep = max((k for s in _STAND_INS.values() for k in range(1, len(s) + 1)
                    if held.lower().endswith(s[:k].lower())), default=0)
        ready, held = held[:len(held) - keep], held[len(held) - keep:]
        if ready:
            yield restore_names(ready)
    if held:
        yield restore_names(held)


# ------------------------------------------------------------------ clients
_clients: dict[str, object] = {}


def _gemini():
    if "gemini" not in _clients:
        from google import genai
        _clients["gemini"] = tracing.wrap_gemini_client(
            genai.Client(api_key=os.environ["GEMINI_API_KEY"]))
    return _clients["gemini"]


def _openai(http_client=None):
    """`http_client` is for tests (an httpx client with a mock transport)."""
    if http_client is not None:
        import openai
        return openai.OpenAI(base_url=base_url(), api_key=api_key(),
                             http_client=http_client, max_retries=0)
    if "openai" not in _clients:
        import openai
        _clients["openai"] = tracing.wrap_openai_client(
            openai.OpenAI(base_url=base_url(), api_key=api_key(), max_retries=2))
    return _clients["openai"]


def reset() -> None:
    """Forget clients and JSON-mode downgrades (tests, or after changing .env)."""
    _clients.clear()
    _json_mode_for.clear()


# ------------------------------------------------------------- visitors' text
def one_line(text: str) -> str:
    """A visitor's text without line breaks or control characters, which can imitate
    the layout of a prompt (extra rules, evidence or tool results)."""
    return " ".join("".join(c if c.isprintable() else " " for c in text).split())


def quoted(text: str) -> str:
    """The same, for inside a <question> tag: it can't close the tag."""
    return one_line(text).replace("<", "‹").replace(">", "›")


# ----------------------------------------------------------------- generate
def generate(prompt: str, *, tier: str = "fast", system: str | None = None,
             schema: dict | None = None, temperature: float = 0.0,
             thinking: str | None = None, model: str | None = None,
             reasoning_effort: str | None = None, timeout: float | None = None,
             _http_client=None) -> Result:
    """Generate text, or a JSON string matching `schema` (JSON-schema dict).

    `thinking` is a Gemini thinking level ("low", ...); OpenAI-compatible
    endpoints get LLM_REASONING_EFFORT instead, since many reject the field.
    `reasoning_effort` overrides that env value for one call ("" omits it, so
    the model uses its own default) — e.g. a judge that should reason even
    when answers are generated without it. `timeout` (seconds, OpenAI-compatible
    endpoints) limits each silence, not the whole call; the default is minutes."""
    model = model or model_name(tier)
    if provider() == "gemini":
        return _gen_gemini(prompt, model, system, schema, temperature, thinking)
    return _gen_openai(prompt, model, system, schema, temperature, _http_client,
                       reasoning_effort, timeout)


def _gen_gemini(prompt, model, system, schema, temperature, thinking) -> Result:
    from google.genai import types
    cfg = dict(system_instruction=system, temperature=temperature)
    if schema:
        cfg.update(response_mime_type="application/json", response_schema=schema)
    if thinking:
        cfg["thinking_config"] = types.ThinkingConfig(thinking_level=thinking)
    resp = _gemini().models.generate_content(
        model=model, contents=prompt, config=types.GenerateContentConfig(**cfg))
    u = resp.usage_metadata
    return Result(text=(resp.text or "").strip(), model=model,
                  prompt_tokens=getattr(u, "prompt_token_count", None),
                  output_tokens=getattr(u, "candidates_token_count", None),
                  json_mode="schema" if schema else None)


_json_mode_for: dict[str, str] = {}      # model -> first mode that worked


def _gen_openai(prompt, model, system, schema, temperature, http_client,
                effort_override=None, timeout=None) -> Result:
    import openai
    client = _openai(http_client)
    extra = {"timeout": timeout} if timeout else {}
    effort = os.environ.get("LLM_REASONING_EFFORT") if effort_override is None else effort_override
    if effort:
        extra["reasoning_effort"] = effort

    if not schema:
        resp = client.chat.completions.create(
            model=model, messages=_messages(system, prompt),
            temperature=temperature, **extra)
        return _result(resp, model, None)

    wanted = os.environ.get("LLM_JSON_MODE", "auto").strip().lower()
    if wanted != "auto" and wanted not in JSON_MODES:
        raise ValueError(f"LLM_JSON_MODE={wanted!r}; use auto, {', '.join(JSON_MODES)}")
    modes = [wanted] if wanted != "auto" else \
        list(JSON_MODES[JSON_MODES.index(_json_mode_for.get(model, "schema")):])

    last_err = None
    for mode in modes:
        sys_msg = system
        kw = dict(extra)
        if mode == "schema":
            kw["response_format"] = {"type": "json_schema", "json_schema": {
                "name": "response", "strict": True, "schema": strict_schema(schema)}}
        else:
            sys_msg = (system + "\n\n" if system else "") + _schema_instruction(schema)
            if mode == "object":
                kw["response_format"] = {"type": "json_object"}
        try:
            resp = client.chat.completions.create(
                model=model, messages=_messages(sys_msg, prompt),
                temperature=temperature, **kw)
        except (openai.BadRequestError, openai.UnprocessableEntityError,
                openai.NotFoundError) as e:
            # the endpoint doesn't support this response_format: degrade
            last_err = e
            continue
        r = _result(resp, model, mode)
        try:
            r.text = extract_json(r.text)
        except ValueError as e:
            last_err = e
            continue
        if wanted == "auto":
            _json_mode_for[model] = mode
        return r
    raise RuntimeError(f"{model} at {base_url()} produced no valid JSON "
                       f"(tried {', '.join(modes)}): {last_err}")


# ------------------------------------------------------------------- stream
class Stream:
    """Iterate for text deltas as the model writes them; once iteration ends,
    `.result` is the same Result generate() would have returned (JSON already
    cut from the text in object/prompt modes)."""

    def __init__(self, gen):
        self._gen, self.result = gen, None

    def __iter__(self):
        self.result = yield from self._gen


def stream(prompt: str, *, tier: str = "fast", system: str | None = None,
           schema: dict | None = None, temperature: float = 0.0,
           thinking: str | None = None, model: str | None = None,
           reasoning_effort: str | None = None, timeout: float | None = None,
             _http_client=None) -> Stream:
    """generate(), but the text arrives as it is written. Same arguments, same
    JSON-mode fallbacks: a mode the endpoint rejects up front is skipped before
    any text is yielded. If the finished text is not valid JSON, iteration
    raises; callers that showed partial output should fall back to generate()."""
    model = model or model_name(tier)
    if provider() == "gemini":
        return Stream(_stream_gemini(prompt, model, system, schema, temperature, thinking))
    return Stream(_stream_openai(prompt, model, system, schema, temperature, _http_client,
                                 reasoning_effort, timeout))


def _stream_gemini(prompt, model, system, schema, temperature, thinking):
    from google.genai import types
    cfg = dict(system_instruction=system, temperature=temperature)
    if schema:
        cfg.update(response_mime_type="application/json", response_schema=schema)
    if thinking:
        cfg["thinking_config"] = types.ThinkingConfig(thinking_level=thinking)
    parts, u = [], None
    for chunk in _gemini().models.generate_content_stream(
            model=model, contents=prompt, config=types.GenerateContentConfig(**cfg)):
        u = chunk.usage_metadata or u
        if chunk.text:
            parts.append(chunk.text)
            yield chunk.text
    return Result(text="".join(parts).strip(), model=model,
                  prompt_tokens=getattr(u, "prompt_token_count", None),
                  output_tokens=getattr(u, "candidates_token_count", None),
                  json_mode="schema" if schema else None)


def _stream_openai(prompt, model, system, schema, temperature, http_client,
                   effort_override=None, timeout=None):
    import openai
    client = _openai(http_client)
    extra = {"timeout": timeout} if timeout else {}
    effort = os.environ.get("LLM_REASONING_EFFORT") if effort_override is None else effort_override
    if effort:
        extra["reasoning_effort"] = effort
    if schema:
        wanted = os.environ.get("LLM_JSON_MODE", "auto").strip().lower()
        if wanted != "auto" and wanted not in JSON_MODES:
            raise ValueError(f"LLM_JSON_MODE={wanted!r}; use auto, {', '.join(JSON_MODES)}")
        modes = [wanted] if wanted != "auto" else \
            list(JSON_MODES[JSON_MODES.index(_json_mode_for.get(model, "schema")):])
    else:
        wanted, modes = None, [None]

    last_err = None
    for mode in modes:
        sys_msg, kw = system, dict(extra)
        if mode == "schema":
            kw["response_format"] = {"type": "json_schema", "json_schema": {
                "name": "response", "strict": True, "schema": strict_schema(schema)}}
        elif mode:
            sys_msg = (system + "\n\n" if system else "") + _schema_instruction(schema)
            if mode == "object":
                kw["response_format"] = {"type": "json_object"}
        try:
            resp = client.chat.completions.create(
                model=model, messages=_messages(sys_msg, prompt),
                temperature=temperature, stream=True, **kw)
        except (openai.BadRequestError, openai.UnprocessableEntityError,
                openai.NotFoundError) as e:
            last_err = e                     # rejected before any text: try the next mode
            continue
        parts = []
        for d in _restore_stream(c.choices[0].delta.content or "" for c in resp if c.choices):
            parts.append(d)
            yield d
        text = "".join(parts).strip()
        if mode:
            text = extract_json(text)        # raises ValueError: nothing to retract, caller falls back
            if wanted == "auto":
                _json_mode_for[model] = mode
        return Result(text=text, model=model, json_mode=mode)
    raise RuntimeError(f"{model} at {base_url()} rejected every JSON mode "
                       f"(tried {', '.join(m for m in modes if m)}): {last_err}")


def _messages(system, prompt):
    msgs = [{"role": "system", "content": system}] if system else []
    return protect_names(msgs + [{"role": "user", "content": prompt}])


def _result(resp, model, mode) -> Result:
    u = getattr(resp, "usage", None)
    return Result(text=restore_names(resp.choices[0].message.content or "").strip(), model=model,
                  prompt_tokens=getattr(u, "prompt_tokens", None),
                  output_tokens=getattr(u, "completion_tokens", None),
                  json_mode=mode)


# -------------------------------------------------------------- JSON helpers
def strict_schema(schema: dict) -> dict:
    """OpenAI strict mode: every object closes with additionalProperties=false
    and lists every property as required. The project's schemas already
    require all their fields, so this changes no meaning."""
    s = copy.deepcopy(schema)

    def fix(node):
        if isinstance(node, dict):
            if node.get("type") == "object" and "properties" in node:
                node["additionalProperties"] = False
                node["required"] = list(node["properties"])
            for v in node.values():
                fix(v)
        elif isinstance(node, list):
            for v in node:
                fix(v)
    fix(s)
    return s


def _schema_instruction(schema: dict) -> str:
    return ("Respond with ONLY a JSON object, no prose and no code fences, "
            "matching this JSON schema:\n" + json.dumps(schema))


def extract_json(text: str) -> str:
    """The JSON object in a reply, tolerating code fences and stray prose.
    Returns it re-serialized; raises ValueError if there is none."""
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.I)
    try:
        return json.dumps(json.loads(t))
    except json.JSONDecodeError:
        pass
    start, end = t.find("{"), t.rfind("}")
    if start >= 0 and end > start:
        try:
            return json.dumps(json.loads(t[start:end + 1]))
        except json.JSONDecodeError:
            pass
    raise ValueError(f"no JSON object in model output: {text[:200]!r}")
