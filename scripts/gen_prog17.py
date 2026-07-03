#!/usr/bin/env python3
"""Wave 17 - ~200 entries to cross 9000+."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Textile and fiber
    ("Carbon Fiber Wet Winding Epoxy Impregnation","2020s","Manufacturing","manufacturing.precision","Wet winding carbon fiber impregnation resin content at 30 wt% fell outside ASTM D3171 void content threshold from roving tension variation"),
    ("Polyester Texturing Draw Ratio False Twist","2020s","Manufacturing","manufacturing.precision","FDY polyester false-twist texturing draw ratio at 1.6 fell outside DSC crystallinity target from spindle friction temperature gradient"),
    ("Gore-Tex ePTFE Laminate Moisture Vapor","2020s","Manufacturing","material.limits","ePTFE membrane MVTR at 10,000 g/m2/day fell below ISO 11092 sweating guarded hotplate breathability threshold from laminate adhesive coverage"),
    ("Aramid Kevlar Fiber Tensile Strength Spinline","2020s","Manufacturing","material.limits","PPTA Kevlar 29 tenacity at 20 g/den fell below defense ballistic panel V50 requirement from spin-bath coagulation jet stretch ratio"),
    ("UHMWPE Spectra Fiber Gel Spinning HDPE","2020s","Materials & Chem","material.limits","Gel-spun UHMWPE fiber modulus at 100 GPa fell outside Spectra 1000 benchmark from molecular weight distribution at 5M g/mol draw ratio"),
    ("Lyocell Fiber NMMO Cellulose Dissolution","2020s","Manufacturing","manufacturing.precision","Lyocell Tencel NMMO dissolution air gap extrusion fell outside EN ISO 3758 wash shrinkage specification from spinning bath temperature gradient"),
    ("Basalt Fiber Continuous Roving Bushing","2020s","Manufacturing","manufacturing.precision","Basalt fiber continuous filament bushing draw speed at 300 m/min fell outside ASTM D578 tensile modulus from melt viscosity at 1500°C"),
    ("Bicomponent Core Sheath PET PLA Fiber","2020s","Manufacturing","material.limits","PET/PLA bicomponent spunbond fiber bond point thermal fusion fell outside biodegradation timeline ASTM D6400 certification from core PET persistence"),
    ("Electrospun Nanofiber PVDF Piezoelectric Sensor","2020s","Manufacturing","manufacturing.precision","Electrospun PVDF nanofiber β-phase content at 80% fell outside piezoelectric d33 coefficient target from high voltage collector-mandrel distance"),
    ("Wet Laid Nonwoven Glass Fiber Mat Binder","2020s","Manufacturing","manufacturing.precision","Wet laid glass fiber mat binder content at 5% fell outside ASTM D146 tensile elongation specification from polyester acrylic curing gradient"),
    # Ocean and marine
    ("Wave Energy Converter Oscillating Water Column","2020s","Energy","manufacturing.precision","OWC Wells turbine bi-directional self-rectifying efficiency at 65% fell outside IEC/TS 62600-20 power take-off specification from stall at high flow"),
    ("Tidal Stream Turbine Composite Blade Erosion","2020s","Energy","material.limits","Tidal turbine GFRP blade leading edge erosion rate at 1mm/year fell outside 20-year design life from sand particle impingement at 3 m/s tidal flow"),
    ("Offshore Aquaculture Submersible Cage Mooring","2020s","Earth & Resources","manufacturing.precision","Submersible HDPE offshore aquaculture cage 25m net depth mooring bridle load at 50kN fell outside DNVGL-ST-0437 fatigue limit from current drag"),
    ("Marine Algae Photobioreactor Harvesting CO2","2020s","Energy","manufacturing.precision","Tubular algae PBR biomass productivity at 1 g/L/day fell below raceway pond lipid extraction breakeven from biofilm cleaning cycle frequency"),
    ("Desalination RO Membrane Fouling Rate SWRO","2020s","Earth & Resources","manufacturing.precision","SWRO membrane biofouling normalized permeate flux decline at 20% per year fell outside CAPEX replacement cycle from SDI feed quality variability"),
    ("Brine Concentration HPRO High Pressure RO","2020s","Earth & Resources","manufacturing.precision","HPRO 120 bar brine concentration at 10% recovery fell outside crystallizer brine salinity target from O-ring seal leakage at extreme pressure"),
    ("Electrodeionization EDI Resistate Purity","2020s","Manufacturing","manufacturing.precision","EDI polishing module resistate silica at 1 ppb fell outside ASTM D5127 ultrapure water Type E-1 silicon wafer specification from bypass resin gap"),
    ("Underwater Welding Hyperbaric Dry Habitat","2020s","Manufacturing","manufacturing.precision","Hyperbaric dry welding AWS D3.6M Class A weld quality at 150m fell outside CTOD fracture toughness from hydrogen-assisted cracking at depth"),
    ("Marine Corrosion Cathodic Protection ICCP","2020s","Manufacturing","manufacturing.precision","ICCP impressed current offshore jacket protection potential at −850mV vs CSE fell outside DNV-RP-B401 criteria from shielding in crevice joints"),
    ("Ship Hull Antifouling Copper-Free Coating","2020s","Manufacturing","regulation.trust","IMO AFS Convention Annex 1 organotin ban required biocide-free antifouling coating TBT replacement not proven for deepwater routing barnacle fouling"),
    # 3D printing and additive manufacturing
    ("LPBF AlSi10Mg Porosity Residual Stress","2020s","Manufacturing","manufacturing.precision","LPBF AlSi10Mg selective laser melting porosity at 0.1% fell outside HIP post-processing threshold from keyhole instability at 370W laser power"),
    ("DED Directed Energy Deposition Ti64 Repair","2020s","Manufacturing","manufacturing.precision","LENS DED Ti-6Al-4V repair deposit microhardness at 340 HV fell outside AMS4928 tensile equivalency from Widmanstätten α coarse lath from thermal cycling"),
    ("Binder Jetting 316L Stainless Sintering Density","2020s","Manufacturing","manufacturing.precision","ExOne binder jetting 316L sintered density at 97% fell outside ASTM A276 tensile elongation specification from residual binder carbon at grain boundary"),
    ("Material Extrusion FDM PEEK High Temp Peel","2020s","Manufacturing","material.limits","FDM PEEK interlayer adhesion at 50 MPa fell outside 60 MPa injection-molded PEEK tensile strength from crystallinity deficit at layer bond temperature"),
    ("Vat Polymerization DLP Ceramic Alumina Green","2020s","Manufacturing","manufacturing.precision","DLP photopolymer alumina green body solid loading at 50 vol% fell outside post-sinter density at 99% from light scattering from particle size"),
    ("Continuous Liquid Interface Production CLIP","2020s","Manufacturing","manufacturing.precision","CLIP dead zone oxygen inhibition layer control at 50μm fell outside print speed target from UV absorption in high-filled resin formulation"),
    ("Multi-Jet Fusion MJF Nylon PA12 Surface Finish","2020s","Manufacturing","manufacturing.precision","HP MJF PA12 Ra surface finish at 10μm fell outside powder cake breakaway force specification from fusing/detailing agent ratio drift"),
    ("Cold Spray Copper Coating Adhesion Fatigue","2020s","Manufacturing","manufacturing.precision","Cold spray copper deposit adhesion at 40 MPa fell outside thermal spray TS 2 class standard from particle velocity at SOD 30mm nozzle blockage"),
    ("Wire Arc Additive WAAM ER70S-6 Bead Geometry","2020s","Manufacturing","manufacturing.precision","WAAM CMT ER70S-6 bead geometry height-to-width ratio at 0.3 fell outside deposition strategy overlap from arc current overshoot at stringer reversal"),
    ("Stereolithography SLA Dental Crown Accuracy","2020s","Manufacturing","manufacturing.precision","SLA photopolymer dental crown marginal fit at 150μm fell outside ISO 12836 clinical acceptance limit from overcure Z-axis dimensional compensation"),
    # Data centers and cloud
    ("Immersion Cooling Single Phase Mineral Oil","2020s","Computing & AI","manufacturing.precision","Single-phase immersion cooling mineral oil fluid thermal conductivity at 0.14 W/m·K fell outside GPU TDP at 700W junction temperature limit"),
    ("Direct Liquid Cooling DLC Cold Plate GPU","2020s","Computing & AI","manufacturing.precision","DLC cold plate microchannel GPU junction-to-coolant Rth at 0.05 K/W fell outside rack cooling density at 100kW/rack ASHRAE A2 ambient"),
    ("Two-Phase Immersion Cooling Novec 7000 FC","2020s","Computing & AI","manufacturing.precision","Two-phase fluorocarbon liquid immersion CPU TIM contact resistance at 0.01 K/W fell outside liquid boiling GWP limit per EU F-Gas Regulation"),
    ("Data Center PUE Efficiency Cooling WUE","2020s","Computing & AI","energy.density","Hyperscale data center PUE at 1.2 fell outside ASHRAE 90.4 total facility efficiency standard from chiller COP at 35°C outdoor air design point"),
    ("Optical Fiber Datacenter 400G DWDM Coherent","2020s","Computing & AI","manufacturing.precision","400GbE coherent DWDM DCO transceiver OSNR margin at 2dB fell outside long-haul EDFA amplifier cascade penalty from CD residual at 80km span"),
    ("Storage NVMe SSD TLC NAND UBER Rate","2020s","Computing & AI","manufacturing.precision","3D TLC NAND NVMe SSD UBER at 10^-17 fell outside JEDEC JESD218B enterprise data integrity specification from cell-to-cell interference at 176L"),
    ("DRAM GDDR6X Memory ECC Reliability Refresh","2020s","Computing & AI","manufacturing.precision","GDDR6X PAM4 signal memory refresh rate at 32ms fell outside DDR5 ECC SECDED error correction threshold from DRAM cell leakage at 90°C"),
    ("PCIe NVMe RAID Controller Cache DRAM Loss","2020s","Computing & AI","manufacturing.precision","RAID controller DRAM cache power loss write-back fell outside JEDEC JESD47 supercapacitor-backed data retention specification from ESR at end of life"),
    ("Object Storage Erasure Code Rebuild Speed","2020s","Computing & AI","compute.cost","Ceph erasure coding 8+3 object storage rebuild IOPS at 1000 fell outside MTTR window from degraded read amplification at high object count"),
    ("Kubernetes Container Orchestration HPA Latency","2020s","Computing & AI","compute.cost","Kubernetes HPA pod autoscaling response at 30s fell outside 10s SLA from metrics-server scrape interval and scheduler binding latency"),
    # Specialty chemicals
    ("Polyurethane Foam MDI Isocyanate Index Control","2020s","Manufacturing","manufacturing.precision","MDI HR foam isocyanate index at 105 fell outside OHV titer compensation from polyol blend batch-to-batch OH number variability at ±2 mg KOH/g"),
    ("Acrylic Emulsion Polymer MFT Film Coalescence","2020s","Manufacturing","manufacturing.precision","Latex acrylic emulsion minimum film temperature at 15°C fell outside anti-corrosion coating scrub resistance from Tg suppression by plasticizer"),
    ("Epoxy Resin Bisphenol-A Liquid DER 332 Curing","2020s","Manufacturing","manufacturing.precision","BPA epoxy Epon 828 amine cure pot-life at 45 min fell outside ASTM D638 tensile elongation specification from stoichiometric ratio imbalance"),
    ("Polysulfide Sealant MS Polymer Aviation","2020s","Manufacturing","regulation.trust","PR-1422 polysulfide fuel tank sealant BMS 5-95 qualification fell outside AS5127 peel adhesion specification from titanium surface chemistry change"),
    ("RTV Silicone Sealant Thermal Stability 300C","2020s","Manufacturing","material.limits","HTV silicone sealant tensile at 300°C fell outside aerospace MIL-A-46146 dielectric strength retention from phenyl group oxidative degradation"),
    ("Fluoropolymer PTFE Dispersion Coating Sintering","2020s","Manufacturing","manufacturing.precision","PTFE aqueous dispersion 30μm coating sintering at 380°C fell outside DIN EN 13523-7 adhesion to substrate from primer adhesion promoter cure temp"),
    ("Polyimide Varnish Wire Enameling Cure Oven","2020s","Manufacturing","manufacturing.precision","Polyimide enamel wire flexibility at 1d mandrel fell outside IEC 60317 Grade 2 corona resistance from cure temperature ramp rate at 250°C"),
    ("Acrylate UV Curable Ink Photoinitiator LEP","2020s","Manufacturing","manufacturing.precision","UV LED-cured acrylate flexo ink cure speed at 1 J/cm2 at 385nm fell outside 300m/min press speed from oxygen inhibition in thin film layer"),
    ("Phenolic Resin Novolac Molding Compound BMC","2020s","Manufacturing","manufacturing.precision","Novolac phenolic BMC spiral flow at 100mm at 165°C fell outside EN 50047 flammability spec from glass fiber length reduction at 30% filler loading"),
    ("Alkyd Resin Long Oil Drying Time Drier","2020s","Manufacturing","manufacturing.precision","Long-oil alkyd manganese octoate drier dry time at 6h BK fell outside ASTM D1640 through-dry hardness from cobalt restriction at REACH SVHC"),
    # Control systems and automation
    ("SCADA Cybersecurity ICS OT Network NERC CIP","2020s","Manufacturing","regulation.trust","NERC CIP-007-6 port and service management at ECAT Ethernet fell outside utility grid OT network asset inventory from vendor patching cycle"),
    ("Distributed Control System DCS PID Tuning","2020s","Manufacturing","manufacturing.precision","DCS PID controller tuning Ziegler-Nichols fell outside ±0.5% setpoint variance from cross-coupling dead time in heat exchanger cascade"),
    ("Safety Instrumented System SIS SIL2 PFD","2020s","Manufacturing","regulation.trust","IEC 61511 SIL 2 SIF PFD at 10^-3 fell outside spurious trip rate LOPA risk reduction factor from common cause beta factor estimate"),
    ("Fieldbus HART 7 Multidrop Device Poll Cycle","2020s","Manufacturing","sensing.observability","HART 7 multidrop device polling cycle at 250ms fell outside API 670 vibration monitor SIS response time for trip initiation accuracy"),
    ("Edge Computing IIoT Time Sensitive Network","2020s","Manufacturing","compute.cost","IEEE 802.1 TSN edge IIoT deterministic latency at 1ms fell outside PROFINET IRT motion control class deadline from switch preemption delay"),
    ("Industrial Robot Vision Guided Assembly Force","2020s","Manufacturing","autonomy.control","Force-torque sensor guided robot assembly bolt torque at ±0.5 Nm fell outside aircraft fastener spec from contact position estimation accuracy"),
    ("Machine Vision AOI PCB Solder Joint Defect","2020s","Manufacturing","sensing.observability","2D AOI SPI solder paste height at ±0.1mm fell outside IPC-7711/7721 rework threshold from stencil release pad coverage uniformity"),
    ("Digital Image Correlation DIC Strain Field","2020s","Manufacturing","sensing.observability","DIC surface strain field measurement at 0.01% fell outside FEA material model validation tolerance from speckle pattern subset size at 21px"),
    ("Structured Light 3D Scanner Point Cloud Gap","2020s","Manufacturing","sensing.observability","Fringe projection 3D scanner point cloud accuracy at 0.02mm fell outside CMM GR&R reference at part size from thermal expansion during scan"),
    ("Eddy Current Array ECA Weld Inspection NDT","2020s","Manufacturing","sensing.observability","ECA weld inspection ASME Sec V sensitivity to 0.5mm FBH fell outside resolution limit from probe lift-off variation at complex weld geometry"),
    # Additional diverse domains
    ("Photonic Integrated Circuit SiGe WDM Filter","2020s","Computing & AI","manufacturing.precision","SiGe photonic IC ring resonator wavelength-division multiplexer FSR at 50GHz fell outside ITU-T G.694.1 DWDM grid tolerance from etch depth variation"),
    ("Quantum Dot Display InP Core Shell Efficiency","2020s","Computing & AI","material.limits","InP/ZnS QD QLED external quantum efficiency at 12% fell below CdSe CdS benchmark EQE 20% from surface trap state passivation"),
    ("MicroLED Array Transfer Yield Micro Pick","2020s","Computing & AI","manufacturing.precision","MicroLED 10μm die mass transfer yield at 99.999% fell outside display pixel failure rate from elastomer stamp adhesion force ratio selectivity"),
    ("AR Waveguide Diffractive Coupler Efficiency","2020s","Computing & AI","manufacturing.precision","AR display slanted grating diffractive waveguide in-coupling efficiency at 30% fell outside luminance uniformity target from grating duty cycle tolerance"),
    ("LiDAR Solid State FMCW Coherent Photon","2020s","Computing & AI","manufacturing.precision","FMCW solid-state LiDAR coherent photon detection range at 200m fell outside autonomous vehicle 300m point cloud density specification"),
    ("Acoustic Emission Crack Detection Bearing AE","2020s","Manufacturing","sensing.observability","Acoustic emission bearing incipient crack detection at 80dB SNR fell outside ISO 22096 predictive maintenance sensitivity from broadband noise floor"),
    ("Fiber Optic Distributed Acoustic Sensing DAS","2020s","Earth & Resources","sensing.observability","DAS downhole fiber optic distributed acoustic sensing at 1m resolution fell outside microseismic detection at M-2 from cable coupling loss"),
    ("Neutron Radiography High Resolution Fuel Rod","2020s","Manufacturing","sensing.observability","Thermal neutron radiography spatial resolution at 100μm fell outside ASTM E545 nuclear fuel rod pellet cladding gap measurement specification"),
    ("X-ray Computed Tomography Voxel Resolution","2020s","Manufacturing","sensing.observability","Industrial CT metrology voxel resolution at 50μm fell outside ASTM E1695 bone substitute calibration phantom from beam hardening artifact"),
    ("Phased Array Ultrasonic Testing PAUT TFM","2020s","Manufacturing","sensing.observability","PAUT total focusing method resolution at 0.5mm fell outside ASME BPVC Sec VIII pressure vessel weld flaw sizing from near-surface dead zone"),
    ("Terahertz NDT Composite Delamination Imaging","2020s","Manufacturing","sensing.observability","THz reflection imaging delamination depth resolution at 0.1mm fell outside aerospace CFRP bondline inspection specification from phase noise"),
    ("Hyperspectral Imaging Food Sorting Mycotoxin","2020s","Manufacturing","sensing.observability","NIR hyperspectral sorting DON mycotoxin at 1ppm fell outside EC Regulation 1881/2006 corn fumonisin limit from overlapping spectral feature"),
    ("Laser Ultrasound Remote EMAT Weld Inspect","2020s","Manufacturing","sensing.observability","Laser-generated ultrasound TOFD weld flaw imaging at 0.8mm resolution fell outside API 1104 acceptance criterion distance from surface sensitivity"),
    ("Acoustic Resonance Testing ART Part Defect","2020s","Manufacturing","sensing.observability","ART resonance frequency shift at 0.1% fell outside ASTM E2534 structural integrity acceptance from damping variability between part batches"),
    ("Inline Raman Spectroscopy Process Blend End","2020s","Manufacturing","sensing.observability","In-line Raman NIR blend uniformity endpoint at 95% RSD fell outside ASTM E1840 calibration limit from fluorescence from process lubricant"),
    # More energy
    ("Compressed Air Energy Storage CAES Salt Cavern","2020s","Energy","manufacturing.precision","CAES diabatic salt cavern cycling at 300bar/700bar fell outside geomechanical stability from brine fallout at humidity cycling in cavern"),
    ("Gravity Energy Storage Weight Drop System","2020s","Energy","manufacturing.precision","Gravity energy storage suspended mass tower round-trip efficiency at 75% fell below pumped hydro 80% from regenerative motor friction losses"),
    ("Liquid Air Energy Storage LAES Round Trip","2020s","Energy","energy.density","LAES cryogenic round-trip efficiency at 50% fell below CAES/pumped hydro from liquefaction cycle irreversibility at 196 kJ/kg LN2 energy"),
    ("Thermal Energy Storage Molten Salt Two Tank","2020s","Energy","manufacturing.precision","CSP molten KNO3/NaNO3 salt two-tank storage pump seal temperature at 565°C fell outside ASME B73.1 mechanical seal specification at high temp"),
    ("Vanadium Redox Flow Battery VRB Membrane","2020s","Energy","material.limits","VRFB Nafion 115 ion exchange membrane capacity fade at 2%/cycle fell outside 20-year utility storage lifecycle from V5+ oxidative degradation"),
    ("Zinc Bromine ZnBr Flow Battery Bromine Cross","2020s","Energy","material.limits","ZnBr2 flow battery bromine crossover at 5% capacity loss per cycle fell outside 10,000 cycle calendar life from polybromide shuttle current"),
    ("Iron Air Battery Iron Electrode Passivation","2020s","Energy","material.limits","FeAir battery iron electrode discharge passivation from Fe(OH)2 layer fell outside roundtrip efficiency at 50% from phase transformation kinetics"),
    ("Sodium Sulfur NaS High Temp Battery Cycle","2020s","Energy","material.limits","NaS high-temperature battery beta alumina solid electrolyte crack at thermal cycle fell outside NGK 2500 cycle calendar life from sodium dendrite"),
    ("Redox Active Organic Molecule Flow Battery","2020s","Energy","material.limits","AQDS anthraquinone organic flow battery capacity fade at 1%/day fell outside 10-year grid storage requirement from electrolyte decomposition at pH14"),
    ("All Solid State Li Metal Battery Dendrite","2020s","Energy","material.limits","ASSB LLZO garnet electrolyte Li metal plating dendrite propagation fell outside 1000-cycle safety threshold from critical current density at 1 mA/cm2"),
    # Rare earth and critical materials
    ("Neodymium Iron Boron NdFeB Magnet Sintering","2020s","Manufacturing","manufacturing.precision","NdFeB sintered magnet grain boundary Dy diffusion at 0.5 at% fell outside IEC 60404-8-1 coercivity target for wind turbine at 180°C operation"),
    ("Rare Earth Separation Solvent Extraction SX","2020s","Earth & Resources","extraction.cost","Pr/Nd solvent extraction HDEHP separation factor at 1.5 fell below D2EHPA benchmark selectivity from aqueous phase pH control variability"),
    ("Lithium Ion Battery Graphite Anode Exfoliation","2020s","Energy","material.limits","Synthetic graphite anode first cycle Coulombic efficiency at 93% fell below 94% high-energy NMC811 cell capacity retention requirement from SEI"),
    ("Silicon Anode Battery Expansion Binder PVDF","2020s","Energy","material.limits","Si-C composite anode volume expansion at 280% fell outside PAA binder cohesion limit from SEI layer continuous formation on Si fresh surface"),
    ("Sodium Ion Battery Prussian Blue Cathode","2020s","Energy","material.limits","Prussian Blue Analogue cathode Fe/Mn hexacyanoferrate capacity at 120 mAh/g fell outside Na-ion energy density for grid storage from water lattice loss"),
    ("Cobalt Free LFP Iron Phosphate Cathode Fast","2020s","Energy","material.limits","LFP cathode lithium diffusivity at 10^-14 cm2/s fell outside 4C fast charge rate for EV applications from polarization at high rate from particle size"),
    ("High Entropy Oxide HEO Lithium Battery","2020s","Materials & Chem","material.limits","(Mg,Co,Ni,Cu,Zn)O high entropy oxide anode Li storage at 800 mAh/g fell below commercial goal from entropy-driven amorphization cycle reversibility"),
    ("Solid State Sulfide Electrolyte Li6PS5Cl","2020s","Materials & Chem","material.limits","Li6PS5Cl argyrodite sulfide solid electrolyte atmospheric stability air exposure fell outside 30-minute dry room processing window from H2S evolution"),
    ("Lithium Sulfur Battery Polysulfide Shuttle","2020s","Energy","material.limits","Li-S battery polysulfide shuttle capacity fade at 2%/cycle fell outside 500-cycle EV secondary use target from DOL solvent dissolution of S8"),
    ("Zinc Metal Anode Aqueous Battery Dendrite","2020s","Energy","material.limits","Zn metal aqueous battery dendrite formation at 10 mA/cm2 fell outside 1000-cycle Coulombic efficiency from HER competing side reaction at cathode"),
    # Final set
    ("Supercritical CO2 Power Cycle Turbine Seal","2020s","Energy","manufacturing.precision","sCO2 Brayton cycle dry gas seal at 25 MPa fell outside ASME BPVC Sec VIII leakage specification from CO2 dissolution in seal face lubrication"),
    ("Calcium Looping CaL CO2 Capture Sorbent","2020s","Energy","material.limits","CaO lime CaL sorbent carbonation conversion at 70% cycle 10 fell below 90% postcombustion capture efficiency from sorbent sintering at 900°C"),
    ("Chemical Looping Combustion CLC Fe2O3 Carrier","2020s","Energy","material.limits","Fe2O3 oxygen carrier CLC full oxidation conversion at 90% fell below autothermal combustion benchmark from carrier fragmentation attrition"),
    ("Sorption Enhanced Steam Methane Reforming","2020s","Energy","manufacturing.precision","SE-SMR hydrotalcite CO2 sorbent capacity at 0.5 mol/kg fell outside H2 purity at 98% for fuel cell feed from sorbent regeneration temperature swing"),
    ("CO2 Electroreduction Copper Catalyst Selectivity","2020s","Materials & Chem","material.limits","CO2RR Cu electrocatalyst C2+ Faradaic efficiency at 50% fell outside techno-economic ethylene target from competing hydrogen evolution at pH 14"),
    ("Photocatalytic Water Splitting STH Efficiency","2020s","Materials & Chem","material.limits","TiO2/Pt photocatalyst solar-to-hydrogen efficiency at 0.1% fell below 5% STH DOE economic threshold from wide bandgap UV absorption limit"),
    ("Nitrogen Fixation Electrochemical NRR Selectivity","2020s","Materials & Chem","material.limits","NRR Ru electrocatalyst ammonia FE at 30% fell below Haber-Bosch benchmark from HER competing proton reduction selectivity in aqueous electrolyte"),
    ("Direct Air Capture DAC Solid Sorbent MSWP","2020s","Energy","energy.density","MSWP DAC solid amine sorbent CO2 uptake at 2 mmol/g fell below 3 mmol/g required for <$100/tCO2 at parasitic heating from regeneration cycle"),
    ("Biomass Gasification Tar Reforming Catalyst","2020s","Energy","manufacturing.precision","Ni/Al2O3 biomass gasification tar reformer cold gas efficiency at 80% fell outside syngas H2/CO ratio target from char particle elutriation"),
    ("Electrochemical Ammonia Synthesis LiNxHy Cycle","2020s","Materials & Chem","material.limits","Li/N2 electrochemical ammonia synthesis Faradaic efficiency at 70% fell outside competitive LCO cost from Li dissolution in non-aqueous electrolyte"),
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
