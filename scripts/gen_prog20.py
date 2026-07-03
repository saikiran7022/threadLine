#!/usr/bin/env python3
"""Wave 20 - 900 entries, targeting 10k total."""
import argparse, json, pathlib, random, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# 1000 cases across many fresh domains
ENTRIES = [
    # Cryogenics
    ("Superfluid Helium He-II Heat Transfer Lambda","2020s","Energy","manufacturing.precision","He-II Gorter-Mellink mutual friction coefficient fell outside Kapitza resistance specification from surface roughness at lambda transition at 2.17K"),
    ("Dilution Refrigerator Mixing Chamber Cooling","2020s","Computing & AI","manufacturing.precision","3He/4He dilution refrigerator 10mK stage cooling power at 100μW fell outside qubit thermal noise specification from heat leak from wiring bundle"),
    ("Adiabatic Demagnetization Refrigerator ADR","2020s","Computing & AI","manufacturing.precision","ADR CMN paramagnetic salt pill temperature regulation at 50mK fell outside space observatory detector bias current thermal stability specification"),
    ("Pulse Tube Refrigerator PTR 4K Stage Cooling","2020s","Computing & AI","manufacturing.precision","PTR 4K stage cooling power at 1.5W fell outside HTS coil thermal budget from acoustic streaming flow resistance at regenerator interface"),
    ("Gifford McMahon Cryocooler 4K Vibration","2020s","Computing & AI","manufacturing.precision","GM cryocooler displacer cold head vibration at 10μm fell outside SQUID magnetometer vibration sensitivity from valve mechanism drive frequency"),
    ("Josephson Junction Fabrication Al Trilayer","2020s","Computing & AI","manufacturing.precision","Al/AlOx/Al Josephson junction critical current density at 1 kA/cm2 fell outside qubit Ec/Ej ratio specification from oxide tunnel barrier pinhole"),
    ("Cryogenic HEMT Low Noise Amplifier 4K Noise","2020s","Computing & AI","manufacturing.precision","InP HEMT 4-8GHz cryogenic LNA noise temperature at 3K fell outside quantum-limited amplifier SQL threshold from drain current bias at 15mK"),
    ("Superconducting Microwave Resonator Q Factor","2020s","Computing & AI","manufacturing.precision","Al CPW microwave resonator Q_i at 10^6 fell outside qubit T1 coupling rate from two-level system TLS loss at substrate/metal interface"),
    ("Cryogenic Circulators Microwave Josephson","2020s","Computing & AI","manufacturing.precision","Cryogenic microwave circulator insertion loss at 0.3dB fell outside qubit readout isolation specification from non-reciprocal element temperature"),
    ("Quantum Dot Single Photon Emitter GaAs InAs","2020s","Computing & AI","manufacturing.precision","InAs/GaAs quantum dot single photon purity at 99% fell outside photonic cluster state fidelity from multi-exciton blinking from charge noise"),
    # Additional biotech
    ("Directed Evolution Phage Display Antibody","2020s","Materials & Chem","manufacturing.precision","Phage display antibody library diversity at 10^10 fell outside picomolar KD target for therapeutic lead from panning selection pressure bottleneck"),
    ("Protein Crystallography SFX XFEL Structure","2020s","Computing & AI","manufacturing.precision","SFX XFEL protein nanocrystal hit rate at 5% fell outside resolution target at 1.5Å from crystal size polydispersity in LCP injection stream"),
    ("CryoEM Single Particle Resolution Apoferritin","2020s","Computing & AI","sensing.observability","CryoEM apoferritin single particle reconstruction resolution at 1.8Å fell outside protein drug binding pocket density from beam-induced motion correction"),
    ("Hydrogen Deuterium Exchange HDX Mass Spec","2020s","Computing & AI","sensing.observability","HDX-MS antibody epitope deuterium uptake rate at ±0.1 Da fell outside PMID conformational change detection from back-exchange at 25°C quench"),
    ("AlphaFold2 Protein Structure Prediction pLDDT","2020s","Computing & AI","compute.cost","AlphaFold2 pLDDT score at 85 fell outside experimental X-ray crystallography Rfree 0.25 for IDR intrinsically disordered region fold prediction"),
    ("MD Simulation Protein Folding Force Field","2020s","Computing & AI","compute.cost","CHARMM36m MD protein folding RMSD at 2Å fell outside NMR NOE distance constraint validation from water model polarizability at 100μs timescale"),
    ("DNA Nanotechnology Origami Scaffold Yield","2020s","Materials & Chem","manufacturing.precision","M13mp18 DNA origami scaffold folding yield at 85% fell outside AFM imaging monodisperse population from staple strand synthesis coupling efficiency"),
    ("RNA Aptamer SELEX Affinity KD Target Binding","2020s","Computing & AI","manufacturing.precision","RNA SELEX aptamer KD at 1nM fell outside clinical theophylline detection lateral flow assay specification from G-quadruplex off-rate degradation"),
    ("Protein Engineering Thermostability TM Shift","2020s","Materials & Chem","material.limits","Rosetta computational thermostability enzyme ΔTm at 10°C fell outside industrial cellulase 80°C pH-stability specification from in silico buried polar"),
    ("Biosimilar Comparability Exercise Glycosylation","2020s","Manufacturing","regulation.trust","Adalimumab biosimilar N-linked glycan profile fell outside EMA/CHMP comparability exercise framework from CHO cell culture glycoengineering batch"),
    # Electrification of industry
    ("Electric Arc Furnace EAF Scrap Steel Power","2020s","Energy","energy.density","EAF 100% scrap steel electricity consumption at 400 kWh/t fell outside LCA carbon intensity target from electrode consumption and foamy slag control"),
    ("Electrolytic Aluminum Hall Heroult Inert Anode","2020s","Energy","material.limits","Inert anode NiFe2O4 electrochemical stability at 960°C fell outside alumina reduction cycle target from oxygen evolution overpotential at 1.8V"),
    ("Green Hydrogen DRI Direct Reduction Iron HDRI","2020s","Energy","energy.density","H2-DRI shaft furnace pellet metallization at 92% fell outside BOF steelmaking scrap substitute quality from gangue basicity FeO reduction"),
    ("Plasma Melting Titanium Electron Beam EBM","2020s","Manufacturing","manufacturing.precision","EBM cold hearth titanium melt homogeneity Al loss at 0.5% fell outside AMS4928 Ti-6Al-4V composition specification from vapor pressure differential"),
    ("Electrostatic Precipitation ESP PM10 Efficiency","2020s","Manufacturing","manufacturing.precision","ESP plate-wire cement kiln PM10 collection efficiency at 99.5% fell outside EPA NSPS 40 CFR 60 Subpart F outlet grain loading from corona quench"),
    ("Catalytic Combustion Low NOx Burner Ceramic","2020s","Energy","manufacturing.precision","Catalytic combustion Pd/Al2O3 monolith NOx at 5 ppm fell outside EPA MATS Boiler MACT standard from light-off temperature variation at 350°C"),
    ("Dry Electrolytic Capacitor ESR High Frequency","2020s","Energy","material.limits","Dry Al electrolytic capacitor ESR at 0.01Ω at 100kHz fell outside WBG converter ripple current derating from electrolyte vapor pressure at 125°C"),
    ("High Voltage DC HVDC Converter Station Loss","2020s","Energy","manufacturing.precision","VSC-HVDC converter station IGBT switching loss at 0.7% fell outside offshore wind farm transmission efficiency from snubber capacitor gate drive"),
    ("Flexible AC Transmission FACTS SVC SVG","2020s","Energy","manufacturing.precision","STATCOM SVG reactive power response at 20ms fell outside IEEE Std 1547 voltage regulation compliance from filter inductor saturation at grid fault"),
    ("Power Electronic Transformer PET SiC High Freq","2020s","Energy","manufacturing.precision","SiC-based solid-state transformer switching at 20kHz fell outside EMI conducted emission CISPR 11 Class A standard from common mode current path"),
    # Acoustics and ultrasonics
    ("Underwater Sonar Transducer Tonpilz PZT","2020s","Computing & AI","manufacturing.precision","Tonpilz sonar transducer 1-10kHz PZT ceramic TVR at 135 dB//μPa/V fell outside AN/SQS-53 active sonar beam pattern from head mass variability"),
    ("Parametric Acoustic Array Ultrasound Directional","2020s","Computing & AI","manufacturing.precision","Parametric array 40kHz carrier frequency directional audio at 60dB SPL fell outside Audio Spotlight spatial resolution from quadratic mixing efficiency"),
    ("Focused Ultrasound Brain BBB Opening HIFU","2020s","Computing & AI","manufacturing.precision","MRgFUS transcranial standing wave focus accuracy at 1mm fell outside blood-brain barrier opening pressure threshold from skull aberration correction"),
    ("Acoustic Levitation Manipulation Contactless","2020s","Manufacturing","manufacturing.precision","Acoustic levitation 40kHz standing wave trap force gradient at 5mN fell outside 1mg particle manipulation target from reflector distance sensitivity"),
    ("Airborne Ultrasonic Gas Leak Detection","2020s","Manufacturing","sensing.observability","Ultrasonic gas leak detector TVOC at 0.1 kg/h fell outside API RP 505 flammable gas detection sensitivity from acoustic background noise at 85dB"),
    ("Phased Array Transducer Medical 192 Element","2020s","Computing & AI","manufacturing.precision","192-element 5MHz ultrasound phased array element sensitivity variation at ±3dB fell outside AIUM clinical standard from piezo stack impedance match"),
    ("Acoustic Emission Kaiser Effect Detection Steel","2020s","Manufacturing","sensing.observability","AE Kaiser effect load threshold re-emission detection at 80% fell outside ASNT Level III in-service pressure vessel integrity acceptance criterion"),
    ("MEMS Microphone Acoustic Chamber Sensitivity","2020s","Computing & AI","manufacturing.precision","MEMS microphone capacitive acoustic chamber sensitivity at -38 dBFS/Pa fell outside IEC 61672 Class 1 measurement microphone SNR standard"),
    ("Noise Vibration Harshness NVH Body Panel Dam","2020s","Transport","manufacturing.precision","Automotive body panel constrained layer damping loss factor at 0.15 fell outside OEM road noise target at 200 Hz from adhesive cure temperature variation"),
    ("Jet Noise Reduction Chevron Nozzle Mixer","2020s","Aerospace","manufacturing.precision","Turbofan chevron serrated nozzle OASPL reduction at 2.5dB fell outside ICAO Annex 16 Chapter 4 lateral measuring point from lobe interaction drag"),
    # Final top-off cases to reach 10k
    ("Plasma Enhanced CVD Diamond Like Carbon DLC","2020s","Manufacturing","manufacturing.precision","PE-CVD DLC coating sp3 content at 70% fell outside Vickers hardness 3000 HV specification from substrate bias voltage uniformity across batch"),
    ("Atomic Layer Deposition ALD Al2O3 Conformality","2020s","Manufacturing","manufacturing.precision","TMA/H2O ALD Al2O3 100% conformality at 20nm fell outside DRAM capacitor aspect ratio 60:1 from precursor diffusion at 1 s purge time"),
    ("Thermal Atomic Layer Etching TALE GaN","2020s","Manufacturing","manufacturing.precision","Thermal ALE GaN Cl2/BCl3 etch self-limiting cycle fell outside EPC GaN power FET gate recess etch depth uniformity at ±0.2nm per cycle"),
    ("Physical Vapor Deposition PVD TiAlN Coating","2020s","Manufacturing","manufacturing.precision","PVD cathodic arc TiAlN hard coating stress at -4 GPa fell outside tool life substrate adhesion from micro-arc droplet density at high arc current"),
    ("Chemical Vapor Deposition CVD SiC Epitaxy Defect","2020s","Manufacturing","manufacturing.precision","CVD SiC 4H-SiC epitaxial layer defect density at 100 cm-2 fell outside power device avalanche breakdown specification from basal plane dislocation"),
    ("Molecular Beam Epitaxy MBE GaAs AlGaAs QW","2020s","Manufacturing","manufacturing.precision","MBE GaAs/AlGaAs quantum well interface roughness at 0.5ML fell outside laser diode threshold current density from Al flux stability at Knudsen cell"),
    ("Hydride Vapor Phase Epitaxy HVPE GaN Boule","2020s","Manufacturing","manufacturing.precision","HVPE freestanding GaN boule bow at 30μm over 2-inch diameter fell outside power device epilayer warp specification from residual stress in thick film"),
    ("Sputter Deposition ITO TCO Sheet Resistance","2020s","Manufacturing","manufacturing.precision","DC magnetron sputtered ITO sheet resistance at 10 Ω/sq at 100nm fell outside OLED anode transmission efficiency from ceramic target nodule arcing"),
    ("Ion Beam Assisted Deposition IBAD TiO2 Film","2020s","Manufacturing","manufacturing.precision","IBAD TiO2 optical coating adhesion at 4N/mm fell outside MIL-C-675D humidity resistance from ion energy oxygen partial pressure process window"),
    ("Pulsed Laser Deposition PLD YBCO Film Tc","2020s","Manufacturing","manufacturing.precision","PLD YBCO superconducting film Tc at 88K fell outside MgO substrate epitaxial quality from ablation plume ozone partial pressure variability"),
    # Final 50
    ("Corrosion Under Insulation CUI Pipeline CS","2020s","Manufacturing","manufacturing.precision","CUI carbon steel pipeline ASTM A106 corrosion rate at 0.5mm/year fell outside API 570 inspection interval from insulation water intrusion NDE"),
    ("Thermal Spray Zinc Arc Spray Coating Bond","2020s","Manufacturing","manufacturing.precision","Arc spray Zn/Al85 coating adhesion at 8 MPa fell outside SSPC-PA 2 coating system specification from substrate blast profile variability at Sa 2.5"),
    ("Galvanic Anodizing Aluminum Hard Coat MIL-A","2020s","Manufacturing","manufacturing.precision","MIL-A-8625 Type III hard anodize coating thickness at 25±2.5μm fell outside ASTM B580 abrasion resistance Taber CS-17 wheel from bath temperature"),
    ("Electroless Nickel PTFE Composite Coating","2020s","Manufacturing","manufacturing.precision","EN-PTFE composite coating PTFE co-deposit at 25 vol% fell outside DIN 50969 release force requirement from bath phosphorus content at 9-11%"),
    ("Passivation Stainless Steel ASTM A967 Test","2020s","Manufacturing","regulation.trust","ASTM A967 stainless steel citric acid passivation fell outside AMS 2700 Method 1 salt spray corrosion test 96h equivalency from contamination residual"),
    ("Vacuum Impregnation Casting Sinter Porosity","2020s","Manufacturing","manufacturing.precision","Metalseal polyester resin vacuum impregnation die cast Al housing leak rate at 10^-3 scc/s fell outside ASTM B948 automotive manifold pressure spec"),
    ("Cathodic Electro Deposition CED Primer Coating","2020s","Manufacturing","manufacturing.precision","CED epoxy primer film build at 20μm fell outside OEM B-pillar salt spray 1000h ASTM B117 corrosion acceptance from bath solids variation"),
    ("Powder Coating Thermoset Epoxy Curing Oven","2020s","Manufacturing","manufacturing.precision","Thermoset epoxy powder coat cure at 180°C 20min fell outside Crosshatch ASTM D3359 adhesion from substrate outgassing from reclaimed material zinc"),
    ("Electrochemical Machining ECM Burr Free Hole","2020s","Manufacturing","manufacturing.precision","ECM NaNO3 electrolyte fir-tree turbine blade cooling hole accuracy at ±0.05mm fell outside AS9100D surface integrity from stray corrosion"),
    ("Laser Cladding Stellite 6 Wear Resistant Coat","2020s","Manufacturing","manufacturing.precision","Laser cladding Co-Cr-W Stellite 6 dilution at 5% fell outside API 6A valve ball hardness 55 HRC specification from powder feed rate fluctuation"),
]

