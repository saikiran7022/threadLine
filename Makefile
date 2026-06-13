.PHONY: install demo demo-reset site live live-small cases review week rejudge ingest cases-mine cases-github sources eval help

help:
	@echo "make install     — pip install -r requirements.txt"
	@echo "make demo        — offline pipeline + rebuild site/data.js"
	@echo "make demo-reset  — clear fixture seen_ids so demo re-ingests"
	@echo "make site        — rebuild site/data.js from data/*.json only"
	@echo "make live        — full live pipeline (needs network + LLM backend)"
	@echo "make live-small  — live pipeline, extract at most 25 papers + judge"
	@echo "make cases       — mine stalled-case candidates from Wikipedia (LLM)"
	@echo "make review      — interactive review of mined case candidates"
	@echo "make ingest      — paper ingest + extract + judge (skip case mining)"
	@echo "make cases-mine  — mine cases from Wikipedia only (skip paper ingest)"
	@echo "make cases-github— mine cases from seed_cancelled_programs.json (parallel extract; THREADLINE_SEED_WORKERS)"
	@echo "make sources     — list all discovered ingest sources"
	@echo "make week        — weekly refresh: small arXiv pass + judge, then case mining"
	@echo "make rejudge     — backfill judge scores for pipeline signals missing them"
	@echo "make eval        — run golden-set matcher precision/recall"

install:
	python3 -m pip install -r requirements.txt

demo-reset:
	python3 -m pipeline.demo_reset

demo: demo-reset
	python3 -m pipeline.run --dry-run

site:
	python3 -m pipeline.build_site

live:
	python3 -m pipeline.run --judge

live-small:
	python3 -m pipeline.run --judge --extract-limit 25

cases:
	python3 -m pipeline.ingest_cases

review:
	python3 -m pipeline.review_cases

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

eval:
	python3 -m pipeline.eval_matcher
