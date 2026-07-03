"""Tests for scripts/everyday_unlocks_lib.py and scripts/gen_everyday_unlocks.py.

Round-1 fix: gen_everyday_unlocks.py (the default --gen target baked into
merge_everyday_unlocks.py) used to define its own weaker local copy of
CANON_FIELDS/CANON_BLOCKERS/C() instead of importing the shared, stricter
validator from everyday_unlocks_lib.py (score range + impact/diff shape
assertions). It also carried dead argparse/shutil/sys/datetime imports and
an unused ROOT/DATA/CASES(Path) trio. These tests guard against regressions.
"""
from __future__ import annotations

import importlib
import re
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"


def test_gen_everyday_unlocks_imports_shared_C():
    text = (SCRIPTS_DIR / "gen_everyday_unlocks.py").read_text()
    assert "from everyday_unlocks_lib import C" in text
    # the local, weaker copies must be gone
    assert "CANON_FIELDS = {" not in text
    assert "CANON_BLOCKERS = {" not in text
    assert not re.search(r"^def C\(", text, re.MULTILINE)


def test_gen_everyday_unlocks_has_no_dead_imports_or_paths():
    text = (SCRIPTS_DIR / "gen_everyday_unlocks.py").read_text()
    assert "import argparse" not in text
    assert "import shutil" not in text
    assert "from datetime import datetime" not in text
    assert 'CASES = DATA / "cases.json"' not in text
    assert "ROOT = Path(__file__)" not in text


def test_gen_everyday_unlocks_module_loads_and_validates(monkeypatch):
    """Importing the module exercises every C() call; if the shared
    validator's stricter assertions (score range, impact/diff shape) ever
    rejected a real entry, this import would raise AssertionError."""
    sys.path.insert(0, str(SCRIPTS_DIR))
    for name in ("gen_everyday_unlocks", "everyday_unlocks_lib"):
        sys.modules.pop(name, None)
    mod = importlib.import_module("gen_everyday_unlocks")
    assert isinstance(mod.CASES, list)
    assert len(mod.CASES) > 100
    assert all("from" in c and "score" in c for c in mod.CASES)


def test_C_validator_rejects_bad_score():
    sys.path.insert(0, str(SCRIPTS_DIR))
    lib = importlib.import_module("everyday_unlocks_lib")
    with pytest.raises(AssertionError):
        lib.C("Bad", "era", "revived", 150, "Energy", ["Transport"], "Energy density",
              "b", "t", "bl", "u", "n",
              [["a", "b"], ["c", "d"]],
              [["a", "b", "c"], ["d", "e", "f"]])


def test_C_validator_rejects_bad_impact_shape():
    sys.path.insert(0, str(SCRIPTS_DIR))
    lib = importlib.import_module("everyday_unlocks_lib")
    with pytest.raises(AssertionError):
        lib.C("Bad", "era", "revived", 50, "Energy", ["Transport"], "Energy density",
              "b", "t", "bl", "u", "n",
              [["only-one-element"]],  # bad: not a 2-tuple
              [["a", "b", "c"], ["d", "e", "f"]])


def test_C_validator_rejects_bad_diff_shape():
    sys.path.insert(0, str(SCRIPTS_DIR))
    lib = importlib.import_module("everyday_unlocks_lib")
    with pytest.raises(AssertionError):
        lib.C("Bad", "era", "revived", 50, "Energy", ["Transport"], "Energy density",
              "b", "t", "bl", "u", "n",
              [["a", "b"], ["c", "d"]],
              [["only", "two"]])  # bad: diff rows must have 3 elements


def test_C_validator_rejects_bad_unlocks_entry():
    """Round-4 fix: C() used to validate `frm` and `blockerType` against
    their canonical sets but never checked that every entry in `unlocks` is
    itself a valid field -- letting a blockerType-shaped value (e.g.
    'Regulation & public trust') slip into `unlocks` by copy-paste mistake."""
    sys.path.insert(0, str(SCRIPTS_DIR))
    lib = importlib.import_module("everyday_unlocks_lib")
    with pytest.raises(AssertionError):
        lib.C("Bad", "era", "revived", 50, "Energy", ["Regulation & public trust"], "Energy density",
              "b", "t", "bl", "u", "n",
              [["a", "b"], ["c", "d"]],
              [["a", "b", "c"], ["d", "e", "f"]])


def test_C_validator_rejects_self_referencing_unlocks():
    """Round-6 fix: C() validated that every `unlocks` entry is a canonical
    field, but never checked that `frm` itself isn't among them -- letting a
    copy-pasted case list its own field as something it "unlocks", which
    directly undermines ThreadLine's cross-field premise (see
    scripts/_id_utils.py's cross_field_unlocks() docstring)."""
    sys.path.insert(0, str(SCRIPTS_DIR))
    lib = importlib.import_module("everyday_unlocks_lib")
    with pytest.raises(AssertionError):
        lib.C("Bad", "era", "revived", 50, "Energy", ["Energy", "Transport"], "Energy density",
              "b", "t", "bl", "u", "n",
              [["a", "b"], ["c", "d"]],
              [["a", "b", "c"], ["d", "e", "f"]])


def test_C_validator_accepts_valid_case():
    sys.path.insert(0, str(SCRIPTS_DIR))
    lib = importlib.import_module("everyday_unlocks_lib")
    case = lib.C("Good", "era", "revived", 50, "Energy", ["Transport"], "Energy density",
                  "b", "t", "bl", "u", "n",
                  [["a", "b"], ["c", "d"]],
                  [["a", "b", "c"], ["d", "e", "f"]])
    assert case["title"] == "Good"
    assert case["score"] == 50