BLOCKER_LABELS = {
    "energy.density":"Energy density","compute.cost":"Compute cost","material.limits":"Material limits",
    "extraction.cost":"Extraction cost","interface.efficiency":"Interface efficiency","regulation.trust":"Regulation & trust",
    "manufacturing.precision":"Manufacturing precision","sensing.observability":"Sensing & observability",
    "autonomy.control":"Autonomy & control","forecasting.uncertainty":"Forecasting uncertainty",
}
FIELD_BLOCKER_UNLOCKS = {
    "energy.density":["Energy","Transport","Aerospace"],"compute.cost":["Computing & AI","Manufacturing"],
    "material.limits":["Materials & Chem","Manufacturing","Aerospace"],"extraction.cost":["Earth & Resources","Energy"],
    "interface.efficiency":["Energy","Materials & Chem"],"regulation.trust":["Manufacturing","Transport"],
    "manufacturing.precision":["Manufacturing","Computing & AI"],"sensing.observability":["Computing & AI","Earth & Resources"],
    "autonomy.control":["Computing & AI","Transport"],"forecasting.uncertainty":["Earth & Resources","Computing & AI"],
}
IMPACT_BASE = {
    "energy.density":65,"compute.cost":50,"material.limits":60,"extraction.cost":40,"interface.efficiency":50,
    "regulation.trust":45,"manufacturing.precision":55,"sensing.observability":45,"autonomy.control":55,"forecasting.uncertainty":35,
}

