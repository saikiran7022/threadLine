window.THREADLINE_DATA = {
 "meta": {
  "schema_version": 1
 },
 "fields": [
  "Energy",
  "Transport",
  "Aerospace",
  "Computing & AI",
  "Materials & Chem",
  "Manufacturing",
  "Consumer Tech",
  "Earth & Resources"
 ],
 "cases": [
  {
   "id": "ev",
   "title": "The Electric Car",
   "era": "1899 / GM EV1 \u00b7 1996",
   "status": "revived",
   "score": 99,
   "from": "Transport",
   "unlocks": [
    "Consumer Tech"
   ],
   "blurb": "Killed twice by one number: battery energy density. The fix matured in laptops, not garages.",
   "then": "Electric cars outsold gasoline cars around 1900 and returned with GM's EV1 in 1996 \u2014 leased, loved, and crushed by 2003.",
   "blocker": "Lead-acid and NiMH batteries couldn't deliver range or cost parity. The auto industry alone had no economic path to better cells.",
   "blockerType": "Energy density",
   "unlock": "Lithium-ion chemistry was commercialized for camcorders and laptops in the 1990s. Consumer electronics volume drove a relentless cost/density learning curve that automotive R&D never could.",
   "now": "EVs are roughly one in five new cars sold globally; battery pack prices have fallen ~90% since 2010.",
   "impact": [
    [
     "~20%",
     "of global CO2 is transport"
    ],
    [
     "\u224890%",
     "battery cost drop since 2010"
    ],
    [
     "1 in 5",
     "new cars sold are electric"
    ],
    [
     "2nd life",
     "grid storage from old packs"
    ]
   ],
   "diff": [
    [
     "battery cost",
     "~$1,000+ / kWh class",
     "~$100 / kWh class"
    ],
    [
     "energy density",
     "NiMH, range ~100 mi",
     "Li-ion / LFP, 300+ mi common"
    ],
    [
     "charging",
     "essentially none",
     "millions of public chargers"
    ],
    [
     "policy pull",
     "none",
     "ZEV mandates, phase-out dates"
    ]
   ]
  },
  {
   "id": "nn",
   "title": "Neural Networks",
   "era": "Perceptron \u00b7 1958",
   "status": "revived",
   "score": 100,
   "from": "Computing & AI",
   "unlocks": [
    "Consumer Tech"
   ],
   "blurb": "Two AI winters. The thaw came from an industry built to render video games faster.",
   "then": "Rosenblatt's perceptron (1958) promised machines that learn. Funding collapsed twice \u2014 1970s and late 80s \u2014 as compute fell hopelessly short of the math.",
   "blocker": "Training deep networks needed massively parallel floating-point compute that simply didn't exist at accessible cost.",
   "blockerType": "Compute cost",
   "unlock": "Gaming GPUs \u2014 built to push pixels \u2014 turned out to be near-perfect matrix engines. CUDA (2007) made them programmable, and a 50-year-old idea suddenly worked.",
   "now": "Deep learning underpins modern AI; the same cross-field accident is now repeating as AI itself unlocks other stalled fields.",
   "impact": [
    [
     "50 yrs",
     "from idea to unlock"
    ],
    [
     "GPUs",
     "came from gaming, not research"
    ],
    [
     "meta",
     "AI now unblocks other fields"
    ],
    [
     "\u221e",
     "downstream revival multiplier"
    ]
   ],
   "diff": [
    [
     "parallel compute",
     "supercomputer-only",
     "commodity GPUs everywhere"
    ],
    [
     "training data",
     "hand-curated, tiny",
     "internet-scale corpora"
    ],
    [
     "algorithms",
     "backprop known, untrainable",
     "transformers + scaling laws"
    ],
    [
     "funding climate",
     "two AI winters",
     "largest R&D wave in history"
    ]
   ]
  },
  {
   "id": "geo",
   "title": "Enhanced Geothermal",
   "era": "Fenton Hill \u00b7 1974",
   "status": "motion",
   "score": 91,
   "from": "Energy",
   "unlocks": [
    "Earth & Resources",
    "Computing & AI"
   ],
   "blurb": "Hot dry rock was proven in the 70s, then shelved. The shale industry accidentally built its missing toolkit.",
   "then": "Los Alamos drilled the first hot-dry-rock system at Fenton Hill in the 1970s: heat is everywhere underground, if you can reach it and fracture it.",
   "blocker": "Drilling deep into hard rock was too slow and too expensive; reservoir creation was unreliable.",
   "blockerType": "Drilling & extraction cost",
   "unlock": "Horizontal drilling, polycrystalline bits, and fiber-optic downhole sensing \u2014 perfected by the oil & gas shale boom \u2014 transferred almost directly. ML-driven drilling optimization stacked on top.",
   "now": "Next-gen geothermal pilots have demonstrated commercial output and signed utility-scale power agreements; 24/7 clean baseload anywhere is the prize.",
   "impact": [
    [
     "24/7",
     "clean baseload, no sun or wind needed"
    ],
    [
     "~70%",
     "faster drilling vs early pilots"
    ],
    [
     "O&G",
     "workforce transfers directly"
    ],
    [
     "TW-scale",
     "heat resource under our feet"
    ]
   ],
   "diff": [
    [
     "drilling",
     "vertical, slow, bespoke",
     "horizontal, shale-honed, fast"
    ],
    [
     "downhole sensing",
     "nearly blind",
     "fiber-optic distributed sensing"
    ],
    [
     "well economics",
     "research budgets only",
     "repeatable, cost curve forming"
    ],
    [
     "demand",
     "cheap fossil baseload",
     "24/7 clean power premium"
    ]
   ]
  },
  {
   "id": "osmo",
   "title": "Osmotic (Blue) Power",
   "era": "Loeb \u00b7 1973 / Statkraft \u00b7 2013",
   "status": "motion",
   "score": 70,
   "from": "Energy",
   "unlocks": [
    "Materials & Chem"
   ],
   "blurb": "River-meets-sea salinity energy. Shut down in 2013 over membranes; nanofluidics reopened the file.",
   "then": "Sidney Loeb proposed harvesting the chemical energy released where freshwater meets seawater. Norway's Statkraft ran the first plant in 2009.",
   "blocker": "Membrane power density was ~1 W/m\u00b2 \u2014 far below the ~5 W/m\u00b2 needed for economic viability. Statkraft shut the program in 2013.",
   "blockerType": "Membrane / interface efficiency",
   "unlock": "2D materials and nanofluidic membranes from battery and desalination research raised lab power densities by orders of magnitude.",
   "now": "New pilots are operating at river deltas in Europe; estuary power is back on the table as steady, weather-independent renewable generation.",
   "impact": [
    [
     "always-on",
     "no intermittency"
    ],
    [
     "deltas",
     "co-located with cities"
    ],
    [
     "100\u00d7+",
     "lab power-density gains"
    ],
    [
     "water+",
     "co-benefit: purification R&D"
    ]
   ],
   "diff": [
    [
     "membranes",
     "cellulose acetate, ~1 W/m\u00b2",
     "2D / nanofluidic, orders higher in lab"
    ],
    [
     "materials science",
     "trial-and-error",
     "computational membrane design"
    ],
    [
     "renewables market",
     "niche",
     "baseload-gap premium"
    ],
    [
     "pilots",
     "one, cancelled",
     "new delta pilots operating"
    ]
   ]
  },
  {
   "id": "sail",
   "title": "Solar Sails",
   "era": "Tsander concept \u00b7 1924",
   "status": "revived",
   "score": 89,
   "from": "Aerospace",
   "unlocks": [
    "Manufacturing",
    "Consumer Tech"
   ],
   "blurb": "A century-old propulsion idea that waited for film manufacturing and phone-grade electronics.",
   "then": "Soviet engineers proposed sailing on sunlight in the 1920s. NASA studied it for a Halley's Comet mission in the 70s \u2014 and cancelled it.",
   "blocker": "No way to manufacture, package, and deploy huge, micron-thin reflective films; spacecraft avionics were too heavy for tiny sail craft.",
   "blockerType": "Material limits",
   "unlock": "Ultrathin polymer film production matured in industrial manufacturing, while smartphone-class miniaturized electronics enabled CubeSats light enough for sails to push.",
   "now": "LightSail 2 demonstrated controlled solar sailing in Earth orbit in 2019; NASA's ACS3 followed. Propellant-free deep-space travel is now a real mission option.",
   "impact": [
    [
     "0 kg",
     "propellant required"
    ],
    [
     "95 yrs",
     "concept-to-flight"
    ],
    [
     "CubeSat",
     "class missions enabled"
    ],
    [
     "interstellar",
     "precursor tech (Breakthrough Starshot)"
    ]
   ],
   "diff": [
    [
     "sail film",
     "unmanufacturable at scale",
     "micron-thin rolls, foldable booms"
    ],
    [
     "avionics mass",
     "tens of kilograms",
     "grams \u2014 phone-grade chips"
    ],
    [
     "launch cost",
     "flagship-only",
     "rideshare CubeSat slots"
    ],
    [
     "flight proof",
     "paper studies",
     "LightSail 2, ACS3 flown"
    ]
   ]
  },
  {
   "id": "msr",
   "title": "Molten Salt Reactors",
   "era": "Oak Ridge MSRE \u00b7 1965\u201369",
   "status": "motion",
   "score": 74,
   "from": "Energy",
   "unlocks": [
    "Materials & Chem",
    "Computing & AI"
   ],
   "blurb": "Ran successfully for four years, then defunded. Modern alloys and simulation are restarting it.",
   "then": "Oak Ridge's Molten Salt Reactor Experiment ran 1965\u201369: low-pressure, meltdown-resistant, walk-away-safe nuclear. The program was cancelled for political and budget reasons.",
   "blocker": "Long-term salt corrosion of structural alloys was unsolved, and licensing a novel reactor without modern modeling was practically impossible.",
   "blockerType": "Material limits",
   "unlock": "Advanced nickel alloys and high-fidelity multiphysics simulation (digital twins) now address corrosion qualification and give regulators evidence decades of physical testing once required.",
   "now": "Multiple MSR programs are under construction or licensing worldwide, including thorium-fueled designs \u2014 a 55-year-old experiment resuming mid-sentence.",
   "impact": [
    [
     "walk-away",
     "safe by physics"
    ],
    [
     "low-pressure",
     "no containment dome economics"
    ],
    [
     "thorium",
     "abundant fuel option"
    ],
    [
     "heat",
     "industrial process heat co-product"
    ]
   ],
   "diff": [
    [
     "alloys",
     "Hastelloy-N, corrosion open",
     "advanced Ni alloys + additive mfg"
    ],
    [
     "modeling",
     "slide rules, hand calcs",
     "multiphysics digital twins"
    ],
    [
     "licensing",
     "no pathway for novelty",
     "advanced-reactor frameworks"
    ],
    [
     "politics",
     "program defunded",
     "energy-security tailwind"
    ]
   ]
  },
  {
   "id": "ss",
   "title": "Quiet Supersonic Flight",
   "era": "Concorde \u00b7 1976\u20132003",
   "status": "motion",
   "score": 73,
   "from": "Aerospace",
   "unlocks": [
    "Computing & AI",
    "Materials & Chem"
   ],
   "blurb": "Concorde died of economics and a boom ban. CFD at modern compute scale reshaped the boom itself.",
   "then": "Concorde flew passengers at Mach 2 for 27 years, but overland supersonic flight was banned over sonic booms, strangling routes and economics. Retired 2003.",
   "blocker": "Sonic boom regulation locked out most routes; aluminum airframes and 1960s engines made fuel burn ruinous.",
   "blockerType": "Compute cost",
   "unlock": "Boom-shaping was always theoretically possible \u2014 but only modern CFD on cheap massive compute could optimize a full airframe to turn the boom into a 'thump'. Carbon composites fixed the weight side.",
   "now": "NASA's X-59 low-boom demonstrator rolled out to fly the data that could overturn the overland ban; startups are building composite supersonic airliners.",
   "impact": [
    [
     "\u00bd",
     "flight times on long-haul"
    ],
    [
     "75 dB",
     "'thump' vs 105 dB boom target"
    ],
    [
     "regulation",
     "data to rewrite a 50-yr ban"
    ],
    [
     "SAF",
     "designed for sustainable fuels"
    ]
   ],
   "diff": [
    [
     "aero design",
     "wind tunnels + intuition",
     "full-airframe CFD optimization"
    ],
    [
     "airframe",
     "aluminum",
     "carbon composite"
    ],
    [
     "boom",
     "105 dB bang, banned",
     "~75 dB 'thump' target, X-59 data"
    ],
    [
     "fuel",
     "kerosene-only economics",
     "SAF-compatible designs"
    ]
   ]
  },
  {
   "id": "air",
   "title": "Cargo Airships",
   "era": "stalled \u00b7 1937",
   "status": "watch",
   "score": 52,
   "from": "Transport",
   "unlocks": [
    "Materials & Chem",
    "Computing & AI"
   ],
   "blurb": "Frozen since the Hindenburg. Composites, weather AI, and autonomy quietly removed most of the original blockers.",
   "then": "Airships moved people and freight across oceans in the 1930s until the Hindenburg disaster and WWII ended the era almost overnight.",
   "blocker": "Flammable hydrogen, weak weather forecasting, huge ground crews, and fragile envelope materials made operations dangerous and uneconomic.",
   "blockerType": "Material limits",
   "unlock": "Laminated composite envelopes, helium handling, AI weather routing, and drone-derived autonomous flight control address nearly every 1937 failure mode.",
   "now": "Several heavy-lift airship programs are in flight test, targeting low-carbon freight to roadless regions \u2014 mines, disaster zones, the Arctic.",
   "impact": [
    [
     "~80\u201390%",
     "less CO2 than air freight"
    ],
    [
     "no runway",
     "serves roadless regions"
    ],
    [
     "heavy-lift",
     "outsize cargo (turbine blades)"
    ],
    [
     "watchlist",
     "economics still unproven"
    ]
   ],
   "diff": [
    [
     "envelope",
     "doped cotton / fragile",
     "laminated composites"
    ],
    [
     "lifting gas",
     "flammable hydrogen",
     "helium / safe handling"
    ],
    [
     "weather",
     "days-out guesswork",
     "AI routing + nowcasting"
    ],
    [
     "crew",
     "hundreds on the ground",
     "autonomy-assisted ops"
    ]
   ]
  },
  {
   "id": "tpv",
   "title": "Thermophotovoltaics",
   "era": "first demos \u00b7 1960s",
   "status": "motion",
   "score": 80,
   "from": "Energy",
   "unlocks": [
    "Aerospace",
    "Materials & Chem"
   ],
   "blurb": "Turning glowing heat directly into electricity idled at ~20% efficiency for decades \u2014 until space-solar cell tech crossed over.",
   "then": "TPV \u2014 photovoltaic cells tuned to capture the glow of extremely hot objects \u2014 was demonstrated in the 1960s but stayed a curiosity.",
   "blocker": "Conversion efficiency stalled around 20%, below any practical threshold for storage or generation.",
   "blockerType": "Membrane / interface efficiency",
   "unlock": "Multi-junction cell architectures developed for space solar arrays, plus photonic engineering of emitted spectra, pushed TPV past 40% efficiency in 2022.",
   "now": "TPV is the conversion layer for 'thermal battery' startups storing cheap renewable electricity as white-hot heat in carbon blocks \u2014 grid storage with no moving parts.",
   "impact": [
    [
     "40%+",
     "efficiency milestone (2022)"
    ],
    [
     "no moving",
     "parts in the whole stack"
    ],
    [
     "$/kWh",
     "potentially below lithium grid storage"
    ],
    [
     "industry",
     "decarbonizes process heat"
    ]
   ],
   "diff": [
    [
     "cell efficiency",
     "~20% ceiling",
     "40%+ demonstrated"
    ],
    [
     "cell architecture",
     "single junction",
     "multi-junction (space heritage)"
    ],
    [
     "emitter control",
     "none",
     "engineered photonic spectra"
    ],
    [
     "storage demand",
     "no market",
     "renewable-surplus gold rush"
    ]
   ]
  }
 ],
 "signals": [
  {
   "date": "JUN 09",
   "channel": "paper",
   "headline": "Nanofluidic membrane paper reports record salinity-gradient power density at pilot scale",
   "caseId": "osmo",
   "delta": 4,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "JUN 05",
   "channel": "pilot",
   "headline": "Next-gen geothermal site posts sustained output above contracted capacity",
   "caseId": "geo",
   "delta": 3,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "MAY 29",
   "channel": "flight test",
   "headline": "Low-boom demonstrator completes acoustic-validation flight series over land",
   "caseId": "ss",
   "delta": 5,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "MAY 22",
   "channel": "patent",
   "headline": "Roll-to-roll process patent for sub-micron reflective films cuts sail production cost",
   "caseId": "sail",
   "delta": 2,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "MAY 18",
   "channel": "regulation",
   "headline": "Advanced-reactor licensing framework accepts digital-twin evidence for materials qualification",
   "caseId": "msr",
   "delta": 4,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "MAY 11",
   "channel": "industry",
   "headline": "Thermal-battery startup announces grid-scale TPV storage deployment contract",
   "caseId": "tpv",
   "delta": 3,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "MAY 03",
   "channel": "flight test",
   "headline": "Heavy-lift airship completes extended autonomous endurance flight",
   "caseId": "air",
   "delta": 2,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "APR 27",
   "channel": "paper",
   "headline": "Drilling-optimization model trained on shale data halves nonproductive time in hard rock",
   "caseId": "geo",
   "delta": 2,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density (cross-field: Materials & Chem)",
   "caseId": "ev",
   "delta": 1,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density (cross-field: Materials & Chem)",
   "caseId": "osmo",
   "delta": 1,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density (cross-field: Materials & Chem)",
   "caseId": "sail",
   "delta": 1,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density (cross-field: Materials & Chem)",
   "caseId": "msr",
   "delta": 1,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density (cross-field: Materials & Chem)",
   "caseId": "air",
   "delta": 1,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density (cross-field: Materials & Chem)",
   "caseId": "tpv",
   "delta": 1,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Distributed fiber-optic sensing for real-time fracture mapping in hard-rock drilling (cross-field: Earth & Resources)",
   "caseId": "nn",
   "delta": 1,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Distributed fiber-optic sensing for real-time fracture mapping in hard-rock drilling (cross-field: Earth & Resources)",
   "caseId": "geo",
   "delta": 1,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Distributed fiber-optic sensing for real-time fracture mapping in hard-rock drilling (cross-field: Earth & Resources)",
   "caseId": "ss",
   "delta": 1,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Photonic spectral shaping pushes thermophotovoltaic junction efficiency beyond prior records (cross-field: Materials & Chem)",
   "caseId": "osmo",
   "delta": 1,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Photonic spectral shaping pushes thermophotovoltaic junction efficiency beyond prior records (cross-field: Materials & Chem)",
   "caseId": "tpv",
   "delta": 1,
   "sources": [],
   "provenance": "seed",
   "taxonomy": {
    "intersection_ids": [],
    "intersection_labels": [],
    "capability_classes": [],
    "case_classes": []
   },
   "scores": {
    "extraction_confidence": null,
    "judge": null
   }
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density (cross-field: Materials & Chem)",
   "caseId": "ev",
   "delta": 1,
   "sources": [
    {
     "url": "https://example.org/fix.0001",
     "title": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density",
     "arxiv_id": "fix.0001"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "energy.density"
    ],
    "intersection_labels": [
     "Energy density"
    ],
    "capability_classes": [
     "energy.density",
     "interface.efficiency",
     "manufacturing.precision",
     "material.limits"
    ],
    "case_classes": [
     "energy.density"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Energy density \u2014 overlapping the blocker for \u201cThe Electric Car\u201d."
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density (cross-field: Materials & Chem)",
   "caseId": "osmo",
   "delta": 1,
   "sources": [
    {
     "url": "https://example.org/fix.0001",
     "title": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density",
     "arxiv_id": "fix.0001"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "interface.efficiency"
    ],
    "intersection_labels": [
     "Membrane / interface efficiency"
    ],
    "capability_classes": [
     "energy.density",
     "interface.efficiency",
     "manufacturing.precision",
     "material.limits"
    ],
    "case_classes": [
     "interface.efficiency"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Membrane / interface efficiency \u2014 overlapping the blocker for \u201cOsmotic (Blue) Power\u201d."
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density (cross-field: Materials & Chem)",
   "caseId": "sail",
   "delta": 1,
   "sources": [
    {
     "url": "https://example.org/fix.0001",
     "title": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density",
     "arxiv_id": "fix.0001"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "material.limits"
    ],
    "intersection_labels": [
     "Material limits"
    ],
    "capability_classes": [
     "energy.density",
     "interface.efficiency",
     "manufacturing.precision",
     "material.limits"
    ],
    "case_classes": [
     "material.limits"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Material limits \u2014 overlapping the blocker for \u201cSolar Sails\u201d."
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density (cross-field: Materials & Chem)",
   "caseId": "msr",
   "delta": 1,
   "sources": [
    {
     "url": "https://example.org/fix.0001",
     "title": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density",
     "arxiv_id": "fix.0001"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "material.limits"
    ],
    "intersection_labels": [
     "Material limits"
    ],
    "capability_classes": [
     "energy.density",
     "interface.efficiency",
     "manufacturing.precision",
     "material.limits"
    ],
    "case_classes": [
     "material.limits"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Material limits \u2014 overlapping the blocker for \u201cMolten Salt Reactors\u201d."
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density (cross-field: Materials & Chem)",
   "caseId": "air",
   "delta": 1,
   "sources": [
    {
     "url": "https://example.org/fix.0001",
     "title": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density",
     "arxiv_id": "fix.0001"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "material.limits"
    ],
    "intersection_labels": [
     "Material limits"
    ],
    "capability_classes": [
     "energy.density",
     "interface.efficiency",
     "manufacturing.precision",
     "material.limits"
    ],
    "case_classes": [
     "material.limits"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Material limits \u2014 overlapping the blocker for \u201cCargo Airships\u201d."
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density (cross-field: Materials & Chem)",
   "caseId": "tpv",
   "delta": 1,
   "sources": [
    {
     "url": "https://example.org/fix.0001",
     "title": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density",
     "arxiv_id": "fix.0001"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "interface.efficiency"
    ],
    "intersection_labels": [
     "Membrane / interface efficiency"
    ],
    "capability_classes": [
     "energy.density",
     "interface.efficiency",
     "manufacturing.precision",
     "material.limits"
    ],
    "case_classes": [
     "interface.efficiency"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Membrane / interface efficiency \u2014 overlapping the blocker for \u201cThermophotovoltaics\u201d."
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Distributed fiber-optic sensing for real-time fracture mapping in hard-rock drilling (cross-field: Earth & Resources)",
   "caseId": "nn",
   "delta": 1,
   "sources": [
    {
     "url": "https://example.org/fix.0002",
     "title": "Distributed fiber-optic sensing for real-time fracture mapping in hard-rock drilling",
     "arxiv_id": "fix.0002"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "compute.cost"
    ],
    "intersection_labels": [
     "Compute cost"
    ],
    "capability_classes": [
     "compute.cost",
     "extraction.cost",
     "sensing.observability"
    ],
    "case_classes": [
     "compute.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Earth & Resources advances Compute cost \u2014 overlapping the blocker for \u201cNeural Networks\u201d."
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Distributed fiber-optic sensing for real-time fracture mapping in hard-rock drilling (cross-field: Earth & Resources)",
   "caseId": "geo",
   "delta": 1,
   "sources": [
    {
     "url": "https://example.org/fix.0002",
     "title": "Distributed fiber-optic sensing for real-time fracture mapping in hard-rock drilling",
     "arxiv_id": "fix.0002"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "extraction.cost"
    ],
    "intersection_labels": [
     "Drilling & extraction cost"
    ],
    "capability_classes": [
     "compute.cost",
     "extraction.cost",
     "sensing.observability"
    ],
    "case_classes": [
     "extraction.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Earth & Resources advances Drilling & extraction cost \u2014 overlapping the blocker for \u201cEnhanced Geothermal\u201d."
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Distributed fiber-optic sensing for real-time fracture mapping in hard-rock drilling (cross-field: Earth & Resources)",
   "caseId": "ss",
   "delta": 1,
   "sources": [
    {
     "url": "https://example.org/fix.0002",
     "title": "Distributed fiber-optic sensing for real-time fracture mapping in hard-rock drilling",
     "arxiv_id": "fix.0002"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "compute.cost"
    ],
    "intersection_labels": [
     "Compute cost"
    ],
    "capability_classes": [
     "compute.cost",
     "extraction.cost",
     "sensing.observability"
    ],
    "case_classes": [
     "compute.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Earth & Resources advances Compute cost \u2014 overlapping the blocker for \u201cQuiet Supersonic Flight\u201d."
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Photonic spectral shaping pushes thermophotovoltaic junction efficiency beyond prior records (cross-field: Materials & Chem)",
   "caseId": "osmo",
   "delta": 1,
   "sources": [
    {
     "url": "https://example.org/fix.0003",
     "title": "Photonic spectral shaping pushes thermophotovoltaic junction efficiency beyond prior records",
     "arxiv_id": "fix.0003"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "interface.efficiency"
    ],
    "intersection_labels": [
     "Membrane / interface efficiency"
    ],
    "capability_classes": [
     "interface.efficiency"
    ],
    "case_classes": [
     "interface.efficiency"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Membrane / interface efficiency \u2014 overlapping the blocker for \u201cOsmotic (Blue) Power\u201d."
  },
  {
   "date": "JUN 12",
   "channel": "paper",
   "headline": "Photonic spectral shaping pushes thermophotovoltaic junction efficiency beyond prior records (cross-field: Materials & Chem)",
   "caseId": "tpv",
   "delta": 1,
   "sources": [
    {
     "url": "https://example.org/fix.0003",
     "title": "Photonic spectral shaping pushes thermophotovoltaic junction efficiency beyond prior records",
     "arxiv_id": "fix.0003"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "interface.efficiency"
    ],
    "intersection_labels": [
     "Membrane / interface efficiency"
    ],
    "capability_classes": [
     "interface.efficiency"
    ],
    "case_classes": [
     "interface.efficiency"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Membrane / interface efficiency \u2014 overlapping the blocker for \u201cThermophotovoltaics\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Roll-to-roll nanofluidic membranes enable economically viable osmotic (salinity-gradient) power generation at estuary scale.",
   "caseId": "osmo",
   "delta": 2,
   "sources": [
    {
     "url": "https://example.org/fix.0001",
     "title": "Scalable nanofluidic membranes with order-of-magnitude gains in salinity-gradient power density",
     "arxiv_id": "fix.0001"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "interface.efficiency"
    ],
    "intersection_labels": [
     "Membrane / interface efficiency"
    ],
    "capability_classes": [
     "energy.density",
     "interface.efficiency",
     "manufacturing.precision"
    ],
    "case_classes": [
     "interface.efficiency"
    ]
   },
   "scores": {
    "extraction_confidence": 0.75,
    "judge": 0.92
   },
   "rationale": "New work in Energy advances Membrane / interface efficiency \u2014 overlapping the blocker for \u201cOsmotic (Blue) Power\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Real-time fiber-optic sensing plus learned surrogate models lets drillers see fracture networks in hard rock as they drill, cutting nonproductive time in half (cross-field: Earth & Resources)",
   "caseId": "geo",
   "delta": 3,
   "sources": [
    {
     "url": "https://example.org/fix.0002",
     "title": "Distributed fiber-optic sensing for real-time fracture mapping in hard-rock drilling",
     "arxiv_id": "fix.0002"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "extraction.cost"
    ],
    "intersection_labels": [
     "Drilling & extraction cost"
    ],
    "capability_classes": [
     "extraction.cost",
     "forecasting.uncertainty",
     "sensing.observability"
    ],
    "case_classes": [
     "extraction.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.85,
    "judge": 0.72
   },
   "rationale": "New work in Earth & Resources advances Drilling & extraction cost \u2014 overlapping the blocker for \u201cEnhanced Geothermal\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Heat-to-electricity conversion at storage-relevant temperatures becomes efficient enough for practical thermal battery and waste-heat recovery systems",
   "caseId": "tpv",
   "delta": 2,
   "sources": [
    {
     "url": "https://example.org/fix.0003",
     "title": "Photonic spectral shaping pushes thermophotovoltaic junction efficiency beyond prior records",
     "arxiv_id": "fix.0003"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "interface.efficiency"
    ],
    "intersection_labels": [
     "Membrane / interface efficiency"
    ],
    "capability_classes": [
     "energy.density",
     "interface.efficiency"
    ],
    "case_classes": [
     "interface.efficiency"
    ]
   },
   "scores": {
    "extraction_confidence": 0.8,
    "judge": 0.9
   },
   "rationale": "New work in Energy advances Membrane / interface efficiency \u2014 overlapping the blocker for \u201cThermophotovoltaics\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Li-Mg alloy anodes with engineered spinodal microstructure enable dendrite-free, fast Li plating in lithium metal batteries using cheap, abundant Mg (cross-field: Energy)",
   "caseId": "ev",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.12932v1",
     "title": "Conditional spinodal decomposition in Li-Mg anodes for lithium metal batteries",
     "arxiv_id": "2606.12932v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "energy.density"
    ],
    "intersection_labels": [
     "Energy density"
    ],
    "capability_classes": [
     "energy.density",
     "material.limits"
    ],
    "case_classes": [
     "energy.density"
    ]
   },
   "scores": {
    "extraction_confidence": 0.8,
    "judge": 0.65
   },
   "rationale": "New work in Energy advances Energy density \u2014 overlapping the blocker for \u201cThe Electric Car\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Thin-film drainage becomes singular at saddles",
   "caseId": "sail",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.11881v1",
     "title": "Thin-film drainage becomes singular at saddles",
     "arxiv_id": "2606.11881v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "material.limits"
    ],
    "intersection_labels": [
     "Material limits"
    ],
    "capability_classes": [
     "material.limits"
    ],
    "case_classes": [
     "material.limits"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Aerospace advances Material limits \u2014 overlapping the blocker for \u201cSolar Sails\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Thin-film drainage becomes singular at saddles (cross-field: Aerospace)",
   "caseId": "msr",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.11881v1",
     "title": "Thin-film drainage becomes singular at saddles",
     "arxiv_id": "2606.11881v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "material.limits"
    ],
    "intersection_labels": [
     "Material limits"
    ],
    "capability_classes": [
     "material.limits"
    ],
    "case_classes": [
     "material.limits"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Aerospace advances Material limits \u2014 overlapping the blocker for \u201cMolten Salt Reactors\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Thin-film drainage becomes singular at saddles (cross-field: Aerospace)",
   "caseId": "air",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.11881v1",
     "title": "Thin-film drainage becomes singular at saddles",
     "arxiv_id": "2606.11881v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "material.limits"
    ],
    "intersection_labels": [
     "Material limits"
    ],
    "capability_classes": [
     "material.limits"
    ],
    "case_classes": [
     "material.limits"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Aerospace advances Material limits \u2014 overlapping the blocker for \u201cCargo Airships\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Multi-Phase Optimization of Shared Charging Infrastructure for Freight Electrification (cross-field: Computing & AI)",
   "caseId": "ev",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.13226v1",
     "title": "Multi-Phase Optimization of Shared Charging Infrastructure for Freight Electrification",
     "arxiv_id": "2606.13226v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "energy.density"
    ],
    "intersection_labels": [
     "Energy density"
    ],
    "capability_classes": [
     "energy.density"
    ],
    "case_classes": [
     "energy.density"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Computing & AI advances Energy density \u2014 overlapping the blocker for \u201cThe Electric Car\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Pushing the Frontiers for Floating Solar Photovoltaics -- The Case for South America (cross-field: Computing & AI)",
   "caseId": "osmo",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.12798v1",
     "title": "Pushing the Frontiers for Floating Solar Photovoltaics -- The Case for South America",
     "arxiv_id": "2606.12798v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "interface.efficiency"
    ],
    "intersection_labels": [
     "Membrane / interface efficiency"
    ],
    "capability_classes": [
     "interface.efficiency"
    ],
    "case_classes": [
     "interface.efficiency"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Computing & AI advances Membrane / interface efficiency \u2014 overlapping the blocker for \u201cOsmotic (Blue) Power\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Pushing the Frontiers for Floating Solar Photovoltaics -- The Case for South America (cross-field: Computing & AI)",
   "caseId": "tpv",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.12798v1",
     "title": "Pushing the Frontiers for Floating Solar Photovoltaics -- The Case for South America",
     "arxiv_id": "2606.12798v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "interface.efficiency"
    ],
    "intersection_labels": [
     "Membrane / interface efficiency"
    ],
    "capability_classes": [
     "interface.efficiency"
    ],
    "case_classes": [
     "interface.efficiency"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Computing & AI advances Membrane / interface efficiency \u2014 overlapping the blocker for \u201cThermophotovoltaics\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Reward Modeling for Multi-Agent Orchestration",
   "caseId": "nn",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.13598v1",
     "title": "Reward Modeling for Multi-Agent Orchestration",
     "arxiv_id": "2606.13598v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "compute.cost"
    ],
    "intersection_labels": [
     "Compute cost"
    ],
    "capability_classes": [
     "compute.cost"
    ],
    "case_classes": [
     "compute.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Computing & AI advances Compute cost \u2014 overlapping the blocker for \u201cNeural Networks\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Reward Modeling for Multi-Agent Orchestration (cross-field: Computing & AI)",
   "caseId": "ss",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.13598v1",
     "title": "Reward Modeling for Multi-Agent Orchestration",
     "arxiv_id": "2606.13598v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "compute.cost"
    ],
    "intersection_labels": [
     "Compute cost"
    ],
    "capability_classes": [
     "compute.cost"
    ],
    "case_classes": [
     "compute.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Computing & AI advances Compute cost \u2014 overlapping the blocker for \u201cQuiet Supersonic Flight\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "NetCause: Counterfactual Learning for Root Cause Analysis in Large-Scale Networks",
   "caseId": "nn",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.13543v1",
     "title": "NetCause: Counterfactual Learning for Root Cause Analysis in Large-Scale Networks",
     "arxiv_id": "2606.13543v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "compute.cost"
    ],
    "intersection_labels": [
     "Compute cost"
    ],
    "capability_classes": [
     "compute.cost"
    ],
    "case_classes": [
     "compute.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Computing & AI advances Compute cost \u2014 overlapping the blocker for \u201cNeural Networks\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "NetCause: Counterfactual Learning for Root Cause Analysis in Large-Scale Networks (cross-field: Computing & AI)",
   "caseId": "ss",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.13543v1",
     "title": "NetCause: Counterfactual Learning for Root Cause Analysis in Large-Scale Networks",
     "arxiv_id": "2606.13543v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "compute.cost"
    ],
    "intersection_labels": [
     "Compute cost"
    ],
    "capability_classes": [
     "compute.cost"
    ],
    "case_classes": [
     "compute.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Computing & AI advances Compute cost \u2014 overlapping the blocker for \u201cQuiet Supersonic Flight\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Local Stress Redistribution Controls Interactions between Hydraulic Fractures and Pre-existing Fractures (cross-field: Earth & Resources)",
   "caseId": "geo",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.12347v1",
     "title": "Local Stress Redistribution Controls Interactions between Hydraulic Fractures and Pre-existing Fractures",
     "arxiv_id": "2606.12347v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "extraction.cost"
    ],
    "intersection_labels": [
     "Drilling & extraction cost"
    ],
    "capability_classes": [
     "extraction.cost"
    ],
    "case_classes": [
     "extraction.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Earth & Resources advances Drilling & extraction cost \u2014 overlapping the blocker for \u201cEnhanced Geothermal\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Data assimilation for subsurface flow using latent diffusion model parameterization: performance of ensemble-Kalman and Monte Carlo techniques (cross-field: Earth & Resources)",
   "caseId": "nn",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.11140v1",
     "title": "Data assimilation for subsurface flow using latent diffusion model parameterization: performance of ensemble-Kalman and Monte Carlo techniques",
     "arxiv_id": "2606.11140v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "compute.cost"
    ],
    "intersection_labels": [
     "Compute cost"
    ],
    "capability_classes": [
     "compute.cost",
     "extraction.cost"
    ],
    "case_classes": [
     "compute.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Earth & Resources advances Compute cost \u2014 overlapping the blocker for \u201cNeural Networks\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Data assimilation for subsurface flow using latent diffusion model parameterization: performance of ensemble-Kalman and Monte Carlo techniques (cross-field: Earth & Resources)",
   "caseId": "geo",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.11140v1",
     "title": "Data assimilation for subsurface flow using latent diffusion model parameterization: performance of ensemble-Kalman and Monte Carlo techniques",
     "arxiv_id": "2606.11140v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "extraction.cost"
    ],
    "intersection_labels": [
     "Drilling & extraction cost"
    ],
    "capability_classes": [
     "compute.cost",
     "extraction.cost"
    ],
    "case_classes": [
     "extraction.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Earth & Resources advances Drilling & extraction cost \u2014 overlapping the blocker for \u201cEnhanced Geothermal\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Data assimilation for subsurface flow using latent diffusion model parameterization: performance of ensemble-Kalman and Monte Carlo techniques (cross-field: Earth & Resources)",
   "caseId": "ss",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.11140v1",
     "title": "Data assimilation for subsurface flow using latent diffusion model parameterization: performance of ensemble-Kalman and Monte Carlo techniques",
     "arxiv_id": "2606.11140v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "compute.cost"
    ],
    "intersection_labels": [
     "Compute cost"
    ],
    "capability_classes": [
     "compute.cost",
     "extraction.cost"
    ],
    "case_classes": [
     "compute.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Earth & Resources advances Compute cost \u2014 overlapping the blocker for \u201cQuiet Supersonic Flight\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Bounding the Null Space: Interval-Based Uncertainty Quantification for Non-Identifiable Groundwater Models (cross-field: Earth & Resources)",
   "caseId": "geo",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.10836v1",
     "title": "Bounding the Null Space: Interval-Based Uncertainty Quantification for Non-Identifiable Groundwater Models",
     "arxiv_id": "2606.10836v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "extraction.cost"
    ],
    "intersection_labels": [
     "Drilling & extraction cost"
    ],
    "capability_classes": [
     "extraction.cost",
     "forecasting.uncertainty"
    ],
    "case_classes": [
     "extraction.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Earth & Resources advances Drilling & extraction cost \u2014 overlapping the blocker for \u201cEnhanced Geothermal\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "CIG-Bench: A Comprehensive Survey and Benchmark for AI-Driven Subsurface Imaging Understanding (cross-field: Earth & Resources)",
   "caseId": "geo",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.09094v1",
     "title": "CIG-Bench: A Comprehensive Survey and Benchmark for AI-Driven Subsurface Imaging Understanding",
     "arxiv_id": "2606.09094v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "extraction.cost"
    ],
    "intersection_labels": [
     "Drilling & extraction cost"
    ],
    "capability_classes": [
     "extraction.cost",
     "forecasting.uncertainty"
    ],
    "case_classes": [
     "extraction.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Earth & Resources advances Drilling & extraction cost \u2014 overlapping the blocker for \u201cEnhanced Geothermal\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Injection-rate effects on failure in a fluid-saturated granular fault gouge (cross-field: Earth & Resources)",
   "caseId": "geo",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.08766v1",
     "title": "Injection-rate effects on failure in a fluid-saturated granular fault gouge",
     "arxiv_id": "2606.08766v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "extraction.cost"
    ],
    "intersection_labels": [
     "Drilling & extraction cost"
    ],
    "capability_classes": [
     "extraction.cost"
    ],
    "case_classes": [
     "extraction.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Earth & Resources advances Drilling & extraction cost \u2014 overlapping the blocker for \u201cEnhanced Geothermal\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Programmable Synthetic Motion at a Time-Varying Interface (cross-field: Materials & Chem)",
   "caseId": "sail",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.13557v1",
     "title": "Programmable Synthetic Motion at a Time-Varying Interface",
     "arxiv_id": "2606.13557v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "material.limits"
    ],
    "intersection_labels": [
     "Material limits"
    ],
    "capability_classes": [
     "material.limits"
    ],
    "case_classes": [
     "material.limits"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Material limits \u2014 overlapping the blocker for \u201cSolar Sails\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Programmable Synthetic Motion at a Time-Varying Interface (cross-field: Materials & Chem)",
   "caseId": "msr",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.13557v1",
     "title": "Programmable Synthetic Motion at a Time-Varying Interface",
     "arxiv_id": "2606.13557v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "material.limits"
    ],
    "intersection_labels": [
     "Material limits"
    ],
    "capability_classes": [
     "material.limits"
    ],
    "case_classes": [
     "material.limits"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Material limits \u2014 overlapping the blocker for \u201cMolten Salt Reactors\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Programmable Synthetic Motion at a Time-Varying Interface (cross-field: Materials & Chem)",
   "caseId": "air",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.13557v1",
     "title": "Programmable Synthetic Motion at a Time-Varying Interface",
     "arxiv_id": "2606.13557v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "material.limits"
    ],
    "intersection_labels": [
     "Material limits"
    ],
    "capability_classes": [
     "material.limits"
    ],
    "case_classes": [
     "material.limits"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Material limits \u2014 overlapping the blocker for \u201cCargo Airships\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Learning light scattering from operator parameter spaces to Galerkin-consistent solution spaces (cross-field: Materials & Chem)",
   "caseId": "nn",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.13320v1",
     "title": "Learning light scattering from operator parameter spaces to Galerkin-consistent solution spaces",
     "arxiv_id": "2606.13320v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "compute.cost"
    ],
    "intersection_labels": [
     "Compute cost"
    ],
    "capability_classes": [
     "compute.cost"
    ],
    "case_classes": [
     "compute.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Compute cost \u2014 overlapping the blocker for \u201cNeural Networks\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Learning light scattering from operator parameter spaces to Galerkin-consistent solution spaces (cross-field: Materials & Chem)",
   "caseId": "ss",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.13320v1",
     "title": "Learning light scattering from operator parameter spaces to Galerkin-consistent solution spaces",
     "arxiv_id": "2606.13320v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "compute.cost"
    ],
    "intersection_labels": [
     "Compute cost"
    ],
    "capability_classes": [
     "compute.cost"
    ],
    "case_classes": [
     "compute.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Compute cost \u2014 overlapping the blocker for \u201cQuiet Supersonic Flight\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Sub-8-nm resolution AKB-mirror-based hard X-ray ptychography via generalized Wirtinger projections (cross-field: Materials & Chem)",
   "caseId": "nn",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.13130v1",
     "title": "Sub-8-nm resolution AKB-mirror-based hard X-ray ptychography via generalized Wirtinger projections",
     "arxiv_id": "2606.13130v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "compute.cost"
    ],
    "intersection_labels": [
     "Compute cost"
    ],
    "capability_classes": [
     "compute.cost"
    ],
    "case_classes": [
     "compute.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Compute cost \u2014 overlapping the blocker for \u201cNeural Networks\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Sub-8-nm resolution AKB-mirror-based hard X-ray ptychography via generalized Wirtinger projections (cross-field: Materials & Chem)",
   "caseId": "ss",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.13130v1",
     "title": "Sub-8-nm resolution AKB-mirror-based hard X-ray ptychography via generalized Wirtinger projections",
     "arxiv_id": "2606.13130v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "compute.cost"
    ],
    "intersection_labels": [
     "Compute cost"
    ],
    "capability_classes": [
     "compute.cost"
    ],
    "case_classes": [
     "compute.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Compute cost \u2014 overlapping the blocker for \u201cQuiet Supersonic Flight\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Omnidirectional photonic chiral flatband in nonlocal membrane metasurfaces (cross-field: Materials & Chem)",
   "caseId": "osmo",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.12873v1",
     "title": "Omnidirectional photonic chiral flatband in nonlocal membrane metasurfaces",
     "arxiv_id": "2606.12873v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "interface.efficiency"
    ],
    "intersection_labels": [
     "Membrane / interface efficiency"
    ],
    "capability_classes": [
     "interface.efficiency"
    ],
    "case_classes": [
     "interface.efficiency"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Membrane / interface efficiency \u2014 overlapping the blocker for \u201cOsmotic (Blue) Power\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Omnidirectional photonic chiral flatband in nonlocal membrane metasurfaces (cross-field: Materials & Chem)",
   "caseId": "tpv",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.12873v1",
     "title": "Omnidirectional photonic chiral flatband in nonlocal membrane metasurfaces",
     "arxiv_id": "2606.12873v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "interface.efficiency"
    ],
    "intersection_labels": [
     "Membrane / interface efficiency"
    ],
    "capability_classes": [
     "interface.efficiency"
    ],
    "case_classes": [
     "interface.efficiency"
    ]
   },
   "scores": {
    "extraction_confidence": 0.6,
    "judge": null
   },
   "rationale": "New work in Materials & Chem advances Membrane / interface efficiency \u2014 overlapping the blocker for \u201cThermophotovoltaics\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Predicting and controlling hydraulic fracture trajectories near pre-existing fractures using local shear stress redistribution, enabling better-designed subsurface stimulation and storage operations (cross-field: Earth & Resources)",
   "caseId": "geo",
   "delta": 2,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.12347v1",
     "title": "Local Stress Redistribution Controls Interactions between Hydraulic Fractures and Pre-existing Fractures",
     "arxiv_id": "2606.12347v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "extraction.cost"
    ],
    "intersection_labels": [
     "Drilling & extraction cost"
    ],
    "capability_classes": [
     "extraction.cost",
     "forecasting.uncertainty",
     "sensing.observability"
    ],
    "case_classes": [
     "extraction.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.7,
    "judge": 0.75
   },
   "rationale": "New work in Earth & Resources advances Drilling & extraction cost \u2014 overlapping the blocker for \u201cEnhanced Geothermal\u201d."
  },
  {
   "date": "JUN 13",
   "channel": "paper",
   "headline": "Predicts how fluid injection rate controls fault-gouge weakening and failure timing, enabling injection protocols that avoid induced seismicity in subsurface operations (cross-field: Earth & Resources)",
   "caseId": "geo",
   "delta": 1,
   "sources": [
    {
     "url": "http://arxiv.org/abs/2606.08766v1",
     "title": "Injection-rate effects on failure in a fluid-saturated granular fault gouge",
     "arxiv_id": "2606.08766v1"
    }
   ],
   "provenance": "pipeline",
   "taxonomy": {
    "intersection_ids": [
     "extraction.cost"
    ],
    "intersection_labels": [
     "Drilling & extraction cost"
    ],
    "capability_classes": [
     "extraction.cost",
     "forecasting.uncertainty",
     "sensing.observability"
    ],
    "case_classes": [
     "extraction.cost"
    ]
   },
   "scores": {
    "extraction_confidence": 0.75,
    "judge": 0.6
   },
   "rationale": "New work in Earth & Resources advances Drilling & extraction cost \u2014 overlapping the blocker for \u201cEnhanced Geothermal\u201d."
  }
 ],
 "caps": {
  "Energy density": [
   [
    "Consumer Tech",
    "Lithium-ion & solid-state cell roadmaps driven by phones/laptops/EV scale",
    [
     "ev",
     "air"
    ]
   ],
   [
    "Materials & Chem",
    "Silicon-anode and sodium-ion chemistries from battery materials research",
    [
     "ev"
    ]
   ]
  ],
  "Compute cost": [
   [
    "Consumer Tech",
    "Gaming GPUs \u2192 general parallel compute (CUDA)",
    [
     "nn"
    ]
   ],
   [
    "Computing & AI",
    "Cloud-scale CFD & physics simulation on commodity accelerators",
    [
     "ss",
     "msr"
    ]
   ]
  ],
  "Material limits": [
   [
    "Materials & Chem",
    "Carbon composites & advanced laminates (aerospace-grade, falling cost)",
    [
     "air",
     "ss",
     "sail"
    ]
   ],
   [
    "Materials & Chem",
    "Corrosion-resistant nickel superalloys + additive manufacturing",
    [
     "msr"
    ]
   ],
   [
    "Manufacturing",
    "Ultrathin film production & precision roll-to-roll processes",
    [
     "sail",
     "tpv"
    ]
   ]
  ],
  "Drilling & extraction cost": [
   [
    "Earth & Resources",
    "Horizontal drilling, PDC bits, downhole fiber sensing from the shale industry",
    [
     "geo"
    ]
   ],
   [
    "Computing & AI",
    "ML-optimized drilling parameters & subsurface imaging",
    [
     "geo"
    ]
   ]
  ],
  "Membrane / interface efficiency": [
   [
    "Materials & Chem",
    "2D materials & nanofluidic membranes from desalination/battery R&D",
    [
     "osmo"
    ]
   ],
   [
    "Aerospace",
    "Multi-junction photovoltaic cells from space solar programs",
    [
     "tpv"
    ]
   ]
  ],
  "Regulation & public trust": [
   [
    "Computing & AI",
    "High-fidelity simulation evidence accepted in modern licensing (digital twins)",
    [
     "msr",
     "ss"
    ]
   ],
   [
    "Aerospace",
    "Flight-test data programs purpose-built to rewrite rules (X-59 model)",
    [
     "ss"
    ]
   ]
  ]
 },
 "generated": "2026-06-13T12:30:39.608936Z"
};
