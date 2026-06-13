"""
Source plugin interface for ThreadLine ingest.
Each source fetches papers/projects from an external API and returns
normalized dicts for the extraction pipeline.
"""
from __future__ import annotations
from abc import ABC, abstractmethod


class Source(ABC):
    """A discoverable source plugin. Subclasses are auto-registered if they
    live in pipeline/sources/ and inherit from Source."""

    name: str          # unique key, e.g. "arxiv", "semantic_scholar"
    label: str         # human-readable, e.g. "arXiv"

    @abstractmethod
    def fetch(self, config: dict) -> list[dict]:
        """Return a list of normalized paper dicts.

        Each dict must have:
          - id: str (unique identifier; source prefix added by ingest runner)
          - source: str (source name)
          - title: str
          - abstract: str (may be empty for non-paper sources)
          - published: str (ISO-format datetime or date)
          - url: str
          - category: str (source-specific category or field)

        The config dict comes from sources_config.json for this source.
        """
        ...