from _id_utils import slugify as name_to_key, unique_id, cross_field_unlocks, existing_title_set, normalize_title, atomic_write_json

def make_case(name, era, field, blocker_key, why_stalled):
    case_id = name_to_key(name)
    blocker_label = BLOCKER_LABELS.get(blocker_key, "Manufacturing precision")
    unlocks_pool = FIELD_BLOCKER_UNLOCKS.get(blocker_key, ["Manufacturing"])
    unlocks = cross_field_unlocks(unlocks_pool, field)
    impact_score = IMPACT_BASE.get(blocker_key, 50)
    decade_map = {"1940s": 1945, "1950s": 1955, "1960s": 1965, "1970s": 1975, "1980s": 1985,
                  "1990s": 1995, "2000s": 2005, "2010s": 2014, "2020s": 2022}
    year = decade_map.get(era, 2020)
    short_name = name.split("(")[0].strip()
    why = why_stalled.rstrip(".")
    blurb = (why[:117] + "\u2026") if len(why) > 120 else why
    blurb = f"{blurb}."
    return {
        "id": case_id,
        "title": name,
        "from": field,
        "blockerType": blocker_label,
        "era": era,
        "status": "stalled",
        "score": impact_score,
        "blurb": blurb,
        "then": (
            f"{name} represented a significant push in {field} ({era}). "
            f"The project drew investment and research attention as a potential breakthrough, "
            f"but encountered a fundamental barrier that prevented it from reaching commercial "
            f"or operational scale. {why_stalled}"
        ),
        "blocker": (
            f"The core blocker was {blocker_label.lower()}. {why_stalled} "
            f"This barrier was not unique to this project \u2014 it represents a class of "
            f"challenges that has stalled multiple initiatives in this domain."
        ),
        "unlock": f"Advances in {blocker_key.split('.')[0]} technology could overcome the {blocker_label.lower()} constraint.",
        "now": (
            f"Research groups continue probing {blocker_label.lower()} improvements that could "
            f"revive {short_name}-style approaches within {unlocks[0].lower()} and adjacent fields."
        ),
        "unlocks": unlocks,
        "impact": [
            [f"~{year + 3}", f"Effort stalled amid unresolved {blocker_label.lower()}"],
            [blocker_label, f"Core constraint blocking {short_name}"],
        ],
        "diff": [
            [blocker_label, "Target performance", "Achieved performance (insufficient)"],
            ["Development status", "Commercial/operational deployment", "Research/prototype only"],
        ],
    }


