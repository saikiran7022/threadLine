.PHONY: install test demo demo-reset status site live live-small cases review auto auto-full week rejudge ingest cases-mine cases-github cases-seeds cases-sources sources eval migrate api switch help

help:
	@echo "make install          — pip install -r requirements.txt"
	@echo "make test             — run test suite (python3 -m pytest -q)"
	@echo "make demo             — offline pipeline + rebuild site/data.js"
	@echo "make demo-reset       — clear fixture seen_ids so demo re-ingests"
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

test:
	python3 -m pytest -q

demo-reset:
	python3 -m pipeline.demo_reset

demo: demo-reset
	python3 -m pipeline.run --dry-run

site:
	rm -f site/data-detail-*.js
	python3 -m pipeline.build_site

# Derive revival score + status for the stalled seed corpus, then rebuild the site.
# Deterministic and offline — no LLM calls. Safe to re-run (idempotent, never demotes).
status:
	python3 -m pipeline.derive_status
	rm -f site/data-detail-*.js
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
	rm -f site/data-detail-*.js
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

# NOTE: reverse-caps / reverse-signals targets removed — they invoked
# pipeline.reverse_lookup, which does not exist in this repo (never
# implemented despite being documented). Re-add here once that module lands.

eval:
	python3 -m pipeline.eval_matcher

# Database
migrate:
	python3 -m pipeline.migrate

api:
	uvicorn api.main:app --reload --port 8000

# Show available provider profiles and current active chains.
# To actually switch: source scripts/switch.sh <profile>
switch:
	@bash scripts/switch.sh list
