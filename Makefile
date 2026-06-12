.PHONY: install demo site live help

help:
	@echo "make install  — pip install -r requirements.txt"
	@echo "make demo     — offline pipeline + rebuild site/data.js"
	@echo "make site     — rebuild site/data.js from data/*.json only"
	@echo "make live     — full live pipeline (needs network + LLM backend)"

install:
	python3 -m pip install -r requirements.txt

demo:
	python3 -m pipeline.run --dry-run

site:
	python3 -m pipeline.build_site

live:
	python3 -m pipeline.run --judge
