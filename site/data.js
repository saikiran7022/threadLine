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
  },
  {
   "id": "zwentendorf",
   "title": "Zwentendorf Nuclear Power Plant",
   "era": "1972\u20131978",
   "status": "stalled",
   "score": 32,
   "from": "Energy",
   "unlocks": [
    "Energy"
   ],
   "blurb": "Finished 692 MW boiling-water reactor never switched on after a 1978 referendum banned nuclear power in Austria.",
   "then": "Built 1972\u20131978 by a joint venture of Austrian utilities as a 692 MWe boiling-water reactor, the first of three planned commercial nuclear plants. Construction was completed at a cost of roughly 5.2 billion Austrian schillings.",
   "blocker": "A November 1978 referendum rejected startup by a narrow 50.47% margin, and Austria then passed a law banning construction and operation of fission reactors for electricity. The plant was never fueled and now sits as a non-operational shell used for training and events.",
   "blockerType": "Regulation & public trust",
   "unlock": "",
   "now": "",
   "impact": [
    [
     "692 MW",
     "Generating capacity that was completed but never connected to the grid"
    ],
    [
     "50.47%",
     "Referendum margin that permanently shelved the plant"
    ],
    [
     "1978",
     "Year Austria legally banned nuclear electricity generation"
    ]
   ],
   "diff": [
    [
     "Reactor status",
     "Fully built, unfueled",
     "Used as training centre / film site"
    ],
    [
     "Public acceptance",
     "Rejected by narrow referendum vote",
     "\u2014"
    ],
    [
     "Site use",
     "Intended grid power plant",
     "Security training + 190 kW PV research centre"
    ]
   ],
   "source_url": "https://en.wikipedia.org/wiki/Zwentendorf_Nuclear_Power_Plant"
  },
  {
   "id": "ifr",
   "title": "Integral Fast Reactor (IFR)",
   "era": "Argonne \u00b7 1984\u20131994",
   "status": "stalled",
   "score": 48,
   "from": "Energy",
   "unlocks": [
    "Energy",
    "Materials & Chem"
   ],
   "blurb": "A passively-safe metal-fueled fast reactor that recycled its own waste \u2014 killed by proliferation politics in 1994, days before its safety case could be proven.",
   "then": "Argonne's IFR was a sodium-cooled fast reactor with integral on-site pyroprocessing that recycled actinides instead of burying them. It was a working, technically successful program at Argonne-West.",
   "blocker": "Congress cancelled it in 1994 over proliferation politics tied to the plutonium fuel cycle \u2014 despite the design never separating weapons-usable plutonium \u2014 and before the passive-safety loss-of-flow-without-scram demonstrations could be publicly validated. There was no licensing pathway for a non-light-water reactor.",
   "blockerType": "Regulation & public trust",
   "unlock": "The NRC's new [Part 53 risk-informed, technology-inclusive licensing framework](https://www.nrc.gov/reactors/new-reactors/advanced/modernizing/rulemaking/part-53) (effective April 2026) is the first genuinely non-light-water licensing pathway since 1989, letting advanced designs prove passive safety via probabilistic risk assessment rather than LWR-prescriptive rules \u2014 exactly the regulatory gap that stranded the IFR.",
   "now": "Could now pursue licensing on the strength of its passive-safety physics, with metal-fuel/pyroprocessing know-how flowing into modern sodium fast reactors (e.g. Natrium).",
   "impact": [
    [
     "1989",
     "last time the US had a new reactor licensing framework before Part 53"
    ],
    [
     "walk-away",
     "passive safety the program never got to demonstrate publicly"
    ],
    [
     "~99%",
     "actinide utilization vs once-through fuel cycle"
    ],
    [
     "PRA-based",
     "risk-informed path replaces LWR-prescriptive rules"
    ]
   ],
   "diff": [
    [
     "licensing path",
     "none for non-LWR designs",
     "Part 53 technology-inclusive framework"
    ],
    [
     "safety case",
     "tests cancelled before validation",
     "PRA + digital-twin evidence accepted"
    ],
    [
     "fuel cycle",
     "politically blocked",
     "advanced-reactor & energy-security tailwind"
    ],
    [
     "waste",
     "once-through burial",
     "actinide recycling revisited"
    ]
   ],
   "source_url": "https://www.nrc.gov/reactors/new-reactors/advanced/modernizing/rulemaking/part-53"
  },
  {
   "id": "nerva",
   "title": "NERVA Nuclear Thermal Rocket",
   "era": "1955\u20131973",
   "status": "stalled",
   "score": 46,
   "from": "Aerospace",
   "unlocks": [
    "Aerospace",
    "Energy"
   ],
   "blurb": "A nuclear rocket with double the efficiency of chemical engines, ground-tested to spec, then cancelled \u2014 not for failing, but for lacking a launch-safety pathway.",
   "then": "NERVA demonstrated ~850 s specific impulse (roughly double the best chemical engines) in ground tests; the final Pewee and XE-Prime engines met or exceeded performance targets. Over 20 reactors were built and tested.",
   "blocker": "Cancelled in 1973 after the Apollo-era Mars consensus evaporated. With no NEPA launch-accident regulatory pathway for flying a reactor through the atmosphere and rising anti-nuclear sentiment, it became politically impossible to flight-qualify.",
   "blockerType": "Regulation & public trust",
   "unlock": "The [DARPA/NASA DRACO program](https://www.nasa.gov/technology/nasa-darpa-partner-with-industry-on-mars-rocket-engine/) (2023+) was explicitly designed as the pathfinder for the interagency launch-safety regulatory basis (under NSPM-20), and switched to low-enriched HALEU fuel with a reactor that only goes critical after orbital insertion \u2014 directly dissolving the proliferation and launch-accident objections that ended NERVA.",
   "now": "Could now ride a re-established launch-safety framework and HALEU fuel toward an in-space nuclear-thermal flight demonstration.",
   "impact": [
    [
     "~2\u00d7",
     "specific impulse vs chemical engines"
    ],
    [
     "HALEU",
     "low-enriched fuel cuts proliferation concern"
    ],
    [
     "post-orbit",
     "reactor activates only after launch \u2014 safer accident case"
    ],
    [
     "NSPM-20",
     "modern space-nuclear launch-safety pathway"
    ]
   ],
   "diff": [
    [
     "fuel",
     "highly-enriched uranium",
     "HALEU (low-enriched)"
    ],
    [
     "launch safety",
     "no NEPA/regulatory pathway",
     "NSPM-20 interagency basis"
    ],
    [
     "engine proof",
     "ground tests only (1960s)",
     "orbital flight demo targeted"
    ],
    [
     "mission pull",
     "Mars consensus collapsed",
     "renewed crewed-Mars + cislunar interest"
    ]
   ],
   "source_url": "https://www.nasa.gov/technology/nasa-darpa-partner-with-industry-on-mars-rocket-engine/"
  },
  {
   "id": "skylon",
   "title": "HOTOL / Skylon Air-Breathing Spaceplane",
   "era": "1982\u20131989",
   "status": "stalled",
   "score": 44,
   "from": "Aerospace",
   "unlocks": [
    "Aerospace",
    "Manufacturing"
   ],
   "blurb": "A single-stage-to-orbit spaceplane that needed a heat exchanger no one could build in 1989 \u2014 until the precooler was finally validated at Mach 5.",
   "then": "HOTOL's air-breathing rocket engine needed a lightweight precooler to chill 1000\u00b0C hypersonic air to cryogenic temperatures in milliseconds before compression. The British government withdrew funding in 1989, citing the precooler as a showstopper.",
   "blocker": "No tube material could simultaneously offer high thermal conductivity, oxidation resistance at 1000\u00b0C, and hydrogen-embrittlement resistance at the sub-100-micron wall thickness required \u2014 and it couldn't be manufactured at scale.",
   "blockerType": "Material limits",
   "unlock": "Reaction Engines' [SABRE precooler was validated at full Mach 5 heat conditions](https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Air-breathing_engine_precooler_achieves_record-breaking_Mach_5_performance) in 2019 \u2014 modern manufacturing produced thousands of thin-walled coolant tubes that quenched >1000\u00b0C airflow in under 1/20th of a second, exactly the regime that was unbuildable in the 1980s. (Reaction Engines folded in 2024, but the manufacturing capability is proven and transferable.)",
   "now": "Could now anchor an air-breathing SSTO or hypersonic propulsion effort on a precooler whose manufacturability is no longer in question.",
   "impact": [
    [
     ">1000\u00b0C",
     "airflow quenched in <1/20 s"
    ],
    [
     "Mach 5",
     "heat conditions validated (up from Mach 3.3 earlier in 2019)"
    ],
    [
     "thin-wall",
     "thousands of sub-mm coolant tubes manufactured"
    ],
    [
     "SSTO",
     "the enabling component is now proven hardware"
    ]
   ],
   "diff": [
    [
     "precooler",
     "unmanufacturable concept",
     "ground-validated at Mach 5"
    ],
    [
     "tube manufacturing",
     "impossible at required wall thickness",
     "produced and tested at scale"
    ],
    [
     "thermal proof",
     "paper studies",
     ">1000\u00b0C quench demonstrated"
    ],
    [
     "program risk",
     "single showstopper",
     "capability proven, awaiting integrator"
    ]
   ],
   "source_url": "https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Air-breathing_engine_precooler_achieves_record-breaking_Mach_5_performance"
  },
  {
   "id": "railgun",
   "title": "U.S. Navy Electromagnetic Railgun",
   "era": "2005\u20132021",
   "status": "stalled",
   "score": 42,
   "from": "Manufacturing",
   "unlocks": [
    "Manufacturing",
    "Materials & Chem"
   ],
   "blurb": "Hypervelocity gun shelved in 2021 over barrel erosion \u2014 then Japan fired one from a ship at sea after 120+ rounds with durable alloy rails.",
   "then": "The U.S. program demonstrated 32 MJ muzzle energy, but each shot ablated millimeters of copper-alloy rail from Joule heating (>100 kA/cm\u00b2), arc gouging, and mechanical wear. The Office of Naval Research deprioritized it in 2021.",
   "blocker": "Barrel life of only tens of shots \u2014 two orders of magnitude below operational viability \u2014 and no rail material or coating could bridge the erosion gap.",
   "blockerType": "Material limits",
   "unlock": "Japan's ATLA/JMSDF program moved from pure copper to [durable metal-alloy rail blends and confirmed no significant barrel damage after 120+ consecutive rounds](https://www.navalnews.com/naval-news/2023/10/japan-performs-first-ever-railgun-test-from-ship-at-sea/), then proved it in the world-first at-sea firing (2023) \u2014 an order-of-magnitude leap on the exact erosion blocker that stalled the U.S. effort.",
   "now": "Could now revisit shipboard hypervelocity fires with rail-life data that finally approaches operational thresholds.",
   "impact": [
    [
     ">120",
     "rounds with no significant rail damage (Japan)"
    ],
    [
     "Mach 6.5",
     "~2230 m/s muzzle velocity (40 mm, 320 g)"
    ],
    [
     "5 \u2192 20 MJ",
     "current vs target muzzle energy"
    ],
    [
     "at-sea",
     "world-first shipboard firing (2023)"
    ]
   ],
   "diff": [
    [
     "rail material",
     "pure copper, erodes in tens of shots",
     "durable alloy blends, 120+ rounds"
    ],
    [
     "barrel life",
     "2 orders below viable",
     "approaching operational thresholds"
    ],
    [
     "platform proof",
     "land test stands",
     "fired from a ship at sea"
    ],
    [
     "program status",
     "US deprioritized 2021",
     "active development abroad"
    ]
   ],
   "source_url": "https://www.navalnews.com/naval-news/2023/10/japan-performs-first-ever-railgun-test-from-ship-at-sea/"
  },
  {
   "id": "sparc",
   "title": "Compact High-Field Fusion (Alcator C-Mod follow-on)",
   "era": "MIT \u00b7 1993\u20132016",
   "status": "stalled",
   "score": 58,
   "from": "Energy",
   "unlocks": [
    "Energy",
    "Computing & AI"
   ],
   "blurb": "A record-setting compact tokamak whose burning-plasma successor was blocked by simulations that took months per discharge \u2014 now collapsed by ML surrogates.",
   "then": "Alcator C-Mod (1993\u20132016) set world records for magnetic field and plasma pressure in a compact tokamak, but extrapolating its high-field regime to a burning-plasma reactor required full-turbulence gyrokinetic simulation of the pedestal/edge.",
   "blocker": "Predictive edge-turbulence simulation ran for months per discharge condition on leading supercomputers, making iterative reactor design optimization infeasible.",
   "blockerType": "Compute cost",
   "unlock": "Surrogate-model-accelerated gyrokinetics ([PORTALS/CGYRO converged a 3-channel SPARC profile in only ~72 nonlinear runs](https://iopscience.iop.org/article/10.1088/1741-4326/ac64b2), 2022) and neural-network turbulence surrogates ~8 orders of magnitude faster than direct simulation turn an intractable optimization into routine high-fidelity prediction \u2014 applied to C-Mod's own successor, SPARC.",
   "now": "Could now design and optimize a compact burning-plasma reactor predictively, pairing high-field HTS magnets with AI-accelerated turbulence modeling.",
   "impact": [
    [
     "72",
     "nonlinear CGYRO runs for a converged SPARC profile"
    ],
    [
     "~10^8\u00d7",
     "speedup from NN turbulence surrogates"
    ],
    [
     "months \u2192 hours",
     "predictive design loop now feasible"
    ],
    [
     "compact",
     "high-field path to a smaller, cheaper reactor"
    ]
   ],
   "diff": [
    [
     "turbulence sim",
     "months per discharge",
     "surrogate-accelerated, routine"
    ],
    [
     "design loop",
     "single-point, not iterable",
     "iterative optimization feasible"
    ],
    [
     "compute",
     "supercomputer-bound",
     "GPU + ML inference"
    ],
    [
     "reactor concept",
     "shelved follow-on",
     "SPARC under construction"
    ]
   ],
   "source_url": "https://iopscience.iop.org/article/10.1088/1741-4326/ac64b2"
  },
  {
   "id": "wave",
   "title": "Wave Energy (Pelamis-class converters)",
   "era": "1998\u20132014",
   "status": "stalled",
   "score": 46,
   "from": "Energy",
   "unlocks": [
    "Energy"
   ],
   "blurb": "Ocean wave power that kept breaking in storms \u2014 until a passive 'survival mode' let a device shrug off 18.5 m waves.",
   "then": "The Pelamis articulated-cylinder converter used hydraulic rams to turn wave-induced bending into power. Pelamis Wave Power entered administration in 2014.",
   "blocker": "The power-take-off had to be tuned for the average sea state yet survive the 100-year storm; storm loads ruptured seals and contaminated fluid, giving a mean-time-between-failures of weeks, not the years offshore economics require.",
   "blockerType": "Membrane / interface efficiency",
   "unlock": "CorPower Ocean's C4 introduced a passive frequency-detuning 'survival mode' (the machine's natural state) so the device becomes transparent to storm waves \u2014 [it survived 18.5 m waves with machinery motion under 0.2 m](https://corpowerocean.com/corpower-c4-set-a-new-storm-survivability-record/) and re-exported grid power after each storm, resolving the average-vs-extreme load conflict that killed Pelamis.",
   "now": "Could now amortize offshore capital over years, with a direct-drive PTO that self-protects in extreme seas and a digital twin matching ocean data to 96\u201399%.",
   "impact": [
    [
     "18.5 m",
     "wave height survived in detuned mode"
    ],
    [
     "<0.2 m",
     "machinery motion during survival mode"
    ],
    [
     "96\u201399%",
     "digital-twin goodness-of-fit to ocean data"
    ],
    [
     "always-on",
     "weather-independent baseload-style renewable"
    ]
   ],
   "diff": [
    [
     "storm strategy",
     "rigid PTO, ruptures under load",
     "passive detuned survival mode"
    ],
    [
     "reliability",
     "MTBF in weeks",
     "rides out 100-year-class storms"
    ],
    [
     "PTO",
     "hydraulic rams",
     "direct-drive + phase control"
    ],
    [
     "validation",
     "limited sea trials",
     "full-scale Atlantic deployment + digital twin"
    ]
   ],
   "source_url": "https://corpowerocean.com/corpower-c4-set-a-new-storm-survivability-record/"
  },
  {
   "id": "ates",
   "title": "Aquifer Thermal Energy Storage (early pilots)",
   "era": "1980\u20132005",
   "status": "stalled",
   "score": 50,
   "from": "Earth & Resources",
   "unlocks": [
    "Energy",
    "Earth & Resources"
   ],
   "blurb": "Seasonal heat banked underground that leaked away invisibly \u2014 because no one could watch the thermal plume between wells.",
   "then": "ATES stores summer heat in aquifers for winter (and vice-versa) by pumping water between well pairs. Early Dutch and Swedish pilots lost up to 40% of stored energy.",
   "blocker": "System efficiency depends on the meter-scale shape and migration of the thermal front, but sparse downhole sensors and low-resolution cross-well tomography couldn't track the 3D plume, so operators couldn't prevent thermal breakthrough.",
   "blockerType": "Sensing & observability",
   "unlock": "Multi-sense [distributed fiber-optic sensing (DTS + active-heating DTS + DAS) now gives continuous, full-depth observability of thermal plumes](https://meetingorganizer.copernicus.org/EGU26/EGU26-20547.html) and feeds digital twins that flag thermal short-circuiting early \u2014 directly dissolving the observability gap (related groundwater pilots log >110,000 readings/day at 0.25 m spacing).",
   "now": "Now scaling fast (>2,500 systems in the Netherlands), with fiber sensing + digital twins making plume control routine.",
   "impact": [
    [
     "~40%",
     "stored energy lost in early blind pilots"
    ],
    [
     "0.25 m",
     "spatial sampling of fiber-optic temperature sensing"
    ],
    [
     ">2,500",
     "ATES systems now operating in the Netherlands"
    ],
    [
     "full-depth",
     "continuous plume observability replaces sparse sensors"
    ]
   ],
   "diff": [
    [
     "subsurface sensing",
     "sparse point sensors",
     "distributed fiber-optic (DTS/AH-DTS/DAS)"
    ],
    [
     "plume tracking",
     "blind, post-hoc",
     "real-time, digital-twin-assisted"
    ],
    [
     "energy loss",
     "up to 40% to breakthrough",
     "early-warning control"
    ],
    [
     "deployment",
     "uneconomic pilots",
     "thousands of operating systems"
    ]
   ],
   "source_url": "https://meetingorganizer.copernicus.org/EGU26/EGU26-20547.html"
  },
  {
   "id": "haps",
   "title": "High-Altitude Platform Stations (HAPS)",
   "era": "1998\u20132015",
   "status": "stalled",
   "score": 50,
   "from": "Aerospace",
   "unlocks": [
    "Aerospace",
    "Consumer Tech"
   ],
   "blurb": "Stratospheric solar 'pseudo-satellites' that couldn't store enough energy for the night \u2014 until EV-grade silicon-anode cells crossed over.",
   "then": "A HAPS at 20 km must stay aloft for months as a telecom/observation relay. Programs from NASA Helios to Google Loon struggled; the solar-battery mass fraction ate over 60% of the vehicle.",
   "blocker": "Surviving the stratospheric night needed batteries above 400 Wh/kg with thousands of cycles at \u221255\u00b0C; lithium-sulfur/lithium-air chemistries had cycle lives in the tens, not thousands, at low temperature.",
   "blockerType": "Energy density",
   "unlock": "Silicon-anode cells from the EV/electric-aviation world hit the mark: [Amprius' 500 Wh/kg (1,300 Wh/L) silicon-anode batteries powered AALTO/Airbus Zephyr to a 67-day continuous stratospheric flight](https://amprius.com/aalto-zephyr-achieves-world-record-67-day-flight-powered-by-amprius-ultra-high-energy-batteries/) in 2025, operating across \u221230 to 55\u00b0C \u2014 a cross-field energy-density leap that directly closes the HAPS mass budget.",
   "now": "Could now sustain multi-month stratospheric missions, with several fixed-wing HAPS (Zephyr, PHASA-35, Sceye) flying on high-density silicon-anode packs.",
   "impact": [
    [
     "500 Wh/kg",
     "third-party-verified silicon-anode cell energy density"
    ],
    [
     "67 days",
     "Zephyr continuous stratospheric flight (2025)"
    ],
    [
     "~70,000 ft",
     "operating altitude sustained day and night"
    ],
    [
     "\u221230 to 55\u00b0C",
     "operating range covering stratospheric night"
    ]
   ],
   "diff": [
    [
     "battery energy density",
     "<300 Wh/kg, poor cold cycling",
     "500 Wh/kg silicon-anode"
    ],
    [
     "endurance",
     "days, fragile mass budget",
     "67-day continuous flight"
    ],
    [
     "mass fraction",
     ">60% solar+battery",
     "headroom for real payload"
    ],
    [
     "status",
     "Loon/Helios shut down",
     "Zephyr/PHASA-35/Sceye flying"
    ]
   ],
   "source_url": "https://amprius.com/aalto-zephyr-achieves-world-record-67-day-flight-powered-by-amprius-ultra-high-energy-batteries/"
  },
  {
   "id": "desertec",
   "title": "DESERTEC (Sahara-to-Europe Solar)",
   "era": "2009\u20132014",
   "status": "stalled",
   "score": 47,
   "from": "Energy",
   "unlocks": [
    "Energy",
    "Transport"
   ],
   "blurb": "A plan to power Europe from Saharan sun, sunk by cross-border transmission politics \u2014 now being re-proven cable by cable.",
   "then": "DESERTEC aimed to supply ~15% of Europe's electricity from concentrating solar in North Africa/MENA. The industrial consortium (Dii GmbH) disbanded in 2014.",
   "blocker": "The cross-Mediterranean HVDC transmission framework proved impossible to negotiate: sovereignty concerns, utilities' reluctance to sign multi-decade PPAs across unstable regulatory regimes, and post-Arab-Spring re-prioritization.",
   "blockerType": "Regulation & public trust",
   "unlock": "The [EU-financed ELMED Italy\u2013Tunisia 600 MW HVDC submarine interconnector](https://www.eib.org/en/press/all/2024-205-team-europe-commits-eur472-million-to-support-the-elmed-electricity-project-and-its-ecosystem) (under construction, operational 2028) proves the exact regulatory + multi-donor financing model DESERTEC lacked \u2014 Team Europe committed \u20ac472M with a \u20ac307.6M CEF grant, creating the first DC link between Europe and North Africa.",
   "now": "Could now scale via a working template for cross-Mediterranean interconnection, reframed around firm financing and (increasingly) green-hydrogen export.",
   "impact": [
    [
     "600 MW",
     "first Europe\u2013North Africa DC interconnector (ELMED)"
    ],
    [
     "\u20ac472M",
     "Team Europe public financing committed"
    ],
    [
     "2028",
     "ELMED targeted operational date"
    ],
    [
     "200 km",
     "subsea HVDC link across the Strait of Sicily"
    ]
   ],
   "diff": [
    [
     "transmission politics",
     "unnegotiable, killed the consortium",
     "EU-backed bilateral framework"
    ],
    [
     "financing",
     "no multi-decade PPAs",
     "multi-donor public finance package"
    ],
    [
     "cross-Med link",
     "none built",
     "first DC interconnector under construction"
    ],
    [
     "export model",
     "electricity-only, fragile",
     "electricity + green-hydrogen reframing"
    ]
   ],
   "source_url": "https://www.eib.org/en/press/all/2024-205-team-europe-commits-eur472-million-to-support-the-elmed-electricity-project-and-its-ecosystem"
  },
  {
   "id": "turbine",
   "title": "Automotive Gas Turbine (Chrysler Turbine Car)",
   "era": "1954\u20131981",
   "status": "stalled",
   "score": 40,
   "from": "Transport",
   "unlocks": [
    "Transport",
    "Manufacturing"
   ],
   "blurb": "A jet-engine car that ran on almost any fuel \u2014 killed by turbine wheels too costly and ceramics that cracked. 3D-printed CMCs change both.",
   "then": "Chrysler built 55 turbine-powered cars and ran a 50-car public user test in 1963\u201366. The program ended in 1981 after the U.S. DOE withdrew funding.",
   "blocker": "Nickel-superalloy turbine wheels for high inlet temperatures cost more than a whole piston engine, and ceramic regenerator disks cracked under thermal-shock transients \u2014 material limits with no affordable path.",
   "blockerType": "Material limits",
   "unlock": "Additively-manufactured polymer-derived ceramic-matrix-composite vanes now [withstand up to 1315\u00b0C with no cooling air and, in AM form, more than doubled cooling effectiveness while outperforming an identical metal vane](https://www.compositesworld.com/news/new-cmc-turbine-vanes-successfully-tested-in-wind-tunnel) \u2014 a manufacturing/materials cross-over that attacks both the cost and the thermal-shock blockers.",
   "now": "Could now power efficient micro-turbine range-extenders / turbogenerators using printable CMC hot-section parts instead of costly superalloys.",
   "impact": [
    [
     "1315\u00b0C",
     "SiC/SiC CMC vane temperature with no coolant"
    ],
    [
     ">2\u00d7",
     "cooling effectiveness of AM ceramic vs baseline"
    ],
    [
     "multi-fuel",
     "turbines burn nearly any fuel"
    ],
    [
     "printable",
     "complex hot-section parts without superalloy cost"
    ]
   ],
   "diff": [
    [
     "turbine hot section",
     "costly nickel superalloy",
     "3D-printed CMC, cheaper + hotter"
    ],
    [
     "regenerator/ceramics",
     "thermal-shock cracking",
     "tough SiC/SiC composites"
    ],
    [
     "manufacturing",
     "bespoke, expensive",
     "additive, complex cooling geometries"
    ],
    [
     "application",
     "full drivetrain (uneconomic)",
     "micro-turbine range-extender niche"
    ]
   ],
   "source_url": "https://www.compositesworld.com/news/new-cmc-turbine-vanes-successfully-tested-in-wind-tunnel"
  },
  {
   "id": "prt",
   "title": "Personal Rapid Transit (PRT)",
   "era": "Morgantown \u00b7 1970s",
   "status": "stalled",
   "score": 52,
   "from": "Transport",
   "unlocks": [
    "Transport",
    "Consumer Tech"
   ],
   "blurb": "On-demand driverless pods promised in the 1970s, stranded by control systems that couldn't safely manage a dense automated network \u2014 now solved by robotaxis.",
   "then": "PRT envisioned small automated vehicles on demand with off-line stations and dynamic routing (Morgantown PRT, Cabintaxi). It never scaled beyond a few captive guideway systems.",
   "blocker": "1970s control and computing couldn't safely coordinate dense networks of automated vehicles with dynamic routing, forcing expensive dedicated guideways instead of flexible on-demand service.",
   "blockerType": "Autonomy & control",
   "unlock": "Modern autonomous-driving stacks (LiDAR + ML perception/planning) now run dense, on-demand driverless fleets on ordinary streets: [Waymo provides ~500,000 paid driverless rides per week across 11 U.S. cities](https://techcrunch.com/2026/03/27/waymo-skyrocketing-ridership-in-one-chart/) \u2014 the exact autonomy-and-control capability PRT lacked, and it makes the costly dedicated guideway optional.",
   "now": "Could now deliver PRT's on-demand pod vision without bespoke guideways, as a robotaxi/autonomous-shuttle network.",
   "impact": [
    [
     "~500k",
     "paid driverless rides per week (Waymo)"
    ],
    [
     "~3,000",
     "robotaxis in commercial service"
    ],
    [
     "11 cities",
     "U.S. metros with driverless service"
    ],
    [
     "no guideway",
     "autonomy replaces dedicated track"
    ]
   ],
   "diff": [
    [
     "vehicle control",
     "1970s fixed-block automation",
     "ML perception + planning"
    ],
    [
     "network density",
     "couldn't coordinate safely",
     "thousands of vehicles, dynamic routing"
    ],
    [
     "infrastructure",
     "expensive dedicated guideway",
     "runs on existing roads"
    ],
    [
     "status",
     "a handful of captive systems",
     "commercial robotaxi scale-up"
    ]
   ],
   "source_url": "https://techcrunch.com/2026/03/27/waymo-skyrocketing-ridership-in-one-chart/"
  },
  {
   "id": "stormfury",
   "title": "Project Stormfury (Hurricane Modification)",
   "era": "1962\u20131983",
   "status": "stalled",
   "score": 44,
   "from": "Earth & Resources",
   "unlocks": [
    "Earth & Resources"
   ],
   "blurb": "An attempt to weaken hurricanes by cloud seeding, abandoned because no one could tell a real effect from natural variability \u2014 a forecasting problem ML now cracks.",
   "then": "Stormfury seeded tropical cyclones (1962\u20131983) hoping to reduce peak winds, with ambiguous results across a handful of storms.",
   "blocker": "Storm evolution was too unpredictable to attribute any change to seeding versus natural variability; without skillful, high-resolution forecasting, the program could neither verify effects nor safely target interventions.",
   "blockerType": "Forecasting & uncertainty",
   "unlock": "ML numerical weather prediction has transformed the forecasting baseline: [GraphCast beats the leading operational physics model on ~90% of 1,380 targets and notably improves tropical-cyclone track prediction](https://arxiv.org/abs/2212.12794), producing a 10-day global forecast in under a minute \u2014 making counterfactual attribution and targeting (the precise gap that ended Stormfury) far more tractable.",
   "now": "Could now revisit intervention science (and, more practically, evacuation/mitigation) on a forecasting foundation that can quantify storm evolution and uncertainty.",
   "impact": [
    [
     "~90%",
     "of 1,380 targets where GraphCast beats HRES"
    ],
    [
     "<60 s",
     "for a 10-day 0.25\u00b0 global forecast"
    ],
    [
     "cyclone tracks",
     "materially improved prediction skill"
    ],
    [
     "attribution",
     "counterfactual modeling now feasible"
    ]
   ],
   "diff": [
    [
     "forecast skill",
     "couldn't predict storm evolution",
     "ML NWP beats operational physics"
    ],
    [
     "attribution",
     "seeding effect indistinguishable",
     "counterfactual analysis feasible"
    ],
    [
     "speed",
     "hours on supercomputers",
     "seconds per global forecast"
    ],
    [
     "use case",
     "intervention only",
     "intervention + evacuation/mitigation"
    ]
   ],
   "source_url": "https://arxiv.org/abs/2212.12794"
  },
  {
   "id": "artphoto",
   "title": "Artificial Photosynthesis / Solar Fuels (JCAP)",
   "era": "2010\u20132020",
   "status": "stalled",
   "score": 50,
   "from": "Materials & Chem",
   "unlocks": [
    "Energy",
    "Materials & Chem"
   ],
   "blurb": "Making fuel directly from sunlight, water and CO2 \u2014 stalled on catalysts that were never efficient and stable enough, until AI began discovering materials by the million.",
   "then": "The Joint Center for Artificial Photosynthesis (JCAP) pursued photoelectrochemical solar-to-fuel devices; the center was defunded around 2020.",
   "blocker": "Solar-to-fuel conversion efficiency and catalyst/interface stability stayed below economic thresholds, gated by slow trial-and-error search across an enormous materials space.",
   "blockerType": "Membrane / interface efficiency",
   "unlock": "AI-driven materials discovery has exploded the candidate space: [DeepMind's GNoME predicted 2.2 million stable structures \u2014 ~381,000 new convex-hull entries, roughly a 10\u00d7 expansion](https://www.nature.com/articles/s41586-023-06735-9), including new catalyst/electrolyte families \u2014 and autonomous labs are synthesizing them, giving solar-fuel research a vastly larger, AI-screened pool to find efficient, durable photoelectrocatalysts.",
   "now": "Could now restart the catalyst search with AI-screened candidates and self-driving labs instead of one-at-a-time trial and error.",
   "impact": [
    [
     "2.2M",
     "stable structures predicted by GNoME"
    ],
    [
     "~10\u00d7",
     "expansion of known stable inorganic crystals"
    ],
    [
     "736",
     "already experimentally synthesized"
    ],
    [
     "solar fuels",
     "storable, drop-in low-carbon fuel"
    ]
   ],
   "diff": [
    [
     "materials search",
     "slow trial-and-error",
     "AI-screened, ~10\u00d7 larger space"
    ],
    [
     "catalyst discovery",
     "human-paced",
     "self-driving labs synthesize candidates"
    ],
    [
     "efficiency/stability",
     "below economic threshold",
     "broader pool to cross the threshold"
    ],
    [
     "program",
     "JCAP defunded",
     "AI-accelerated revival path"
    ]
   ],
   "source_url": "https://www.nature.com/articles/s41586-023-06735-9"
  },
  {
   "id": "asteroid",
   "title": "Asteroid Mining (Planetary Resources / DSI)",
   "era": "2012\u20132019",
   "status": "stalled",
   "score": 45,
   "from": "Earth & Resources",
   "unlocks": [
    "Earth & Resources",
    "Aerospace"
   ],
   "blurb": "Mining metals and water from asteroids \u2014 the startups folded because reaching and prospecting targets cost too much. Cheap reusable launch rewrites the math.",
   "then": "Planetary Resources and Deep Space Industries aimed to prospect and extract resources from near-Earth asteroids; both folded around 2018\u20132019.",
   "blocker": "Reaching, prospecting, and extracting from asteroids was far too expensive and slow to close the business case \u2014 dominated by launch cost and bespoke spacecraft.",
   "blockerType": "Drilling & extraction cost",
   "unlock": "Fully-reusable heavy-lift is collapsing the dominant cost term: [SpaceX Starship targets a ~10\u201340\u00d7 drop in $/kg-to-orbit at 100\u2013150 t payload](https://en.wikipedia.org/wiki/SpaceX_Starship), and ultra-cheap prospecting probes (AstroForge's ~$3.5M Odin) attack the per-mission spacecraft cost \u2014 together dismantling the cost stack that killed the first wave.",
   "now": "Could now revisit prospecting-first business models on radically cheaper launch plus low-cost dedicated probes.",
   "impact": [
    [
     "10\u201340\u00d7",
     "potential $/kg-to-orbit reduction"
    ],
    [
     "100\u2013150 t",
     "Starship payload to LEO"
    ],
    [
     "~$3.5M",
     "AstroForge Odin prospecting probe cost"
    ],
    [
     "water+metals",
     "in-space propellant and PGM supply"
    ]
   ],
   "diff": [
    [
     "launch cost",
     "dominant, business-case killer",
     "reusable heavy-lift, ~10\u201340\u00d7 cheaper"
    ],
    [
     "prospecting craft",
     "bespoke, expensive",
     "low-cost dedicated probes"
    ],
    [
     "sample heritage",
     "limited",
     "OSIRIS-REx / Hayabusa2 returns"
    ],
    [
     "status",
     "first wave folded ~2019",
     "new entrants on cheaper launch"
    ]
   ],
   "source_url": "https://en.wikipedia.org/wiki/SpaceX_Starship"
  },
  {
   "id": "arglass",
   "title": "AR Smart Glasses (Google Glass era)",
   "era": "2013\u20132015",
   "status": "stalled",
   "score": 48,
   "from": "Consumer Tech",
   "unlocks": [
    "Consumer Tech",
    "Computing & AI"
   ],
   "blurb": "Everyday augmented-reality glasses that flopped because you couldn't manufacture a bright, wide, see-through display in a glasses form factor \u2014 now demonstrated.",
   "then": "Google Glass and contemporaries promised wearable AR but stalled around 2013\u20132015 on display quality, bulk, and use case.",
   "blocker": "There was no way to mass-produce bright, compact, wide-field-of-view see-through displays (waveguides + microdisplays) at consumer cost/quality, and the electronics were too heavy for a glasses form factor.",
   "blockerType": "Manufacturing precision & scale",
   "unlock": "Meta's Orion demonstrated [power-efficient micro-LED projectors with high-refractive-index silicon-carbide waveguides delivering a ~70\u00b0 field of view](https://www.meta.com/blog/orion-ar-glasses-augmented-reality/) \u2014 the widest in a glasses form factor \u2014 plus an off-board compute puck to shed heavy electronics, directly dissolving the display precision-manufacturing blocker, with on-device AI providing the missing use case.",
   "now": "Could now ship genuinely wearable wide-FOV AR, with micro-LED + SiC-waveguide manufacturing and on-device AI assistants.",
   "impact": [
    [
     "~70\u00b0",
     "field of view (widest in a glasses form factor)"
    ],
    [
     "milliwatts",
     "micro-LED projector power draw"
    ],
    [
     "SiC",
     "single-plate silicon-carbide waveguide lenses"
    ],
    [
     "on-device AI",
     "the use case Glass lacked"
    ]
   ],
   "diff": [
    [
     "display",
     "dim, narrow, bulky",
     "micro-LED + SiC waveguide, wide-FOV"
    ],
    [
     "manufacturing",
     "no consumer-grade see-through display",
     "demonstrated at glasses scale"
    ],
    [
     "electronics weight",
     "all on the head",
     "off-board compute puck"
    ],
    [
     "use case",
     "thin, unclear",
     "on-device AI assistant"
    ]
   ],
   "source_url": "https://www.meta.com/blog/orion-ar-glasses-augmented-reality/"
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
    "judge": 0.05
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
    "judge": 0.05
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
    "judge": 0.05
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
    "judge": 0.1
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
    "judge": 0.0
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
    "judge": 0.05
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
    "judge": 0.0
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
    "judge": 0.0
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
    "judge": 0.0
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
    "judge": 0.0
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
    "judge": 0.7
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
    "judge": 0.0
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
    "judge": 0.3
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
    "judge": 0.0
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
    "judge": 0.3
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
    "judge": 0.3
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
    "judge": 0.6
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
    "judge": 0.3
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
    "judge": 0.1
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
    "judge": 0.1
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
    "judge": 0.0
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
    "judge": 0.05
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
    "judge": 0.0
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
    "judge": 0.0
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
    "judge": 0.05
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
    "judge": 0.3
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
 "generated": "2026-06-13T22:04:23.325894Z"
};
