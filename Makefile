PY := .venv/bin/python
PORT ?= 8100
CONFS ?= london-2026 boston-2026 sf-2026 nyc-2026   # override: make crawl CONFS=sf-2026

.PHONY: help setup crawl parse evalset index insights serve search eval eval-fast eval-atlas eval-facts clean-index serve-public deploy-setup deploy feedback questions eval-injection

help:
	@grep -E '^[a-z-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

setup:        ## create venv and install everything (core + ui + eval)
	uv venv && uv sync --extra ui --extra eval
	@test -f .env || (cp .env.example .env && echo "created .env — add your API keys")

crawl:        ## download session pages for each of CONFS (skips cached)
	@for c in $(CONFS); do $(PY) sitemaps/fetch_sessions.py --conf $$c || exit 1; done

parse:        ## HTML -> sitemaps/<conf>-sessions.jsonl for each of CONFS (+ coverage)
	@for c in $(CONFS); do $(PY) sitemaps/parse_sessions.py --conf $$c || exit 1; done

evalset:      ## rebuild evalset.jsonl from the session data
	$(PY) build_evalset.py

index:        ## chunk + embed every parsed conference into one Chroma index (API cost)
	$(PY) index_sessions.py

insights:     ## cluster talks into themes + label them (insights/; cached, ~20 Gemini calls fresh)
	$(PY) build_insights.py

serve:        ## run the web UI: atlas at /, retrieval explorer at /explorer (PORT=8000 to override)
	@test -f chunks.jsonl -a -d chroma || { echo "No search index yet (chunks.jsonl, chroma/ are built locally, not in git). Run: make index"; exit 1; }
	$(PY) -m uvicorn server:app --port $(PORT) --reload

search:       ## one-off CLI query: make search Q="durable agent state"
	$(PY) search.py "$(Q)"

eval:         ## full evaluation, exact + RAGAS-judged metrics
	$(PY) -W ignore eval_ragas.py

eval-fast:    ## exact retrieval metrics only — no judge, no API cost beyond retrieval
	$(PY) -W ignore eval_ragas.py --no-ragas

starters:     ## prepare the answers behind the front page's suggested questions, then read them
	$(PY) starters.py

eval-facts:   ## questions about the program itself, checked against known facts (needs make serve)
	$(PY) eval_facts.py

eval-injection: ## try to make the Atlas say things it shouldn't (needs `make serve`)
	$(PY) eval_injection.py --show

eval-atlas:   ## Atlas answers: structure + retrieval checks (TAG=name; compare runs with eval_atlas.py compare)
	$(PY) eval_atlas.py run --tag $(or $(TAG),latest)

clean-index:  ## drop derived index artifacts (keeps crawled HTML and parsed JSONL)
	rm -rf chroma chunks.jsonl

serve-public: ## run the UI as deployed (limits, feedback to feedback/, no explorer)
	@test -f chunks.jsonl -a -d chroma || { echo "No search index yet. Run: make index"; exit 1; }
	ATLAS_PUBLIC=1 $(PY) -m uvicorn server:app --port $(PORT)

deploy-setup: ## one-time GCP setup: APIs, registry, Firestore, service account, secrets from .env
	deploy/setup.sh

deploy:       ## build on Cloud Build and deploy the Atlas to Cloud Run (public, rate-limited)
	deploy/deploy.sh

feedback:     ## testers' feedback (FROM=firestore for the deployed app)
	$(PY) feedback.py $(if $(filter firestore,$(FROM)),--firestore)

questions:    ## what visitors ask, and what the talks don't cover (FROM=firestore for the deployed app)
	$(PY) questions.py $(if $(filter firestore,$(FROM)),--firestore)