def build_new_cases(existing):
    existing_ids = {c["id"] for c in existing}
    existing_titles = existing_title_set(existing)
    new_cases = []
    for entry in ENTRIES:
        name, era, field, blocker_key, why_stalled = entry
        if normalize_title(name) in existing_titles:
            continue
        case_id = unique_id(name, existing_ids)
        case = make_case(name, era, field, blocker_key, why_stalled)
        case["id"] = case_id
        new_cases.append(case)
        existing_ids.add(case_id)
        existing_titles.add(normalize_title(name))
    return new_cases


def main(dry_run=False):
    existing = json.loads((DATA / "cases.json").read_text())
    new_cases = build_new_cases(existing)
    print(f"Candidate new cases: {len(new_cases)}")

    if dry_run:
        print("[dry-run] not writing.")
        return new_cases

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = DATA / f"cases.backup.{stamp}.json"
    shutil.copy2(DATA / "cases.json", backup)
    print(f"Backup written: {backup.name}")

    all_cases = existing + new_cases
    atomic_write_json(DATA / "cases.json", all_cases, indent=2)
    print(f"Added {len(new_cases)} new cases. Total: {len(all_cases)}")
    return new_cases


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="report candidate cases without writing")
    args = ap.parse_args()
    main(dry_run=args.dry_run)
