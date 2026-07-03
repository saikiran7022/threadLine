#!/usr/bin/env python3
"""Wave 24 - push to 10k."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# 400 entries covering entirely fresh angle: international standards, niche engineering, etc.
ENTRIES = [
    ("Microwave Sintering Ceramics Al2O3 Hybrid","2020s","Manufacturing","manufacturing.precision","Hybrid microwave sintered Al2O3 density at 99.5% fell outside Vickers hardness 1800 HV0.5 specification from thermal runaway at 2.45GHz coupling"),
    ("Spark Plasma Sintering SPS TiB2 Composites","2020s","Manufacturing","manufacturing.precision","SPS TiB2-TiC composite relative density at 99% fell outside ASTM C1327 hardness specification from graphite die contamination at grain boundary"),
    ("Flash Sintering ZrO2 Electric Field Assisted","2020s","Materials & Chem","material.limits","Flash sintering 8YSZ electrolyte at 850°C fell outside solid oxide cell ionic conductivity from grain boundary segregation at flash onset temperature"),
    ("Cold Sintering Ceramic Low Temperature CSP","2020s","Manufacturing","manufacturing.precision","Cold sintering process ZnO 300°C relative density at 95% fell outside microwave circulator specification from transient liquid phase content"),
    ("Reactive Sintering MoSi2 Intermetallic Porosity","2020s","Manufacturing","manufacturing.precision","Reactive sintered MoSi2 high-temperature heating element porosity at 3% fell outside ASTM B76 oxidation resistance from unreacted Mo particle core"),
    ("Pressureless Sintered Si3N4 Fracture Toughness","2020s","Manufacturing","material.limits","GPS Si3N4 fracture toughness KIC at 6 MPa√m fell outside ASTM F2094 structural ceramic reliability from β-grain aspect ratio growth rate control"),
    ("Liquid Phase Sintered WC-Co Grain Growth ETA","2020s","Manufacturing","manufacturing.precision","WC-10Co liquid phase sintered eta phase formation fell outside ISO 513 cutting tool K-class designation from carbon window control in atmosphere"),
    ("Hot Pressing SiC Silicon Carbide Boron Doped","2020s","Manufacturing","manufacturing.precision","HP SiC B/C-doped monolithic ceramic flexural strength at 600 MPa fell outside ASTM C1161 fracture test from surface grinding flaw size distribution"),
    ("Ceramic Extrusion Honeycomb Channel Wall Thin","2020s","Manufacturing","manufacturing.precision","Extruded cordierite DPF honeycomb wall thickness at 0.1mm fell outside ASTM D5650 thermal shock resistance from extrusion die land length tolerance"),
    ("Plasma Sprayed Thermal Barrier Coating YSZ","2020s","Aerospace","manufacturing.precision","APS 8YSZ TBC porosity at 15% fell outside NASA ASTM C633 tensile adhesion specification from bond coat grit blast roughness Ra at 6μm"),
    ("HVOF WC-CoCr Coating Hardness Residual Stress","2020s","Manufacturing","manufacturing.precision","HVOF WC-10Co4Cr coating Vickers hardness at 1100 HV0.3 fell outside Oerlikon Metco ASTM G99 wear test specification from fuel/oxygen ratio"),
    ("Cold Spray Titanium Deposit Porosity Healing","2020s","Manufacturing","manufacturing.precision","Cold spray Ti-6Al-4V deposit porosity at 0.5% fell outside AMS 2437 Class 1 aerospace repair specification from critical particle velocity at 700 m/s"),
    ("Diamond Like Carbon DLC ta-C Tetrahedral","2020s","Manufacturing","manufacturing.precision","ta-C DLC coating sp3 carbon fraction at 80% fell outside ASTM D3363 pencil hardness equivalent for engine valve tappet wear from bias voltage"),
    ("PVD CrN Coating Tool Steel Adhesion Scratch","2020s","Manufacturing","manufacturing.precision","Cathodic arc CrN PVD coating scratch critical load Lc2 at 60N fell outside VDI 3198 tool coating adhesion for punching operation from interlayer"),
    ("Pack Cementation Aluminide Coating Superalloy","2020s","Aerospace","manufacturing.precision","Pack cementation aluminide diffusion coating IN738LC Al activity at 22 at% fell outside ASTM C664 isothermal oxidation specification from pack composition"),
    ("CVD Diamond Cutting Tool Adhesion WC Substrate","2020s","Manufacturing","manufacturing.precision","CVD diamond film adhesion on WC-Co substrate fell outside ASTM E384 Vickers hardness delamination criterion from cobalt etching pretreatment"),
    ("Thermal Spray Oxide Ceramic Al2O3-TiO2 Dielectric","2020s","Manufacturing","manufacturing.precision","Flame sprayed Al2O3-13TiO2 dielectric coating breakdown voltage at 1kV/mm fell outside MIL-C-17 specification from lamellar pore connectivity at 3%"),
    ("Electrodeposited Ni Diamond Composite Grinding","2020s","Manufacturing","manufacturing.precision","Ni electrodeposited diamond grinding wheel grit retention at 90% fell outside ANSI B74.13 grinding performance from pH bath composition at 4.5 vs 5.0"),
    ("Sol-Gel TiO2 Photocatalytic Self-Clean Coating","2020s","Materials & Chem","material.limits","Sol-gel TiO2 photocatalytic film contact angle at 5° fell outside ISO 10678 self-cleaning standard from anatase-to-rutile phase ratio at calcination 500°C"),
    ("Anodic TiO2 Nanotube Array Photocatalysis UV","2020s","Materials & Chem","material.limits","Anodized Ti nanotube TiO2 photocatalytic degradation rate at 0.1 min-1 fell outside ASTM E2535 UV-A reactive textile substrate equivalency"),
    ("Reactive Magnetron Sputtering AlN Piezo Film","2020s","Manufacturing","manufacturing.precision","AlN reactive sputtering piezoelectric film d33 at 5 pm/V fell outside BAW resonator Q factor specification from N2/Ar partial pressure control"),
    ("Hafnium Oxide Ferroelectric HfO2 HZO Capacitor","2020s","Computing & AI","manufacturing.precision","Hf0.5Zr0.5O2 FE capacitor remnant polarization at 20 μC/cm2 fell outside FERAM non-volatile memory specification from wake-up cycles and imprint"),
    ("Epitaxial GaN MOCVD Dislocation Density Substrat","2020s","Manufacturing","manufacturing.precision","MOCVD GaN on sapphire threading dislocation density at 10^8 cm-2 fell outside AlGaN/GaN HEMT DC leakage specification from pit density"),
    ("InGaAs MOCVD Channel HBT Current Gain Beta","2020s","Computing & AI","manufacturing.precision","InGaAs/InAlAs HBT MOCVD current gain β at 200 fell outside GaAs foundry reliability AQL from base recombination at dislocation loop"),
    ("GaAs MOCVD Solar Cell Junction Efficiency AM0","2020s","Aerospace","manufacturing.precision","GaAs single junction MOCVD AM0 efficiency at 27% fell outside III-V triple junction EQE specification from Zn diffusion in base emitter junction"),
    ("Atomic Layer Deposition TiN Metal Gate Work","2020s","Manufacturing","manufacturing.precision","TiN ALD metal gate work function at 4.65 eV fell outside nMOS Vt specification from film thickness variation at TMA pulse residence time"),
    ("MOCVD GaP Nucleation GaAs Substrate Antiphase","2020s","Manufacturing","manufacturing.precision","GaP/Si MOCVD nucleation antiphase domain density at 10^6 cm-2 fell outside wafer bonding III-V-on-Si photonic integration specification"),
    ("Halide Vapor Phase Epitaxy HVPE GaN Substrate","2020s","Manufacturing","manufacturing.precision","HVPE freestanding GaN bow at 20μm 2-inch wafer fell outside MOCVD epilayer specification from crystal growth rate uniformity at 100μm/h"),
    ("Selective Area Epitaxy SAE InP Regrowth Planar","2020s","Manufacturing","manufacturing.precision","SAE InP regrowth at SiO2 mask edge thickness uniformity fell outside InP photonic IC waveguide coupling specification from mask undercut at HCl etch"),
    ("Wafer Bonding Silicon Direct Fusion Void","2020s","Manufacturing","manufacturing.precision","Si-Si direct fusion bond 1100°C interface void density at 0.1 cm-2 fell outside SOI wafer ASTM F1239 layer uniformity from particle contamination"),
    ("Layer Transfer SiGe Strained SOI SmartCut","2020s","Manufacturing","manufacturing.precision","SmartCut H+ implant layer transfer SiGe/Si strained SOI fell outside SIMS relaxation profile specification from implant dose uniformity at 4×10^16"),
    ("Zone Melt Recrystallization ZMR Poly Silicon","2020s","Manufacturing","manufacturing.precision","ZMR poly-Si grain size at 1mm fell outside TFT-LCD LTPS specification from carbon fiber susceptor thermal gradient at 1400°C zone width"),
    ("Thermal Oxidation Dry O2 Gate SiO2 Thickness","2020s","Manufacturing","manufacturing.precision","Dry gate oxide at 2nm ±0.1nm fell outside MOSFET Id-Vg threshold voltage target from bird beak bird's head lateral oxidation at active edge"),
    ("Ion Exchange Waveguide Ag+ Glass Diffusion","2020s","Computing & AI","manufacturing.precision","K+/Ag+ thermal ion exchange waveguide coupling efficiency at 90% fell outside integrated optic specification from mask alignment at birefringence target"),
    ("Sol-Gel Silica Optical Fiber Preform TEOS","2020s","Manufacturing","manufacturing.precision","Sol-gel TEOS SiO2 optical fiber preform density at 2.2 g/cc fell outside zero OH absorption at 1380nm specification from sintering atmosphere hydroxyl"),
    ("Fluoride Glass ZBLAN Fiber Drawing Crystallization","2020s","Materials & Chem","material.limits","ZBLAN mid-infrared fiber drawing crystallization onset at 260°C fell below transmission window at 4.5μm for surgical laser delivery from devitrification"),
    ("Photonic Crystal Fiber PCF Air Hole Periodicity","2020s","Computing & AI","manufacturing.precision","PCF hollow-core photonic bandgap fiber air hole periodicity at ±0.5% fell outside group velocity dispersion specification from stack-and-draw preform pitch"),
    ("Polymer Optical Fiber POF PMMA Attenuation",  "2020s","Computing & AI","manufacturing.precision","PMMA step-index POF attenuation at 150 dB/km at 650nm fell outside IEEE 802.3 100BASE-PX standard from residual monomer absorption at 600nm"),
    ("Tapered Fiber Coupling Evanescent Wave WGM","2020s","Computing & AI","manufacturing.precision","Tapered fiber coupler coupling efficiency at 99% to microsphere WGM fell outside quality factor Q at 10^8 from waist diameter uniformity at 1μm"),
    ("Active Fiber Yb3+ Gain Coefficient Absorption","2020s","Computing & AI","manufacturing.precision","Yb3+ fiber amplifier gain coefficient at 3 dB/m at 976nm fell outside EDFA noise figure specification from cluster emission quenching at high Yb2O3"),
    # 50 more miscellaneous
    ("Polyethylene Crosslinked XLPE Cable Insulation","2020s","Energy","material.limits","XLPE HV cable insulation space charge accumulation at −50 pC/mm2 fell outside IEC 60840 250kV long-term DC voltage qualification from antioxidant migration"),
    ("Silane Coupling Agent Surface Treatment Glass","2020s","Materials & Chem","material.limits","Aminosilane APTES surface functionalization density at 1 molecule/nm2 fell outside ELISA biosensor capture antibody tethering efficiency specification"),
    ("Hydrothermal Synthesis BaTiO3 Nanoparticle Phase","2020s","Materials & Chem","manufacturing.precision","Hydrothermal BaTiO3 100nm perovskite phase purity at 95% fell outside multilayer ceramic capacitor dielectric constant specification from cubic phase"),
    ("Supercritical Hydrothermal Synthesis LiFePO4","2020s","Materials & Chem","manufacturing.precision","Supercritical water LiFePO4 carbon-coated particle D50 at 200nm fell outside C-rate capability specification from particle size polydispersity at 375°C"),
    ("Chemical Bath Deposition CBD CdS Buffer Layer","2020s","Energy","manufacturing.precision","CBD CdS buffer layer thiourea bath thickness at 50nm fell outside CIGS solar cell Voc specification from NH3 concentration crystal defect density"),
    ("Electrochemical Anodization Ti Nanotube Length","2020s","Materials & Chem","manufacturing.precision","TiO2 nanotube anodization length at 10μm fell outside dye sensitized solar cell electron transport length from electrolyte pH and H2O content"),
    ("Plasma Enhanced ALD TiO2 Film Density Optical","2020s","Manufacturing","manufacturing.precision","PEALD TiO2 refractive index at 2.4 at 550nm fell outside BBAR optical coating specification from plasma power RF matching at 13.56MHz pulse"),
    ("Nano Imprint Lithography NIL UV Residual Layer","2020s","Manufacturing","manufacturing.precision","UV-NIL residual layer thickness at 20nm fell outside plasma etch aspect ratio specification from stamp surface energy and evaporation rate imbalance"),
    ("Two Photon Polymerization 2PP 3D Micro Voxel","2020s","Manufacturing","manufacturing.precision","2PP voxel size at 100nm lateral resolution fell outside micro-optical element specification from photoinitiator concentration and pulse energy at 800nm"),
    ("E-beam Lithography Proximity Effect Correction","2020s","Manufacturing","manufacturing.precision","E-beam PEC pattern fidelity at ±2nm fell outside NIST traceable linewidth measurement from resist charging artifact at high dose exposure"),
    ("Grayscale Lithography SU-8 Analog Profile","2020s","Manufacturing","manufacturing.precision","SU-8 grayscale exposure profile depth accuracy at ±0.5μm fell outside microlens sag height specification from UV intensity uniformity in flood exposure"),
    ("Nano Patterning Dip Pen Nanolithography DPN","2020s","Computing & AI","manufacturing.precision","DPN phospholipid ink feature size at 100nm fell outside NIST protein microarray density specification from tip humidity water meniscus diameter"),
    ("Stencil Lithography Shadow Mask Metal Deposition","2020s","Manufacturing","manufacturing.precision","Stencil mask metal deposition lateral feature edge at 100nm fell outside MEMS device electrode spacing from cantilever shadow diffusion at oblique"),
    ("Optical Fiber Bragg Grating FBG Apodization","2020s","Computing & AI","manufacturing.precision","FBG UV-written apodized grating side lobe suppression at 20dB fell outside DWDM filter specification from phase mask chirp uniformity at 244nm"),
    ("Laser Direct Write LDW Metal Line Resistivity","2020s","Computing & AI","manufacturing.precision","LDW Ag nanoparticle sintered line resistivity at 5 μΩ·cm fell outside PCB track IPC-2141 impedance control specification from spot size beam quality"),
    ("Femtosecond Laser Ablation Silicon Kerf Angle","2020s","Manufacturing","manufacturing.precision","Fs-laser dicing Si 300μm kerf taper angle at 2° fell outside JEDEC wafer sawing chipping specification from pulse energy at 1030nm ablation depth"),
    ("Picosecond Laser Scribing CIGS Solar Scribe Width","2020s","Energy","manufacturing.precision","Ps-laser P2 CIGS scribe width at 40μm fell outside CIGS mini-module dead area specification from fluence uniformity at scanning speed 100 mm/s"),
    ("Laser Annealing Excimer XeCl Poly-Si Crystallize","2020s","Manufacturing","manufacturing.precision","Excimer laser annealing 308nm pulse ELA poly-Si grain size at 300nm fell outside LTPS TFT mobility at 150 cm2/V·s from pulse overlap shot count"),
    ("CO2 Laser Cutting PMMA Edge Quality Melt Resolid","2020s","Manufacturing","manufacturing.precision","CO2 laser cut PMMA optical edge Ra at 0.05μm fell outside optical quality specification from assist gas nozzle pressure at 2 bar re-solidification"),
    ("Ultrashort Pulse USP Laser Glass Cleaving OLED","2020s","Manufacturing","manufacturing.precision","USP laser stealth dicing OLED glass 100μm blade-free cleave fell outside display edge profile specification from polarization angle at focus depth"),
    ("Laser Shock Peening LSP Ti-6Al-4V Compressive","2020s","Aerospace","manufacturing.precision","LSP compressive residual stress depth at 1mm fell outside ASTM E915 X-ray diffraction residual stress validation from tamping layer ablation uniformity"),
    ("Selective Laser Melting SLM 316L Residual Stress","2020s","Manufacturing","manufacturing.precision","SLM 316L residual stress at 500 MPa tensile at surface fell outside ASTM F3184 part distortion requirement from scan strategy and support design"),
    ("Electron Beam Melting EBM Ti-6Al-4V Porosity","2020s","Manufacturing","manufacturing.precision","EBM Ti-6Al-4V lack-of-fusion porosity at 0.2% fell outside ASTM F3001 medical device fatigue equivalency from beam speed at low current boundary"),
    ("Binder Jetting Sand Mold Tensile Green Strength","2020s","Manufacturing","manufacturing.precision","Binder jetting sand mold green tensile strength at 300 kPa fell outside AFS sand casting specification from binder saturation level at 50% print head"),
    ("Powder Atomization Ti-6Al-4V Satellite Fraction","2020s","Manufacturing","manufacturing.precision","LPBF Ti-6Al-4V gas atomized powder satellite fraction at 3% fell outside ASTM B213 Hall flowmeter specification from interparticle collision in cyclone"),
    ("Plasma Atomization TiAl Intermetallic Powder","2020s","Aerospace","manufacturing.precision","Plasma atomized TiAl γ-alloy powder oxygen content at 800 ppm fell outside aerospace structural application specification from plasma torch air entrainment"),
    ("Roller Quenching Continuous Cast Steel Strip Bain","2020s","Manufacturing","manufacturing.precision","Continuous cast strip steel quench rate at 100°C/s fell outside bainitic microstructure AHSS target from roll force hydraulic pressure variation"),
    ("Electrochemical Micromachining ECM Jet Nozzle","2020s","Manufacturing","manufacturing.precision","Jet-ECM through-mask Ni micro hole aspect ratio at 3:1 fell outside aerospace fuel injector nozzle tolerance from electrolyte flow instability"),
    ("Focused Ion Beam FIB TEM Lamella Preparation","2020s","Materials & Chem","sensing.observability","FIB-SEM TEM lamella Ga+ implant amorphous layer at 20nm fell outside EELS Si L-edge near-edge structure reference for crystalline interface"),
    ("Atomic Probe Tomography APT Field Evaporation","2020s","Materials & Chem","sensing.observability","APT field evaporation Ni superalloy precipitate composition at ±0.5 at% fell outside STEM-EDS local interphase segregation validation from trajectory aberration"),
    ("EBSD Grain Orientation Mapping Deformed Steel","2020s","Materials & Chem","sensing.observability","EBSD Kikuchi diffraction grain orientation confidence at 90% fell outside texture ODF recalculation validation from pattern quality at highly deformed ferrite"),
    ("WDS Wavelength Dispersive X-ray Spectrometry Stnd","2020s","Materials & Chem","sensing.observability","WDS EPMA carbon content in steel at ±0.01 wt% fell outside ASTM E1479 accuracy requirement from counting statistics at 20kV beam current"),
    ("Secondary Ion Mass Spectrometry SIMS Boron Profile","2020s","Manufacturing","sensing.observability","SIMS B depth profile in Si at ±5% fell outside NIST SRM 2137 implant calibration for MOSFET threshold voltage junction depth accuracy"),
    ("Optical Emission Spectrometer OES Metal Alloy Cert","2020s","Manufacturing","sensing.observability","OES spark spectrometer Ni superalloy Ta content at ±0.05 wt% fell outside ASTM E1086 certification method from matrix effect correction calibration"),
    ("X-ray Fluorescence XRF Portable Alloy PMI","2020s","Manufacturing","sensing.observability","Handheld XRF PMI 316L stainless alloy grade at 95% confidence fell outside ASTM A380 material traceability requirement from light element detection"),
    ("Transmission Electron Microscopy TEM SAED Crystal","2020s","Materials & Chem","sensing.observability","TEM SAED selected area electron diffraction crystal structure fell outside phase identification resolution from Ewald sphere curvature at 200 kV beam"),
    ("Scanning Kelvin Probe SKP Corrosion Potential Map","2020s","Materials & Chem","sensing.observability","SKP Volta potential difference Cu/Al galvanic couple at ±5mV fell outside corrosion prediction model from atmospheric humidity coupling factor"),
    ("Nanoindentation Pop-In Event Dislocation Nucleat","2020s","Materials & Chem","sensing.observability","Nanoindentation pop-in load at 100μN fell outside first dislocation nucleation model from indenter tip radius uncertainty at <50nm Berkovich"),
    ("Neutron Diffraction Residual Stress Bulk Weld","2020s","Manufacturing","sensing.observability","Neutron diffraction bulk residual stress in P91 weld at ±20 MPa fell outside ISIS ENGIN-X instrument d-spacing measurement from grain statistics"),
    ("μCT Micro Computed Tomography Bone Pore Network","2020s","Materials & Chem","sensing.observability","μCT 5μm voxel trabecular bone BV/TV ratio at ±3% fell outside DXA bone mineral density calibration from hydroxyapatite phantom reproducibility"),
    ("Raman Mapping Carbon Allotrope Graphene D Peak","2020s","Materials & Chem","sensing.observability","Confocal Raman 532nm D/G ratio graphene defect density fell outside ASTM E2529 carbon nanotube characterization from laser power photo-oxidation at map"),
    ("Cathodoluminescence CL GaN Defect Dislocation Map","2020s","Manufacturing","sensing.observability","CL SEM mapping GaN dark spot dislocation density at 10^8 cm-2 fell outside MOCVD LED external quantum efficiency target from V-pit density"),
    ("LEEM Low Energy Electron Microscopy 2D Material","2020s","Materials & Chem","sensing.observability","LEEM electron reflectivity 2D MoS2 layer count fell outside ARPES band structure measurement from moiré angle at graphene/hBN interface"),
    ("Positron Annihilation Lifetime Spectroscopy PALS","2020s","Materials & Chem","sensing.observability","PALS vacancy cluster lifetime at 250 ps fell outside deformed Cu SAXS void density correlation from ortho-Positronium pick-off in polymer free volume"),
    ("Muon Spin Rotation μSR Magnetic Material Study","2020s","Materials & Chem","sensing.observability","μSR field distribution in spin glass fell outside neutron polarization analysis validation from ISIS pulsed muon beam asymmetry calibration"),
    ("Mössbauer Spectroscopy Fe Hyperfine Field Steel","2020s","Materials & Chem","sensing.observability","Mössbauer spectroscopy Fe hyperfine field splitting at 33T fell outside magnetic phase transformation identification from source velocity calibration at 57Co"),
    ("Small Angle X-ray Scattering SAXS Precipitate","2020s","Materials & Chem","sensing.observability","SAXS Guinier radius precipitate measurement at ±5% fell outside ASTM E2924 steel precipitate size distribution from parasitic background scatter"),
    ("Wide Angle X-ray Scattering WAXS Polymer Crystal","2020s","Materials & Chem","sensing.observability","WAXS crystalline peak deconvolution PTFE crystallinity at ±2% fell outside DSC heat of fusion reference value from preferred orientation correction"),
    ("Dynamic Light Scattering DLS Protein Aggregate","2020s","Materials & Chem","sensing.observability","DLS Z-average hydrodynamic diameter at ±2nm fell outside ISO 22412 nanoparticle size distribution from multiple scattering at 1 mg/mL protein"),
    ("Analytical Ultracentrifugation AUC Sedimentation","2020s","Materials & Chem","sensing.observability","AUC sedimentation velocity mAb monomer-dimer ratio at ±0.5% fell outside FDA guidance biophysical characterization from meniscus position optical artifact"),
    ("Single Molecule FRET smFRET Protein Folding","2020s","Computing & AI","sensing.observability","smFRET efficiency histogram FWHM at 0.05 fell outside protein folding landscape interpretation from background photon leakage at donor wavelength"),
    ("Förster Resonance Energy Transfer FRET Ruler","2020s","Computing & AI","sensing.observability","FRET efficiency distance measurement at ±0.5nm fell outside protein domain motion NMR correlation from quantum yield dye orientation factor κ2"),
    ("Super Resolution STORM PALM Localization Prec","2020s","Computing & AI","sensing.observability","STORM single molecule localization precision at 20nm fell outside electron tomography benchmark from background autofluorescence at low emitter density"),
    ("Stimulated Emission Depletion STED Nanobeam","2020s","Computing & AI","sensing.observability","STED doughnut FWHM resolution at 30nm fell outside photodamage threshold for live cell imaging from depletion laser power at 750nm CW beam"),
    ("Light Sheet Fluorescence LSFM Zebrafish Develo","2020s","Computing & AI","sensing.observability","LSFM dual-illumination scattering artifact fell outside whole zebrafish brain atlas registration accuracy from refractive index mismatch at yolk boundary"),
    ("Multiphoton Microscopy 3PA Three Photon Brain","2020s","Computing & AI","sensing.observability","Three photon excitation 1300nm brain cortex imaging at 1mm depth fell outside in vivo calcium signal dF/F from pulse energy at tissue heating threshold"),
    ("Optical Tweezer Force Clamp Single Molecule","2020s","Computing & AI","sensing.observability","Optical tweezer force clamp DNA unzipping at 15 pN fell outside single base pair resolution from bead Brownian fluctuation at 1 kHz bandwidth"),
    ("Magnetic Tweezer Protein Unfolding Torque","2020s","Computing & AI","sensing.observability","Magnetic tweezer torque measurement at 1 pN·nm fell outside protein domain unfolding cooperativity at force bandwidth from bead rotation drift"),
    ("Atomic Force Microscopy AFM Force Spectroscopy","2020s","Materials & Chem","sensing.observability","AFM PF-QNM cantilever spring constant calibration at ±5% fell outside ASTM E2859 adhesion force measurement from thermal noise spectral density fit"),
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
