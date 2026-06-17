#!/usr/bin/env python3
"""Wave 17 — capstone cases to cross 1,000 everyday cross-domain unlocks."""
from __future__ import annotations
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from everyday_unlocks_lib import C  # noqa: E402

CASES: list[dict] = []

CASES += [
    C("The Smartphone", "Separate gadgets · everything in one pocket device", "revived", 97,
      "Consumer Tech", ["Computing & AI", "Materials & Chem", "Energy"], "Manufacturing precision & scale",
      "The defining everyday device fused dozens of separate unlocks — touch, camera, GPS, radios, battery, apps — into one pocket computer.",
      "People carried a phone, camera, GPS, music player, calculator and more as separate gadgets.",
      "Putting a powerful, all-day, connected computer with a great screen in a pocket required dozens of technologies to mature at once.",
      "Capacitive multi-touch, energy-dense batteries, tiny cameras and sensors, mobile chips, fast radios and app stores converged in one device.",
      "The smartphone is the everyday portal to computing, communication, media, payments and the internet for most of humanity.",
      [["one device", "many gadgets"], ["touch+camera", "+GPS+radios"], ["app", "ecosystem"], ["most", "of humanity"]],
      [["gadgets", "many separate", "one device"], ["computing", "at a desk", "in your pocket"], ["access", "few tools", "everything"]]),

    C("Rechargeable Household Batteries", "Throwaway cells · reusable everyday power", "revived", 50,
      "Consumer Tech", ["Energy", "Materials & Chem"], "Energy density",
      "Cutting the cost and waste of disposable AA/AAA cells came from rechargeable chemistries good enough to reuse hundreds of times.",
      "Remotes, toys and gadgets burned through disposable alkaline cells, costly and wasteful.",
      "An affordable rechargeable cell matching alkaline convenience and capacity was needed.",
      "Low-self-discharge NiMH (and now USB-C lithium) AA/AAA cells recharge hundreds of times, ready off the shelf.",
      "Rechargeable household batteries power everyday devices reusably, cutting cost and disposable-cell waste.",
      [["reuse", "hundreds of times"], ["less", "cost + waste"], ["NiMH", "+ USB-C lithium"], ["off-the-shelf", "ready"]],
      [["cells", "throwaway", "rechargeable"], ["waste", "high", "cut"], ["cost", "ongoing", "one-time-ish"]]),
]
