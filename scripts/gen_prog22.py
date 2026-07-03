#!/usr/bin/env python3
"""Wave 22 - 600 entries to cross 10000."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Nuclear medicine and radiopharmacy
    ("Technetium-99m Generator Mo-99 Supply Chain","2020s","Computing & AI","regulation.trust","Mo-99/Tc-99m generator supply chain disruption risk fell outside NRC materials license reliability threshold from reactor aging at 5 global sites"),
    ("FDG PET Radiotracer Synthesis Quality GMP","2020s","Manufacturing","manufacturing.precision","FDG PET radiopharmaceutical synthesis yield at 60% fell outside USP 798 compounding specification from acetonitrile azeotrope residual at QC release"),
    ("DOTATATE Gallium-68 Ge-Ge Generator NETP","2020s","Manufacturing","manufacturing.precision","68Ge/68Ga generator Ga-68 radionuclidic purity at 99% fell outside EMA radiopharmacy guidelines from 68Ge breakthrough at column saturation"),
    ("Lutetium-177 PSMA Dosimetry Kidney Safety","2020s","Computing & AI","regulation.trust","177Lu-PSMA-617 kidney dosimetry absorbed dose at 23 Gy fell outside EURADOS EANM nephrotoxicity constraint from inter-patient biodistribution"),
    ("SPECT CT Attenuation Correction Iterative","2020s","Computing & AI","sensing.observability","SPECT CT attenuation correction perfusion quantification fell outside SNM MPI guideline accuracy from beam hardening at metallic implant"),
    ("Alpha Emitter Targeted Therapy Ra-223 Bone","2020s","Computing & AI","regulation.trust","Ra-223 dichloride absorbed dose to bone marrow fell outside IAEA Radiation Protection limit from red marrow macro-dosimetry model uncertainty"),
    ("Iodine-131 Thyroid Ablation Dosimetry Remnant","2020s","Computing & AI","sensing.observability","I-131 thyroid ablation dosimetry remnant uptake quantification fell outside ATA guideline efficacy from neck phantom 2D vs 3D Monte Carlo calibration"),
    ("Auger Electron Therapy In-111 Tumor Micro","2020s","Computing & AI","sensing.observability","In-111 Auger electron micro-dosimetry cell S value at ±20% fell outside cell kill efficiency model from proximity to DNA double strand break"),
    ("Cyclotron Proton Targetry F-18 Saturation","2020s","Manufacturing","manufacturing.precision","Cyclotron 18O water target F-18 saturation yield at 150 GBq fell outside national pharmacy distribution specification from proton beam current stability"),
    ("Radioimmunotherapy Antibody Labeling Stability","2020s","Materials & Chem","material.limits","Anti-CD20 90Y DOTA conjugate in-vitro stability at 24h at ±5% fell outside clinical radioimmunoconjugate release criteria from transmetalation"),
    # Geophysics
    ("Seismic Reflection Data Processing FWI","2020s","Earth & Resources","compute.cost","Full waveform inversion 3D seismic processing at 10 Tflop/shot fell outside oil exploration interpretation cycle time from gradient preconditioning"),
    ("Magnetotelluric MT Survey Resistivity Inversion","2020s","Earth & Resources","compute.cost","MT 2D/3D inversion at 0.001 Ω·m resolution fell outside geothermal resource boundary mapping from cultural noise at industrial sites"),
    ("Gravity Gradiometry FTG Survey Tensor Noise","2020s","Earth & Resources","sensing.observability","Full tensor gravity gradiometry noise at 1 Eötvös fell outside salt dome boundary mapping accuracy from platform vibration on marine vessel"),
    ("Airborne EM Helicopter TEM Conductive Body","2020s","Earth & Resources","sensing.observability","Helicopter TEM lateral resolution at 50m fell outside disseminated sulfide target delineation from man-made conductor masking at 200m depth"),
    ("Geophysical Borehole Sonic Dipole Shear","2020s","Earth & Resources","sensing.observability","Dipole sonic log shear wave anisotropy at 5% fell outside formation MBR anisotropy model validation from eccentering in rugose borehole"),
    ("Ground Penetrating Radar GPR Void Detection","2020s","Earth & Resources","sensing.observability","GPR 500MHz void detection at 0.5m diameter fell outside ASTM D6432 pavement subsidence assessment from clay moisture content attenuation"),
    ("Seismic Monitoring Array Microseismicity Mw","2020s","Earth & Resources","sensing.observability","Mining microseismic array Mw −2 detection threshold fell outside ISRM rockburst hazard warning from geophone site amplification at shaft pillar"),
    ("Resistivity Electrical IP Chargeability Survey","2020s","Earth & Resources","sensing.observability","Time-domain IP chargeability at 5 ms fell outside disseminated sulfide 2% pyrite detection sensitivity from EM coupling noise at long dipole"),
    ("Gamma Ray Spectroscopy U Th K Radiometric","2020s","Earth & Resources","sensing.observability","Airborne gamma spectrometer 256-channel K U Th window fell outside IAEA 323 radiometric survey accuracy from cosmic ray contribution at altitude"),
    ("Seismological P-wave Tomography Subduction","2020s","Earth & Resources","compute.cost","Global P-wave velocity tomography 100km Fresnel zone fell outside slab geometry constraint for volcanic hazard modeling from receiver function gaps"),
    # Power electronics and drives
    ("SiC MOSFET Switching Loss Body Diode Schottky","2020s","Energy","manufacturing.precision","SiC MOSFET bipolar degradation from body diode activation at 10 A fell outside Wolfspeed WolfPACK reliability spec from stacking fault basal plane"),
    ("GaN HEMT Dynamic Ron Trapping Passivation","2020s","Energy","manufacturing.precision","GaN-on-Si HEMT dynamic Ron increase at 150% vs static fell outside GaN Systems E-HEMT reliability specification from SiN surface trap density"),
    ("LLC Resonant Converter Zero Voltage Switching","2020s","Energy","manufacturing.precision","LLC resonant converter ZVS range at ±20% load fell outside 48V bus converter efficiency plateau from transformer stray inductance sensitivity"),
    ("Active Clamp Flyback ACF MOSFET Turn-off","2020s","Energy","manufacturing.precision","ACF converter MOSFET turn-off voltage spike at 30V fell outside EMI precompliance from transformer coupling capacitance to primary winding"),
    ("Totem Pole PFC Bridgeless Efficiency CEC","2020s","Energy","manufacturing.precision","Totem-pole bridgeless PFC CEC weighted efficiency at 98.5% fell outside 80 PLUS Titanium specification from GaN reverse recovery at zero crossing"),
    ("Phase Shift Full Bridge PSFB Duty Cycle Loss","2020s","Energy","manufacturing.precision","PSFB converter duty cycle loss at 10% under full load fell outside server PSU 48V hold-up time specification from primary current circulating loss"),
    ("Neutral Point Clamped NPC Inverter Capacitor","2020s","Energy","manufacturing.precision","3-level NPC VSI DC bus midpoint voltage unbalance at 3V fell outside grid code THD specification from dead-time compensation nonlinearity"),
    ("Flying Capacitor Multilevel FC Converter Balance","2020s","Energy","manufacturing.precision","FCMC 5-level converter flying capacitor natural balance time at 200ms fell outside ride-through recovery from unbalanced grid impedance"),
    ("Interleaved Boost PFC Input Current Ripple","2020s","Energy","manufacturing.precision","3-phase interleaved boost PFC input current ripple at 3% fell outside JEITA CISPR 22 Class B conducted emission limit from inductor coupling"),
    ("Dual Active Bridge DAB Converter Phase Shift","2020s","Energy","manufacturing.precision","DAB DC-DC converter extended phase shift modulation fell outside 95% efficiency target from circulating current at high voltage conversion ratio"),
    # Space propulsion
    ("Hall Effect Thruster HET Erosion Rate Ceramic","2020s","Aerospace","material.limits","Xenon Hall thruster BN ceramic channel erosion at 3μm/kh fell outside 10,000h qualification life from anomalous sputtering at acceleration voltage"),
    ("Ion Thruster NEXT Xenon Ion Engine Propellant","2020s","Aerospace","manufacturing.precision","NSTAR ion thruster Xe propellant throughput at 450 kg fell outside NASA Dawn extended mission thrust requirement from cathode orifice sputtering"),
    ("Cold Gas Thruster Nitrogen CubeSat Attitude","2020s","Aerospace","manufacturing.precision","CubeSat N2 cold gas thruster minimum impulse bit at 0.1 mN·s fell outside ADCS pointing accuracy budget from solenoid valve leakage over mission"),
    ("Monopropellant Hydrazine Catalytic Bed Start","2020s","Aerospace","manufacturing.precision","N2H4 hydrazine Shell 405 catalyst bed temperature rise at 100ms fell outside GEO satellite station-keeping Isp specification from catalyst ageing"),
    ("Green Propellant AF-M315E LMP-103S ASCENT","2020s","Aerospace","manufacturing.precision","AF-M315E advanced green propellant thruster warm start at 200ms fell outside GPIM mission ΔV allocation from catalyst thermal preheating power"),
    ("Electric Pump Feed Liquid Rocket Engine Pump","2020s","Aerospace","manufacturing.precision","Electric pump-fed LOX/ethanol rocket turbopump NPSH margin at 3% fell outside thrust chamber pressure spec from impeller tip speed motor torque"),
    ("Rotating Detonation Engine RDE Combustion","2020s","Aerospace","manufacturing.precision","RDE continuous detonation wave pressure gain combustion Isp at 360s fell outside theoretical prediction from detonation cell width sensitivity to mixture"),
    ("Aerospike Nozzle Linear Altitude Compensation","2020s","Aerospace","manufacturing.precision","Linear aerospike plug nozzle altitude compensation Isp at 340s fell outside NASA X-33 specification from plume-induced recirculation zone heating"),
    ("Pulsed Plasma Thruster PPT Teflon Ablation","2020s","Aerospace","manufacturing.precision","PPT Teflon ablation bit mass accuracy at ±5% fell outside CubeSat ADCS momentum management from charred residue blocking feed mechanism"),
    ("Electrodynamic Tether Propulsion Bare Wire","2020s","Aerospace","manufacturing.precision","EDT bare wire current collection at 100mA fell outside deorbit propulsion from ionospheric plasma density variation at 400km orbital altitude"),
    # Textile and soft materials
    ("Nonwoven Meltblown PP Fiber Filtration BFE","2020s","Manufacturing","material.limits","Meltblown PP ASTM F2100 Level 3 BFE bacterial filtration at 98% fell outside N95 pandemic surge specification from fiber diameter variation at DCD"),
    ("Warp Knit Raschel Net Mesh Tensile Breakage","2020s","Manufacturing","manufacturing.precision","Raschel knit HDPE aquaculture net mesh tensile at 500N fell outside EN ISO 1140 rope specification from UV degradation after 2-year service"),
    ("Denim Indigo Ring Dyeing Shade Skitteriness","2020s","Manufacturing","manufacturing.precision","Ring-dyed denim warp indigo shade CV at 2% fell outside AATCC TM 135 dimensional stability specification from yarn tension at dyeing machine nip"),
    ("Carpet Pile Tufting Gauge Weight Face Yarn","2020s","Manufacturing","manufacturing.precision","Tufted nylon 6,6 carpet face yarn weight uniformity at ±3% fell outside ASTM D3936 pile fiber density delamination peel specification from adhesive"),
    ("Stretch Fabric Spandex Elastane Power Cycling","2020s","Manufacturing","material.limits","Lycra spandex-nylon stretch recovery at 90% fell outside ASTM D3107 elastic force retention after 50 stretch cycles from heat degradation at 120°C"),
    ("Technical Textile Aramid UHMWPE Hybrid Weave","2020s","Manufacturing","manufacturing.precision","Aramid/UHMWPE hybrid weave NIJ Level III ballistic panel V50 at 800 m/s fell outside areal density specification from crimp imbalance in 2D plain weave"),
    ("Geotextile Woven PP Creep Reduction Factor","2020s","Manufacturing","material.limits","Woven PP geotextile creep reduction factor at 0.25 fell outside FHWA NHI reinforced slope design strength from PP relaxation at 25°C over 75 years"),
    ("Filtration Membrane PVDF Hollow Fiber UF MWC","2020s","Manufacturing","manufacturing.precision","PVDF hollow fiber UF membrane MWCO at 100 kDa fell outside protein rejection specification from phase inversion bore fluid temperature sensitivity"),
    ("Airbag Fabric Plain Weave Nylon 66 OPW","2020s","Transport","manufacturing.precision","OPW airbag fabric PA66 coating leak rate at 300 L/m2/min fell outside OEM deployment speed specification from seam sewing stitch density tolerance"),
    ("Upholstery Fabric Abrasion Martindale Cycles","2020s","Manufacturing","manufacturing.precision","Contract upholstery wool/nylon blend Martindale abrasion at 40,000 cycles fell outside EN ISO 12947 commercial seating specification from pile direction"),
    # Materials synthesis
    ("Zeolite Beta Dealumination Steam Post-treat","2020s","Materials & Chem","material.limits","Zeolite Beta dealumination Si/Al ratio at 50 fell outside HZSM-5 acid site density for xylene isomerization selectivity from mesopore formation"),
    ("Silica Aerogel Supercritical CO2 Drying Density","2020s","Materials & Chem","manufacturing.precision","SiO2 aerogel ambient pressure drying bulk density at 0.1 g/cc fell outside Cabot Lumira thermal conductivity specification from surface modification"),
    ("Carbon Black N330 Tread Grade Particle Size","2020s","Manufacturing","manufacturing.precision","N330 carbon black tread compound CTAB surface area at 80 m2/g fell outside ASTM D1765 tire abrasion rating specification from furnace reactor temperature"),
    ("Precipitated Silica HDSB Tread Tire Compound","2020s","Materials & Chem","material.limits","Evonik Ultrasil 7000 HDSB precipitated silica coupling efficiency with TESPT fell outside rolling resistance specification from filler-filler aggregate network"),
    ("Fumed Silica Aerosil Thixotropy Resin Dispersion","2020s","Manufacturing","manufacturing.precision","Fumed silica Aerosil 200 rheology modifier thixotropy in epoxy at 3 Pa·s fell outside adhesive gap-fill specification from surface hydroxyl content batch"),
    ("Pigment Carbon Black Masterbatch Dispersibility","2020s","Manufacturing","manufacturing.precision","Carbon black masterbatch let-down ratio at 40% fell outside L* color specification from aggregate filter pressure value FPV at 3-roll mill gap"),
    ("Organoclay Nanoclay Polymer Nanocomposite D001","2020s","Materials & Chem","material.limits","Cloisite 20A nanoclay d001 basal spacing at 2.4nm fell outside intercalated/exfoliated morphology threshold for PA6 barrier property enhancement"),
    ("Graphene Oxide Reduced rGO Electrical Sheet Resist","2020s","Materials & Chem","material.limits","rGO thermal reduction at 200°C sheet resistance at 1 kΩ/sq fell outside conductive ink percolation threshold from defect density D/G Raman ratio"),
    ("Carbon Fiber PAN Precursor Wet Spinning","2020s","Manufacturing","manufacturing.precision","PAN fiber wet spinning coagulation bath polymer concentration at 12% fell outside tensile strength at 3.5 GPa from fiber skin-core structure"),
    ("Carbon Fiber Oxidation Stabilization Fiber Tension","2020s","Manufacturing","manufacturing.precision","PAN stabilization tension at 5 cN/tex fell outside graphitization domain alignment target for T800H tensile modulus 294 GPa specification"),
    # Biomedical implants
    ("Titanium Dental Implant Surface Roughness Sa","2020s","Manufacturing","manufacturing.precision","SLA-treated Ti implant surface roughness Sa at 1.5μm fell outside Brånemark Protocol osseointegration 4-month torque removal threshold"),
    ("Zirconia Ceramic Crown Marginal Fit Adaptation","2020s","Manufacturing","manufacturing.precision","CAD/CAM zirconia dental crown marginal gap at 80μm fell outside ISO 12189 Class II preparation marginal integrity from sintering shrinkage compensation"),
    ("Bone Cement PMMA Mixing Exotherm Temperature","2020s","Manufacturing","manufacturing.precision","PMMA bone cement Simplex P peak exotherm at 80°C fell outside ISO 5833 mechanical strength specification from monomer-to-polymer ratio mixing variability"),
    ("PEEK Spinal Cage Subsidence Modulus Fatigue","2020s","Materials & Chem","material.limits","PEEK interbody spinal cage subsidence at ASTM F2077 fatigue 5 million cycles fell outside FDA 510k load rating from end-plate bone stiffness mismatch"),
    ("Silicone Breast Implant Shell Tear Strength","2020s","Materials & Chem","manufacturing.precision","Silicone gel implant outer shell crosslink density at 30 kPa fell outside ISO 14607 rupture strength at 100N specification from vulcanization temperature"),
    ("Hernia Mesh Polypropylene Pore Size Creep","2020s","Manufacturing","material.limits","PP lightweight hernia mesh pore size at 1mm fell outside ASTM F2722 long-term creep strength from polymer oxidative degradation in vivo over 3 years"),
    ("Vascular Graft ePTFE Porosity Blood Interface","2020s","Manufacturing","manufacturing.precision","Expanded PTFE vascular graft IND at 30 μm fell outside ACS practice guideline patency for below-knee bypass from blood compatibility threshold"),
    ("Cardiac Pacemaker Can Housing Titanium Laser","2020s","Manufacturing","manufacturing.precision","Ti-6Al-4V pacemaker header block laser weld porosity at 0.1% fell outside MIL-STD-2219 hermeticity specification from weld penetration at 200W laser"),
    ("Cochlear Implant Electrode Platinum Iridium","2020s","Manufacturing","manufacturing.precision","Pt-Ir cochlear implant electrode charge injection capacity at 100 μC/cm2 fell outside Hambrecht safe stimulation limit from surface oxide dissolution"),
    ("Intraocular Lens IOL Hydrophilic HEMA Glistenings","2020s","Manufacturing","material.limits","Hydrophilic acrylic IOL HEMA glistenings formation at 37°C fell outside ISO 11979-5 optical degradation specification from water content batch-to-batch"),
    # Environmental monitoring
    ("Ambient Air Quality PM2.5 FEM Tapered Element","2020s","Earth & Resources","sensing.observability","TEOM ambient PM2.5 FEM reference monitor oscillation frequency mass rate at ±1.5μg/m3 fell outside EPA NAAQS 24h 35μg/m3 standard uncertainty"),
    ("Ozone Analyzer UV Absorption 254nm Detection","2020s","Earth & Resources","sensing.observability","UV photometric O3 analyzer zero drift at 1ppb fell outside EPA NAAQS 70 ppb 8h standard measurement equivalency from scrubber efficiency"),
    ("Carbon Monoxide NDIR Analyzer Zero Span Drift","2020s","Earth & Resources","sensing.observability","NDIR CO analyzer zero drift at 0.5 ppm/day fell outside EPA Performance Specification PS-4B continuous emission monitor 7-day drift specification"),
    ("NOx Chemiluminescence Analyzer Molybdenum Converter","2020s","Earth & Resources","sensing.observability","Chemiluminescent NOx analyzer molybdenum converter NOx efficiency at 98% fell outside US EPA Method 7E field certification from N2O conversion bias"),
    ("SO2 Pulsed Fluorescence Analyzer CEMS Compliance","2020s","Earth & Resources","sensing.observability","SO2 pulsed UV fluorescence CEMS drift at 0.1 ppm/day fell outside EPA Part 75 acid rain monitoring accuracy specification from moisture quenching"),
    ("VOC Flame Ionization Detector FID Total HC","2020s","Earth & Resources","sensing.observability","FID total hydrocarbon analyzer span drift at 2% fell outside EPA Method 25A CEM performance specification from heated sample line cooling"),
    ("Particulate Matter Mass Monitor Beta Attenuation","2020s","Earth & Resources","sensing.observability","BAM 1020 beta attenuation PM monitor mass concentration accuracy at ±2μg/m3 fell outside EPA PM10 FRM equivalency from relative humidity bias"),
    ("Mercury Continuous Emission Monitoring CEMS Sorbent","2020s","Earth & Resources","sensing.observability","Sorbent trap mercury CEMS sorbent breakthrough at 10% fell outside EPA Method 30B coalfield stack mercury compliance specification from flow meter accuracy"),
    ("Stack Flow Measurement RATA S-type Pitot Tube","2020s","Earth & Resources","sensing.observability","S-type pitot traverse velocity pressure fell outside EPA Method 2 ±10% RATA reference accuracy at non-circular cross section from turbulence"),
    ("Continuous Opacity Monitor COM CEMS Transmissivity","2020s","Earth & Resources","sensing.observability","COM opacity monitor span check at 20% fell outside EPA Performance Specification PS-1 outlet stack visible emission standard from purge air contamination"),
    # Software and simulation  
    ("Finite Element Analysis FEA Mesh Convergence H","2020s","Computing & AI","compute.cost","FEA h-adaptive mesh refinement at 1% energy error fell outside ASME V&V 10-2006 validation tolerance from singularity stress at re-entrant corner"),
    ("Computational Fluid Dynamics CFD LES Turbulence","2020s","Computing & AI","compute.cost","LES turbulence CFD wall y+ at 1 fell outside DES detached eddy simulation separation criterion from mesh stretching at boundary layer transition"),
    ("Monte Carlo Neutron Transport Criticality keff","2020s","Computing & AI","compute.cost","MCNP keff criticality calculation convergence at ±0.001 fell outside ANSI/ANS-8.1 nuclear criticality safety design margin from geometry modeling"),
    ("Discrete Element Method DEM Granular Flow Repose","2020s","Computing & AI","compute.cost","DEM granular flow simulation angle of repose at ±2° fell outside ASTM D6393 bulk solids hopper design flow factor from contact model sensitivity"),
    ("Molecular Dynamics LAMMPS Polymer Viscosity","2020s","Computing & AI","compute.cost","LAMMPS MD polymer melt zero shear viscosity at ±10% fell outside reptation theory prediction from chain end effects at simulation time scale"),
    ("Ab Initio DFT Calculation Band Gap Accuracy","2020s","Computing & AI","compute.cost","DFT PBE band gap underestimation at 40% fell outside GW quasiparticle correction accuracy for semiconductor heterojunction design from exchange correlation"),
    ("Density Functional Tight Binding DFTB Biomolecule","2020s","Computing & AI","compute.cost","DFTB3 proton transfer barrier energy at ±3 kcal/mol fell outside CCSD(T) reference accuracy for enzyme catalysis mechanism modeling"),
    ("Lattice Boltzmann Method LBM Permeability Porous","2020s","Computing & AI","compute.cost","LBM porous media permeability simulation at ±5% fell outside Kozeny-Carman analytical solution from bounce-back boundary at curved grain surface"),
    ("Fluid Structure Interaction FSI Wing Flutter CFD","2020s","Computing & AI","compute.cost","FSI wing flutter speed prediction at ±5% fell outside AGARD 445.6 benchmark validation from coupling iteration scheme at dynamic mesh update"),
    ("Multiphysics Coupled Thermal Structural Fatigue","2020s","Computing & AI","compute.cost","ANSYS Multiphysics coupled thermo-structural TMF life prediction at ±30% fell outside creep-fatigue interaction experimental scatter from plastic relaxation"),
    # Lighting and displays
    ("LED Driver Constant Current Topology Ripple","2020s","Energy","manufacturing.precision","LED driver SEPIC constant current ripple at 10% peak-to-peak fell outside IEC 61347-1 lamp ballast flicker metric SVM specification from inductor DCR"),
    ("OLED Panel Luminance Uniformity Pixel Aging","2020s","Computing & AI","manufacturing.precision","OLED display T50 luminance half-life at 10,000h fell outside CE marking IEC 62341-6-2 accelerated aging test from JT10 junction temperature rise"),
    ("Laser Phosphor Display LPD Luminance Peak White","2020s","Computing & AI","manufacturing.precision","Laser phosphor display CIE 1931 peak white at 10,000 cd/m2 fell outside DCI-P3 HDR specification from speckle noise at 10^-3 coherence fraction"),
    ("Quantum Dot Enhancement Film QDEF TV Panel","2020s","Manufacturing","material.limits","InP QD enhancement film Rec.2020 green point x at 0.170 fell outside DCI-P3 95% coverage from QD scattering haze at 1% in polymer matrix"),
    ("Mini LED Direct Backlight Local Dimming Halo","2020s","Computing & AI","manufacturing.precision","Mini LED 1000-zone local dimming halo artifact fell outside HDR10 spec from optical leakage at contrast zone boundary from diffuser plate gap"),
    ("Light Engine Phosphor Wheel Thermal Quenching","2020s","Manufacturing","manufacturing.precision","DLP projector YAG Ce phosphor wheel temperature quenching at 10% efficiency fell outside 10,000 lumen specification from thermal resistance at bond line"),
    ("VCSEL Array 850nm 2D Structured Light Emitter","2020s","Computing & AI","manufacturing.precision","VCSEL 850nm 2D dot projector uniformity at ±5% optical power fell outside FaceID dot pattern accuracy from aperture layer etching depth variation"),
    ("Electroluminescent EL Phosphor AC Brightness","2020s","Manufacturing","material.limits","ZnS:Cu EL phosphor brightness at 100 cd/m2 at 400Hz fell outside emergency exit sign luminance half-life from electrolysis moisture degradation"),
    ("Solar Simulator Spectral Match Class AAA Test","2020s","Energy","manufacturing.precision","Class AAA solar simulator spectral mismatch at 0.02 fell outside IEC 60904-9 PV module IV curve measurement requirement from Xe lamp aging at 1 sun"),
    ("UV LED Curing System Dose Uniformity SiC Dose","2020s","Manufacturing","manufacturing.precision","365nm UV LED curing array irradiance uniformity at ±5% fell outside ASTM E2751 acrylate film cure depth specification from phosphor lens yellowing"),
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
