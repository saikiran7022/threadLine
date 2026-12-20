.PHONY: install demo demo-reset serve test site live live-small cases review auto auto-full week rejudge ingest cases-mine cases-github cases-seeds cases-sources reverse-caps reverse-signals sources eval migrate api switch help

help:
	@echo "make install          — pip install -r requirements.txt"
	@echo "make serve / demo     — local board at http://127.0.0.1:8080, no data changes"
	@echo "make demo-reset       — destructive: clears live queues; use only in disposable copies"
	@echo "make test             — Python and catalog tests (pytest, Node 18+)"
	@echo "make site             — rebuild site/data.js from data/*.json only"
	@echo "make live             — full live pipeline (needs network + LLM backend)"
	@echo "make live-small       — live pipeline, extract at most 25 papers + judge"
	@echo "make auto             — FULLY AUTOMATED: mine cases → auto-accept → ingest → correlate+judge → site"
	@echo "make auto-full        — auto + pull from external APIs (ClinicalTrials, SBIR, Patents)"
	@echo "make cases            — mine stalled-case candidates from Wikipedia (LLM)"
	@echo "make review           — interactive review of mined case candidates (optional)"
	@echo "make ingest           — paper ingest + extract + judge (skip case mining)"
	@echo "make cases-mine       — mine cases from Wikipedia only (skip paper ingest)"
	@echo "make cases-github     — mine cases from seed_cancelled_programs.json (parallel extract)"
	@echo "make cases-seeds      — run ALL curated seed files through LLM extractor"
	@echo "make cases-sources    — fetch seeds from external APIs (ClinicalTrials, SBIR, Patents)"
	@echo "make reverse-caps     — reverse-lookup: suggest new cases from extracted capabilities"
	@echo "make reverse-signals  — reverse-lookup: suggest new cases from high-scoring signals"
	@echo "make sources          — list all discovered ingest sources"
	@echo "make week             — weekly refresh: small arXiv pass + judge, then case mining"
	@echo "make rejudge          — backfill judge scores for pipeline signals missing them"
	@echo "make eval             — run golden-set matcher precision/recall"
	@echo "make migrate          — import existing JSON data into SQLite (run once)"
	@echo "make api              — start FastAPI server locally on port 8000"
	@echo "make switch           — show LLM provider profiles + current chains"
	@echo "  source scripts/switch.sh <profile>  — activate a profile (claude|claude2|cursor|cursor2|codex|auto|reset)"

install:
	python3 -m pip install -r requirements.txt

demo-reset:
	python3 -m pipeline.demo_reset

demo: serve

serve:
	python3 -m http.server 8080 --bind 127.0.0.1 --directory site

test:
	python3 -m pytest -q
	node --test tests/catalog.test.js

site:
	python3 -m pipeline.build_site

# Derive revival score + status for the stalled seed corpus, then rebuild the site.
# Deterministic and offline — no LLM calls. Safe to re-run (idempotent, never demotes).
status:
	python3 -m pipeline.derive_status
	python3 -m pipeline.build_site

live:
	python3 -m pipeline.run --judge

live-small:
	python3 -m pipeline.run --judge --extract-limit 25

cases:
	python3 -m pipeline.ingest_cases

review:
	python3 -m pipeline.review_cases

# Fully automated — zero human steps needed
auto:
	python3 -m pipeline.run --auto --judge

# Fully automated + external API case sources (ClinicalTrials, SBIR, Patents)
auto-full:
	python3 -m pipeline.run --auto --judge --case-sources

week:
	python3 -m pipeline.run --judge --extract-limit 25
	python3 -m pipeline.ingest_cases --max-pages 15

rejudge:
	python3 -m pipeline.rejudge
	python3 -m pipeline.build_site

ingest:
	python3 -m pipeline.run --judge --extract-limit 25

sources:
	python3 -m pipeline.ingest --list-sources

cases-mine:
	python3 -m pipeline.run --cases --cases-max-pages 20 --no-ingest

cases-github:
	python3 -m pipeline.run --cases-github --no-ingest

# Run all 6 curated seed files through the LLM extractor
cases-seeds:
	python3 -m pipeline.ingest_cases --seed-file data/seed_cancelled_programs.json
	python3 -m pipeline.ingest_cases --seed-file data/seed_vc_deeptech.json
	python3 -m pipeline.ingest_cases --seed-file data/seed_esa_cancelled.json
	python3 -m pipeline.ingest_cases --seed-file data/seed_gao_failures.json
	python3 -m pipeline.ingest_cases --seed-file data/seed_kickstarter_hardware.json
	python3 -m pipeline.ingest_cases --seed-file data/seed_retraction_research.json
	python3 -m pipeline.ingest_cases --seed-file data/seed_academic_gaps.json

# Fetch live seeds from external APIs: ClinicalTrials.gov, SBIR.gov, USPTO Patents
cases-sources:
	python3 -m pipeline.ingest_cases --case-sources

# Reverse-lookup: generate new case ideas from existing extracted capabilities
reverse-caps:
	python3 -m pipeline.reverse_lookup --from-capabilities

# Reverse-lookup: generate new case ideas from high-scoring signals
reverse-signals:
	python3 -m pipeline.reverse_lookup --from-signals

eval:
	python3 -m pipeline.eval_matcher

# Database
migrate:
	python3 -m pipeline.migrate

api:
	python3 -m uvicorn api.main:app --reload --port 8000

# Show available provider profiles and current active chains.
# To actually switch: source scripts/switch.sh <profile>
switch:
	@bash scripts/switch.sh list
