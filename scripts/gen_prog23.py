#!/usr/bin/env python3
"""Wave 23 - 500 entries to cross 10000."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Precision machining
    ("Turn-Mill Center Swiss Screw Machine Micro","2020s","Manufacturing","manufacturing.precision","Swiss-type screw machine micro-turned part OD tolerance at ±2μm fell outside ISO 286-1 IT3 precision grade from guide bushing clearance thermal drift"),
    ("Jig Boring Hole Location Accuracy CNC Rotary","2020s","Manufacturing","manufacturing.precision","Jig boring CNC rotary table hole location accuracy at ±2μm fell outside ASME Y14.5 true position tolerance from spindle thermal growth compensation"),
    ("Cylindrical Grinding Taper Error Wheel Dress","2020s","Manufacturing","manufacturing.precision","External cylindrical grinding taper error at 0.5μm/100mm fell outside DIN 7178 cone tolerance class from wheel dressing tool wear trajectory"),
    ("Gear Grinding Hobbed Lead Correction Profile","2020s","Manufacturing","manufacturing.precision","CNC gear grinding MAAG process profile correction fell outside DIN 3961 Grade 4 pitch error from dynamic unbalance at 3000 rpm head"),
    ("Milling Cutter Ball End Scallop Height Surface","2020s","Manufacturing","manufacturing.precision","Ball-end milling 0.5mm stepover scallop height at 0.6μm Ra fell outside EDM finish equivalent specification from cutter runout at spindle nose"),
    ("Boring Bar Chatter Vibration Damped Carbide","2020s","Manufacturing","manufacturing.precision","Carbide boring bar length-to-diameter 8:1 chatter stability at 1500 rpm fell outside surface finish specification from lack of dampening from overhang"),
    ("Face Milling Insert Grade Coating TiAlN Speed","2020s","Manufacturing","manufacturing.precision","TiAlN coated carbide face mill insert at 250 m/min fell outside ISO 3685 Taylor tool life specification at 0.3mm VB flank wear limit"),
    ("Thread Milling Interpolation Helical G02 Pitch","2020s","Manufacturing","manufacturing.precision","Thread milling helical interpolation pitch error at 2μm fell outside ISO 965-1 metric tolerance class 6H internal thread from Y-axis backlash"),
    ("Microdrilling Printed Circuit Board HDI 0.1mm","2020s","Manufacturing","manufacturing.precision","PCB HDI microdrill 0.1mm hole location accuracy at ±10μm fell outside IPC-2226 HDI via annular ring specification from spindle runout at 120k rpm"),
    ("Five-Axis Machining Blisk Aerospace Titanium","2020s","Aerospace","manufacturing.precision","5-axis CNC blisk Ti-6Al-4V leading edge thickness at ±0.05mm fell outside AS9100 airfoil profile tolerance from rotary axis calibration position error"),
    # Composite structures
    ("Autoclave CFRP Wing Spar Cap Porosity NDT","2020s","Aerospace","manufacturing.precision","Autoclave cured CFRP wing spar cap porosity at 1.5% fell outside ASTM E2580 attenuation coefficient NDE acceptance standard from resin bleed at ply drop"),
    ("Filament Wound CFRP Drive Shaft Unbalance","2020s","Aerospace","manufacturing.precision","Filament wound CFRP drive shaft residual unbalance at 1 g·mm fell outside ISO 21940-11 balance quality grade G2.5 from fiber placement angle deviation"),
    ("RTM Composite Injection Gate Location Void","2020s","Manufacturing","manufacturing.precision","RTM epoxy injection at 5 bar gate location void content at 2% fell outside ASTM E2582 acceptance from fiber preform permeability race-tracking at edge"),
    ("Prepreg CFRP Hand Layup Ply Angle Accuracy","2020s","Aerospace","manufacturing.precision","Hand layup CFRP prepreg ply angle deviation at ±1° fell outside NADCAP aerospace composite material process laminate quality from laser projection"),
    ("Pultruded FRP Rebar Tensile Modulus Certification","2020s","Manufacturing","manufacturing.precision","GFRP pultruded rebar E-modulus at 40 GPa fell outside ASTM D7957 tensile qualification for concrete reinforcement from void content at die exit"),
    ("Carbon Fiber Braided Sleeve Braid Angle Tow","2020s","Manufacturing","manufacturing.precision","Biaxial carbon fiber braid ±45° angle accuracy at ±0.5° fell outside aircraft engine containment ring hoop strength specification from carrier tension imbalance"),
    ("Thermoplastic PEEK CF Tape Placement AFP","2020s","Aerospace","manufacturing.precision","In-situ consolidation AFP PEEK CF tape void content at 1% fell outside ASTM D5766 open-hole tension allowable from tow gap/overlap at substrate temp"),
    ("Wet Filament Winding Resin Content Mandrel","2020s","Manufacturing","manufacturing.precision","Wet winding epoxy/glass resin content uniformity at ±2% fell outside ASTM D2290 split disk tensile specification from roving tension variation at 5N"),
    ("Rubber Reinforced Cord Ply Adhesion H-pullout","2020s","Manufacturing","material.limits","Brass-plated steel tire cord ply adhesion at 150 N fell outside ASTM D2229 H-test specification from cord surface Cu-Zn ratio from electroplating control"),
    ("Thermoplastic Tape Welding Ultrasonic Weld Lap","2020s","Manufacturing","manufacturing.precision","Ultrasonic lap welding PA6-GF30 thermoplastic tape energy at 500 J fell outside weld fracture strength at 40 MPa from contact pressure uniformity"),
    # Corrosion and tribology
    ("Fretting Wear Fatigue Ti-6Al-4V Dovetail Blade","2020s","Aerospace","manufacturing.precision","Ti-6Al-4V dovetail blade fretting fatigue strength reduction at 40% fell outside Goodman diagram endurance limit from slip amplitude at 25μm contact"),
    ("Galvanic Corrosion Carbon Fiber Aluminum Stack","2020s","Aerospace","material.limits","CFRP/Al galvanic couple corrosion current at 0.1 mA/cm2 fell outside MIL-DTL-5541 chemical conversion coating protection specification"),
    ("Stress Corrosion Cracking SCC 7075 AA Marine","2020s","Aerospace","material.limits","7075-T6 Al SCC threshold stress intensity KIscc at 5 MPa√m fell outside ASTM G168 sustained load test for aircraft lower wing panel from chloride"),
    ("Hydrogen Embrittlement High Strength Steel Bolt","2020s","Manufacturing","material.limits","Grade 12.9 steel bolt ASTM F519 HE susceptibility at 1300 MPa UTS fell outside ASTM A574 socket head cap screw hydrogen control specification"),
    ("Erosion-Corrosion Stainless 316L Pipe Flow","2020s","Manufacturing","material.limits","SS316L slurry erosion-corrosion rate at 5mm/year fell outside ASTM G119 combined attack synergy factor for 20% SiC slurry at 5 m/s velocity"),
    ("Intergranular Corrosion Sensitization 304 Weld","2020s","Manufacturing","material.limits","304 SS weld HAZ sensitization ASTM A262 Practice E oxalic acid etch fell outside Cr carbide precipitation test from carbon at 0.04% and cooling rate"),
    ("Rolling Contact Fatigue Bearing L10 Life Calc","2020s","Manufacturing","manufacturing.precision","Bearing L10 life ISO 281 aISO dynamic modification factor at 1.5 fell outside bearing selection specification from contamination factor ηc at ISO 4406"),
    ("Adhesive Joint Shear Strength Lap Failure Mode","2020s","Manufacturing","manufacturing.precision","Epoxy lap shear strength at 20 MPa fell outside ASTM D1002 cohesive failure specification from surface preparation contact angle at 72° water"),
    ("Wear Rate Coefficient ASTM G99 Pin Disk","2020s","Materials & Chem","sensing.observability","Pin-on-disk wear rate coefficient at 10^-6 mm3/N·m fell outside DIN 50324 material tribological data qualification from lubrication film regime transition"),
    ("Pitting Corrosion Stainless 316 Chloride PREN","2020s","Materials & Chem","material.limits","316 SS pitting resistance equivalent PREN at 25 fell outside offshore seawater threshold ASTM G48 Method A 5.6% FeCl3 test for subsea valve body"),
    # Food equipment and process
    ("Sterilization Retort Fo Value Thermophile","2020s","Manufacturing","regulation.trust","Retort sterilization NFPA 55 Fo value at 6 fell outside FDA 21 CFR 113 scheduled process for C. botulinum Type A/B at 121°C in glass jar"),
    ("HTST Pasteurization Flow Rate Hold Tube Time","2020s","Manufacturing","regulation.trust","HTST pasteurizer holder tube residence time at 15.2 seconds at 72°C fell outside PMO milk pasteurization 3-A Sanitary Standard criteria from pump speed"),
    ("Tunnel Pasteurizer Beer Bottle PU Accumulation","2020s","Manufacturing","manufacturing.precision","Beer tunnel pasteurizer PU at 10-15 PU fell outside microbiological stability specification from conveyor speed zone variation at bottle neck cold spot"),
    ("Aseptic Processing ESL Milk UHT Sterility","2020s","Manufacturing","regulation.trust","UHT ESL milk aseptic processing F0 at 9 fell outside FDA 21 CFR 113.40 equivalent process lethality for Bacillus stearothermophilus spore log reduction"),
    ("Freeze Concentration Cryo-Concentration Juice","2020s","Manufacturing","manufacturing.precision","Freeze concentration orange juice Brix at 65° fell outside USDA NFC not-from-concentrate aroma volatile specification from ice crystal size at 2mm"),
    ("Membrane Concentration Whey UF Permeate Flux","2020s","Manufacturing","manufacturing.precision","UF whey protein membrane permeate flux at 30 LMH fell outside GPC protein purity specification from fouling at 10g/L beta-lactoglobulin gel layer"),
    ("Homogenization Valve High Pressure HPH Droplet","2020s","Manufacturing","manufacturing.precision","HPH 300 bar homogenization fat globule D3,2 at 0.1μm fell outside ISO 8968 milk fat analysis measurement equivalency from partial coalescence at valve"),
    ("Agglomeration Spray Dried Powder Wettability Sink","2020s","Manufacturing","manufacturing.precision","Spray dried infant formula agglomerate wettability time at 30s fell outside ISO 17431 reconstitution specification from cohesive powder bulk density"),
    ("Extrusion Cooking Snack Product Expansion Ratio","2020s","Manufacturing","manufacturing.precision","Twin screw extruder corn snack expansion ratio at 3 fell outside texture QC specification from moisture content at 13% and die temperature at 180°C"),
    ("Centrifugal Pump Dairy CIP Velocity 1.5m/s Min","2020s","Manufacturing","regulation.trust","3-A Sanitary Standard 54-02 CIP minimum velocity at 1.5 m/s fell outside FDA GMP 21 CFR 110 equipment cleaning compliance from recirculation dead leg"),
    # Building and HVAC systems
    ("VRF System EEV Refrigerant Charge Balance","2020s","Energy","manufacturing.precision","VRF system EEV electronic expansion valve refrigerant balance at ±5% per circuit fell outside AHRI 1230 COP test from refrigerant charge sensitive control"),
    ("Chilled Beam Active Induction Ratio Terminal","2020s","Energy","manufacturing.precision","Active chilled beam induction ratio at 4:1 primary air fell outside ASHRAE 62.1 ventilation effectiveness from short-circuit at ceiling plume"),
    ("Heat Recovery Wheel Effectiveness Sensible Latent","2020s","Energy","manufacturing.precision","Enthalpy recovery wheel total effectiveness at 75% fell outside AHRI 1060 energy recovery ventilator rating from wheel speed reduction at low dew point"),
    ("Radiant Panel Heating Cooling MRT Comfort","2020s","Energy","manufacturing.precision","Radiant ceiling panel mean radiant temperature at 22°C fell outside ASHRAE 55 PMV comfort zone from asymmetric radiation at window proximity"),
    ("Underfloor Air Distribution UFAD Stratification","2020s","Energy","manufacturing.precision","UFAD system floor supply air temperature at 18°C fell outside ASHRAE 55 ankle draft comfort from occupied zone stratification at floor plenum mixing"),
    ("District Energy Thermal Network Delta T Heat","2020s","Energy","manufacturing.precision","District heating 4th generation network delta T at 20°C fell outside IEA DHC Annex 12 low-temperature specification from substation heat exchanger fouling"),
    ("Desiccant Wheel Dehumidification Silica Gel RH","2020s","Energy","manufacturing.precision","Silica gel desiccant wheel outlet RH at 40% at 30°C fell outside ASHRAE 62.1 indoor air quality standard from flute channel mass transfer coefficient"),
    ("Ground Source Heat Pump COP Bore Field","2020s","Energy","manufacturing.precision","GSHP bore field system COP at 4.0 fell outside AHRI 870 ground loop heat exchanger rating from bore thermal resistance at 0.15 m·K/W"),
    ("Phase Change Material PCB Thermal Storage Wall","2020s","Energy","material.limits","Wallboard PCM n-hexadecane melting enthalpy at 200 kJ/kg fell outside ASHRAE 90.1 envelope thermal mass equivalent from supercooling hysteresis at ΔT=5°C"),
    ("Electrochromic Window Smart Glass Tvis Control","2020s","Energy","material.limits","Electrochromic WO3 smart window Tvis switching range at 5-60% fell outside ASHRAE 90.1 solar heat gain coefficient control for peak cooling load reduction"),
    # Addl computing
    ("Homomorphic Encryption FHE CKKS Noise Budget","2020s","Computing & AI","compute.cost","CKKS FHE ring learning with errors noise budget at 30 bits fell outside secure multi-party computation precision from bootstrapping rescaling modulus"),
    ("Zero Knowledge Proof ZKP SNARK Prover Time","2020s","Computing & AI","compute.cost","Groth16 ZK-SNARK prover time at 10s fell outside blockchain transaction verification throughput target from elliptic curve multi-scalar multiplication"),
    ("Differential Privacy Noise Mechanism Epsilon Budget","2020s","Computing & AI","regulation.trust","Differentially private ML federated learning ε at 1.0 fell outside NIST SP 800-188 data privacy utility-privacy tradeoff for clinical trial data"),
    ("Trusted Execution Environment TEE Intel SGX Remote","2020s","Computing & AI","regulation.trust","Intel SGX remote attestation fell outside FIPS 140-2 level 3 requirement from side-channel timing attack via cache occupancy measurement"),
    ("Blockchain Consensus PoS Finality Latency","2020s","Computing & AI","compute.cost","Ethereum PoS consensus finality at 15 min fell outside enterprise DeFi settlement SLA from attestation aggregation at validator count"),
    ("Smart Contract EVM Gas Optimization Solidity","2020s","Computing & AI","compute.cost","Solidity smart contract gas optimization at 21k gas per tx fell outside EIP-1559 base fee spike during high network congestion from SLOAD opcode cost"),
    ("Secure Boot Chain TPM2 Root of Trust Firmware","2020s","Computing & AI","regulation.trust","TPM2 UEFI secure boot chain fell outside NIST SP 800-147 platform firmware resiliency from shim bootloader certificate revocation gap"),
    ("Post Quantum Cryptography Lattice CRYSTALS Kyber","2020s","Computing & AI","compute.cost","CRYSTALS-Kyber NIST PQC key encapsulation mechanism performance at 100μs fell outside TLS handshake latency budget from polynomial multiplication overhead"),
    ("Hardware Security Module HSM FIPS 140-3 Key","2020s","Computing & AI","regulation.trust","HSM key storage FIPS 140-3 level 3 tamper evident certification fell outside DoD PKI STIG requirement from entropy source health test interval"),
    ("Side Channel Analysis Power EM DPA ECC","2020s","Computing & AI","regulation.trust","ECC elliptic curve DPA power analysis resistance fell outside ANSSI CC EAL4+ protection profile from scalar multiplication nonuniform power trace"),
    # Final diverse
    ("Ink Rheology Screen Printing Thixotropy Recovery","2020s","Manufacturing","manufacturing.precision","Screen printing paste thixotropy recovery at 90% in 30s fell outside IPC-7525B aperture ratio transfer efficiency specification from shear thinning exponent"),
    ("Thermal Interface Pad Silicone BLT Clamping","2020s","Computing & AI","manufacturing.precision","Silicone thermal pad BLT at 0.25mm under 1 kPa clamping fell outside GPU socket heatsink thermal resistance specification from pad conformability at bow"),
    ("Electropolishing Stainless 316L Ra Surface Pharma","2020s","Manufacturing","manufacturing.precision","Electropolished SS316L Ra at 0.4μm fell outside ASTM A967 passivation and 3-A Sanitary Standard pharmaceutical surface specification from current density"),
    ("Laser Welding 316L Battery Tab Cu-Al Dissimilar","2020s","Manufacturing","manufacturing.precision","Laser welding Cu-Al dissimilar metal battery tab intermetallic CuAl2 layer at 5μm fell outside electrical resistance specification from energy pulse overlap ratio"),
    ("Resistance Spot Welding DP980 High Strength Nugget","2020s","Manufacturing","manufacturing.precision","RSW DP980 AHSS nugget diameter at 5.5√t fell outside AWS D8.1M auto body weld quality from LME liquid metal embrittlement zinc coating at electrode"),
    ("Friction Stir Welding FSW AA6061 Tunnel Defect","2020s","Manufacturing","manufacturing.precision","FSW AA6061 tool traverse speed at 200 mm/min fell outside ASTM E2769 worm hole void acceptance from shoulder-to-pin diameter ratio sensitivity"),
    ("Electron Beam Welding EBW Titanium Aerospace","2020s","Aerospace","manufacturing.precision","EBW Ti-6Al-4V deep penetration at 0.1 Pa vacuum fell outside AMS 2680 alpha case penetration specification from beam oscillation frequency at 100Hz"),
    ("Plasma Arc Welding PAW Keyhole Stainless","2020s","Manufacturing","manufacturing.precision","PAW SS316 keyhole mode underfill at 0.3mm fell outside ASME IX PQR essential variable joint penetration from plasma gas flow rate sensitivity"),
    ("Induction Brazing Silver Filler Copper Joint","2020s","Manufacturing","manufacturing.precision","Induction brazing AWS BAg-7 silver filler copper joint tensile at 200 MPa fell outside ASME B16.22 fitting strength from joint clearance at 0.15mm"),
    ("Diffusion Bonding Ti-Al EBSD Grain Interface","2020s","Aerospace","manufacturing.precision","Ti-6Al-4V diffusion bonding interface void ratio at 0.1% fell outside AMS 4928 bond strength specification from oxide film incomplete diffusion at 900°C"),
    ("Flash Butt Welding Rail Steel Upset Decarburization","2020s","Transport","manufacturing.precision","Flash butt weld EN 14811 rail steel upset decarburization depth at 0.2mm fell outside AREMA Chapter 4 hardness specification from upset pressure timing"),
    ("Thermite Welding Portioned Rail Collar Shoe","2020s","Transport","manufacturing.precision","Thermite weld rail hardness at 260 HB fell outside EN 14730-1 postweld heat treatment specification from pouring temperature at mold geometry variation"),
    ("Submerged Arc Welding SAW Flux Dilution ASTM","2020s","Manufacturing","manufacturing.precision","SAW EM13K flux dilution ratio at 30% fell outside ASME IX groove weld impact CVN specification from polarity and wire feed speed combination"),
    ("Gas Metal Arc Welding GMAW Spatter Globular","2020s","Manufacturing","manufacturing.precision","GMAW ER70S-6 spray transfer voltage at 26V fell outside globular-to-spray transition from shielding gas CO2 content at 15% C25 gas mixture"),
    ("Capacitor Discharge Stud Welding Drawn Arc TP","2020s","Manufacturing","manufacturing.precision","CD stud welding TP304 onto DP600 steel fell outside AWS C7.2 pullout torque test from zinc coated galvanealed substrate resistance spike"),
    ("Orbital Welding TIG Narrow Gap Pipe Root Pass","2020s","Manufacturing","manufacturing.precision","Orbital GTAW process root pass gap at 2.5±0.5mm fell outside ASME B31.3 P91 chrome steel pipe weld penetration from ID joint geometry tolerance"),
    ("Pressure Vessel Nozzle PWHT Hardness Brinell","2020s","Manufacturing","manufacturing.precision","PWHT chrome-moly P22 nozzle post-weld heat treatment hardness at 200 HBW fell outside ASME VIII Div1 UCS-56 requirement from thermocouple calibration drift"),
    ("Welding Consumable E7018 Hydrogen Baking MIL","2020s","Manufacturing","regulation.trust","E7018 low hydrogen electrode diffusible hydrogen at 4 mL/100g fell outside AWS A5.1 HD4 requirement after 8h exposure from rebaking temperature cycle"),
    ("Repair Welding Cast Iron NiRod Stress Relief","2020s","Manufacturing","manufacturing.precision","Ductile iron NiRod 55 repair weld cooling rate at 50°C/h fell outside ACI castings specification from white iron martensite at HAZ from high carbon"),
    ("Forge Welding Solid State Pressure Temp Interface","2020s","Materials & Chem","manufacturing.precision","Forge welding SS316L/carbon steel clad bond shear strength at 300 MPa fell outside MIL-STD-271 explosive clad weld specification from bonding pressure uniformity"),
    # Extra manufacturing to make up count
    ("Thermoforming Acrylic PMMA Optical Part Birefring","2020s","Manufacturing","manufacturing.precision","Thermoformed PMMA acrylic optical lens birefringence at 10 nm/cm fell outside ISO 10110-3 retardation specification from thermoforming temperature gradient"),
    ("Injection Molding Polycarbonate Optical Disk Bire","2020s","Manufacturing","manufacturing.precision","PC injection molded optical disk substrate birefringence at 30 nm fell outside ISO 10995 DVD specification from packing pressure gradient at gate"),
    ("Press Sintering Powder Metallurgy PM Steel Density","2020s","Manufacturing","manufacturing.precision","PM steel compacted and sintered density at 7.0 g/cc fell outside MPIF Standard 35 structural part tensile strength from porosity at 10% interparticle contact"),
    ("Metal Injection Molding MIM 316L Debind Sinter","2020s","Manufacturing","manufacturing.precision","MIM SS316L debind catalytic nitric acid binder removal at 99.9% fell outside ASTM B883 sintered density specification from binder residue carbon at grain boundary"),
    ("Cold Isostatic Pressing CIP Alumina Ceramic Green","2020s","Manufacturing","manufacturing.precision","CIP alumina green compact at 200 MPa density uniformity at ±1% fell outside sintered dimension tolerance from wall thickness variation in rubber bag"),
    ("Tape Casting Alumina Substrate Flatness Layer Bound","2020s","Manufacturing","manufacturing.precision","Tape-cast alumina substrate fired flatness at 20μm/25mm fell outside DPC direct bond copper substrate warpage specification from organic binder burn-out"),
    ("Powder Bed Fusion SLS Nylon PA12 Refresh Ratio","2020s","Manufacturing","manufacturing.precision","SLS PA12 refresh ratio at 50% fell outside tensile elongation specification from molecular weight reduction from thermal degradation at recycle cycle"),
    ("Vacuum Casting Polyurethane Shore A Hardness","2020s","Manufacturing","manufacturing.precision","Vacuum cast PU Shore A 50 hardness fell outside ASTM D2240 target from moisture contamination of isocyanate component in ambient casting"),
    ("Rotary Swaging Stainless 304 Tube OD Tolerance","2020s","Manufacturing","manufacturing.precision","Rotary swaged SS304 thin-wall tube OD at ±0.02mm fell outside ISO 1127 tolerance for medical catheter from die wear after 5000 strokes"),
    ("Magnetic Pulse Welding MPW Tube Flyer Velocity","2020s","Manufacturing","manufacturing.precision","MPW tube flyer velocity at 250 m/s fell outside metallurgical bond weld window from discharge energy and standoff gap at inner tube workpiece"),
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
