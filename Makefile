.PHONY: install demo demo-reset site live live-small cases review help

help:
	@echo "make install     — pip install -r requirements.txt"
	@echo "make demo        — offline pipeline + rebuild site/data.js"
	@echo "make demo-reset  — clear fixture seen_ids so demo re-ingests"
	@echo "make site        — rebuild site/data.js from data/*.json only"
	@echo "make live        — full live pipeline (needs network + LLM backend)"
	@echo "make live-small  — live pipeline, extract at most 25 papers + judge"
	@echo "make cases       — mine stalled-case candidates from Wikipedia (LLM)"
	@echo "make review      — interactive review of mined case candidates"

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
