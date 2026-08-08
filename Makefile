PY := .venv/bin/python
PORT ?= 8100

.PHONY: help setup crawl parse evalset index serve search eval eval-fast clean-index

help:
	@grep -E '^[a-z-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

setup:        ## create venv and install everything (core + ui + eval)
	uv venv && uv sync --extra ui --extra eval
	@test -f .env || (cp .env.example .env && echo "created .env — add your GEMINI_API_KEY")

crawl:        ## download session pages into sitemaps/boston-2026/ (skips cached)
	$(PY) sitemaps/fetch_sessions.py

parse:        ## HTML -> sitemaps/boston-2026-sessions.jsonl (+ coverage report)
	$(PY) sitemaps/parse_sessions.py

evalset:      ## rebuild evalset.jsonl from the session data
	$(PY) build_evalset.py

index:        ## chunk + embed + load Chroma (costs Gemini API calls)
	$(PY) index_sessions.py

serve:        ## run the web UI (override with: make serve PORT=8000)
	$(PY) -m uvicorn server:app --port $(PORT) --reload

search:       ## one-off CLI query: make search Q="durable agent state"
	$(PY) search.py "$(Q)"

eval:         ## full evaluation, exact + RAGAS-judged metrics
	$(PY) -W ignore eval_ragas.py

eval-fast:    ## exact retrieval metrics only — no judge, no API cost beyond retrieval
	$(PY) -W ignore eval_ragas.py --no-ragas

clean-index:  ## drop derived index artifacts (keeps crawled HTML and parsed JSONL)
	rm -rf chroma chunks.jsonl
