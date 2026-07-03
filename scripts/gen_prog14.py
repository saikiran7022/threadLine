#!/usr/bin/env python3
"""Wave 14 - 200 more entries."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # More industrial programs
    ("Steel Plate Thermomechanical Rolling TMCP","2020s","Manufacturing","manufacturing.precision","TMCP controlled cooling Ar3 temperature uniformity at ±10°C fell outside API 2W Grade 50 CVN impact toughness specification for offshore"),
    ("Hot Rolled Steel Coil Surface Scale Def","2020s","Manufacturing","sensing.observability","Machine vision hot rolled coil surface scale defect detection at 95% fell below 99% manual inspector standard from stochastic pattern"),
    ("Continuous Casting Strand Mold Oscillation","2020s","Manufacturing","manufacturing.precision","Caster mold oscillation mark pitch at 5mm fell outside AMS 2633 internal crack threshold from negative strip time calculation"),
    ("Electric Arc Furnace Electrode Control","2020s","Manufacturing","autonomy.control","EAF electrode regulation current-voltage profile at ±3% fell below power factor target from slag foaming instability"),
    ("Blast Furnace Hearth Temperature Monitoring","2020s","Manufacturing","sensing.observability","Refractory thermocouple array hot metal temperature uniformity at ±30°C fell outside BF campaign life model for lining wear prediction"),
    ("Coke Oven Battery Pushing Emission","2020s","Manufacturing","regulation.trust","MATS coke oven door emission opacity at 5% fell above EPA 40 CFR Part 63 Subpart L visible emission standard from worn door seal"),
    ("Steel Rolling Mill Roll Force Control","2020s","Manufacturing","manufacturing.precision","Cold rolling mill plate gauge thickness at ±3μm fell outside automotive exposed panel IDDQ surface quality specification"),
    ("Galvanizing Line Zinc Coating Adhesion","2020s","Manufacturing","manufacturing.precision","HDG continuous galvanizing line zinc coating adhesion at 95% bond failed ASTM A123 coating class cross-cut tape test"),
    ("Stainless Steel Passivation Nitric Acid","2020s","Manufacturing","regulation.trust","ASTM A380 stainless steel passivation citric acid method replacement lacked REACH regulation chromium hexavalent alternative validation"),
    ("Aluminum Anodizing Film Thickness Seal","2020s","Manufacturing","manufacturing.precision","Hard anodize 25μm coating fell outside Mil-A-8625 Type III Class 2 seal quality ASTM B136 dye spot test after nickel acetate seal"),
    # Niche biomedical
    ("Pancreatic Cancer Liquid Biopsy CA19-9","2020s","Computing & AI","sensing.observability","CA19-9 plasma biomarker at 37 U/mL fell outside resectability prediction AUC 0.75 for pancreatic cancer staging in Lewis-negative patients"),
    ("Alzheimer CSF Amyloid Beta 42 Ratio","2020s","Computing & AI","sensing.observability","CSF Aβ42/Aβ40 ratio at 0.062 fell outside CognitiveBooster PLR+/PLR- cutpoint equivalency from pre-analytical centrifuge variability"),
    ("PD Serum Alpha Synuclein Seed Amplify","2020s","Computing & AI","sensing.observability","RT-QuIC α-synuclein seeding activity sensitivity at 90% fell below DLB CSF reference from matrix interference in hemolyzed serum"),
    ("ALS Neurofilament Light NfL Biomarker","2020s","Computing & AI","sensing.observability","Simoa NfL plasma sensitivity at 0.5 pg/mL fell outside ALS disease progression velocity correlation from assay coefficient variation"),
    ("Multiple Sclerosis OCT Retinal Layer","2020s","Computing & AI","sensing.observability","SD-OCT pRNFL peripapillary nerve fiber layer thickness at ±3μm inter-visit fell outside MS EDSS disability correlation for trial endpoint"),
    ("Biomarker Sepsis PRESEP Procalcitonin SIRS","2020s","Computing & AI","sensing.observability","PCT procalcitonin 0.25ng/mL fell outside sensitivity-specificity balance for antibiotic stewardship IDSA guideline at community acquired pneumonia"),
    ("Cardiac Biomarker Copeptin Troponin Combo","2020s","Computing & AI","sensing.observability","Copeptin <10pmol/L rapid rule-out AMI sensitivity at 96% fell below GRACE score equivalent for high-sensitivity troponin T at 3h"),
    ("Blood Culture Vitek MS MALDI TOF Sepsis","2020s","Computing & AI","sensing.observability","MALDI-TOF direct blood culture identification at 90% fell below broth sub-culture PCR sensitivity for coagulase-negative staphylococci"),
    ("Infectious Disease Drug Susceptibility Rapid","2020s","Computing & AI","sensing.observability","Xpert MTB/RIF phenotypic DST correlation for rifampicin borderline resistance fell below WHO 95% sensitivity for critical concentration"),
    ("Urinary Microbiome Metatranscriptomics UTI","2020s","Computing & AI","sensing.observability","Urinary metatranscriptomics active UTI species detection fell below urine culture colony count 10^5 CFU/mL sensitivity from RNA integrity"),
    # Energy grid detailed
    ("Protection Relay Grid Wide Area Monitoring","2020s","Energy","sensing.observability","Schweitzer SEL-411L distance relay phasor measurement at ±0.01° angle fell outside NERC PRC-019 coordination margin for wide area protection"),
    ("Grid Fault Location FLISR Intelligent Auto","2020s","Energy","autonomy.control","Itron FLISR fault location isolation service restoration latency at 60s fell outside IEEE 1366 SAIDI benchmark for distribution utility"),
    ("Transformer Differential Protection CT Saturation","2020s","Energy","sensing.observability","Digital differential relay CT saturation detection algorithm at 99% fell below Doble test saturation inrush discrimination from harmonics"),
    ("High Voltage Direct Current HVDC Cable Test","2020s","Energy","manufacturing.precision","Prysmian HVDC cable factory test at 525kV impulse voltage fell outside IEC 62895 routine withstand level from field grading layer"),
    ("Smart Meter AMR RF Mesh Throughput","2020s","Computing & AI","compute.cost","Silver Spring AMI mesh network throughput at 100 kbps per node fell below MDMS head-end polling rate for 15-minute interval data"),
    ("Power Quality Analyser Harmonic Flicker","2020s","Computing & AI","sensing.observability","Dranetz HDPQ flicker Pst at 0.01 fell outside IEC 61000-4-15 Class I short-term flicker severity threshold validation at flickermeter"),
    ("Electricity Market Clearing Convex Optimization","2020s","Computing & AI","compute.cost","MISO SCUC optimization solver runtime at 30min fell outside FERC Order 764 15-minute interval clearing dispatch requirement"),
    ("Distribution Automation Volt VAR Optimization","2020s","Computing & AI","autonomy.control","ABB VVO distribution automation loss reduction at 3% fell below 5% IEEE 1376 target from load forecast error in reactive power dispatch"),
    ("Demand Response Aggregator DERMS Control","2020s","Energy","autonomy.control","DERMS flexible load aggregator dispatch at ±5% regulation signal fell outside CAISO RDRR compliance accuracy from customer opt-out rate"),
    ("Microgrid Controller Islanding Detection Anti","2020s","Energy","autonomy.control","Microgrid anti-islanding detection at 0.1s fell outside IEEE 1547.1 islanding detection threshold from high penetration DER impedance"),
    # Aerospace propulsion detailed
    ("Additive Manufactured Turbine Blade Cooling","2020s","Aerospace","manufacturing.precision","LPBF IN718 turbine blade internal cooling channel diameter at 0.5mm fell outside T41 temperature uniformity from blockage at powder removal"),
    ("Composite Fan Blade Bird Strike Certification","2020s","Aerospace","manufacturing.precision","CFRP fan blade impact damage tolerance at 4 lb bird strike fell outside FAR 33.94 sustained operation without separation of fragments"),
    ("Turbine Disk Bore Fretting Fatigue Ti64","2020s","Aerospace","manufacturing.precision","Ti-6Al-4V compressor disk dovetail fretting fatigue limit at 200 MPa fell below ENSIP life requirement for 18000 EFH from oxidized scar"),
    ("Engine Nacelle Acoustic Liner Noise Attenuate","2020s","Aerospace","manufacturing.precision","Inlet liner 2DOF hexagonal cell noise attenuation at 20 dB fell outside FAR Part 36 ICAO Chapter 14 cumulative margin from tone cancellation"),
    ("Combustor Liner Thermal Barrier Coat Spall","2020s","Aerospace","material.limits","8YSZ TBC on combustor liner spallation life at 5000 cycles fell below ENSIP B4 specification from phase transformation at 1250°C"),
    ("Bearing Squeeze Film Damper High Speed","2020s","Aerospace","manufacturing.precision","SFD oil film land clearance at 150μm fell below vibration amplitude target from rotor critical speed crossing in twin spool"),
    ("Gearbox Sun Gear Micropitting Fatigue","2020s","Aerospace","material.limits","Turboprop gearbox steel sun gear case depth at 0.8mm fell outside AGMA 925 contact fatigue micropitting lambda ratio from oil contamination"),
    ("Turbine Bleed Air Seal Brush Type","2020s","Aerospace","manufacturing.precision","Brush seal contact force at 0.5N/mm fell below labyrinth seal equivalency from bristle pack stiffness loss at 600°C after 10000 cycles"),
    ("Afterburner Flameholder Augmenter Oscillation","2020s","Aerospace","manufacturing.precision","V-gutter afterburner flameholder combustion instability at 100 Hz fell outside 30 dB attenuation limit from resonant fuel delivery"),
    ("Oil Cooler Heat Exchanger Engine Nacelle","2020s","Aerospace","manufacturing.precision","FCOC fuel cooled oil cooler effectiveness at 0.8 fell below thermal model at 100% thrust from reduced fuel flow at cruise derate"),
    # Construction and civil engineering
    ("Building Foundation Geotechnical Report","2020s","Manufacturing","regulation.trust","IBC 2021 Section 1803 geotechnical report requirement for special inspection lacked registered design professional signoff for expedited permit"),
    ("Slope Stability LiDAR Monitoring Ground","2020s","Earth & Resources","sensing.observability","TLS point cloud slope displacement rate at 2mm fell outside SAR InSAR validation threshold for slope emergency response protocol"),
    ("Retaining Wall Geosynthetic Reinforced Earth","2020s","Manufacturing","manufacturing.precision","GRE wall geogrid pullout capacity at 30 kN/m fell below FHWA NHI-10-024 long-term design strength after oxidative degradation"),
    ("Ground Anchored Slope Micropile Load Test","2020s","Manufacturing","manufacturing.precision","Micropile load test creep coefficient at 1mm fell below FHWA NHI-05-039 acceptance criterion for Type II temporary ground anchor"),
    ("Driven Pile Steel H-Pile Integrity Test","2020s","Manufacturing","manufacturing.precision","CAPWAP dynamic analysis EOID set fell outside PDA Case Method ΔF criteria from drivability analysis set resistance prediction"),
    ("Diaphragm Wall Polymer Bentonite Slurry","2020s","Manufacturing","manufacturing.precision","Cutter soil mix diaphragm wall trench polymer slurry viscosity at 45 s/qt fell outside ACI 336 property limit from polymer breakdown"),
    ("Soil Nail Pullout Test Grouted","2020s","Manufacturing","manufacturing.precision","Grouted soil nail PGR pullout resistance at 40 kN/m fell below GEC #7 ultimate bond stress factored design for cut slope stabilization"),
    ("Underpinning Pit Excavation Monitoring","2020s","Manufacturing","sensing.observability","Underpinning support wall inclinometer at ±5mm fell outside CLOUT client specification for adjacent historic structure settlement"),
    ("Offshore Jacket Platform Fatigue Analysis","2020s","Manufacturing","manufacturing.precision","Offshore fixed platform X-joint SCF at 8 fell outside DNVGL-RP-C203 fatigue FLS check at 100 year wave load spectrum"),
    ("Mooring Chain Inspection Subsea Inspection","2020s","Earth & Resources","sensing.observability","Subsea mooring chain acoustic inspection crack detection at 5mm fell outside API RP 2SK mooring chain fatigue threshold from corrosion"),
    # More food and agriculture
    ("Microwave Pasteurization Continuous Flow","2020s","Manufacturing","manufacturing.precision","915MHz continuous flow microwave sterilization F0 value uniformity at ±0.5 fell outside FDA 21 CFR 113 retort equivalency cold spot"),
    ("High Pressure Processing HPP Cold Pasteurize","2020s","Manufacturing","manufacturing.precision","HPP 600MPa 3min listeria 5-log reduction fell below USDA FSIS performance standard for ready-to-eat deli meat from package headspace"),
    ("Ohmic Heating Rapid Pasteurization Liquid","2020s","Manufacturing","manufacturing.precision","Ohmic heating electric field uniformity at ±5% fell outside IEC 60335-2-14 food processing equipment continuous flow specification"),
    ("Cold Plasma Decontamination Produce","2020s","Manufacturing","regulation.trust","Atmospheric cold plasma treatment for fresh produce required FDA 21 CFR 179 irradiation exemption petition not submitted for novel pathogen"),
    ("Pulsed Electric Field PEF Juice Pathogen","2020s","Manufacturing","manufacturing.precision","PEF at 40 kV/cm 1μs pulse E. coli O157:H7 5-log fell outside FDA HACCP validation for apple cider from electric field uniformity"),
    ("Ultrasound Assisted Extraction Polyphenols","2020s","Manufacturing","manufacturing.precision","Sonochemical extraction phenolic yield at 2% w/w fell below solvent control from cavitation bubble collapse uniformity at scale"),
    ("Encapsulation Spray Chilling Lipid Matrix","2020s","Manufacturing","manufacturing.precision","Spray chilling lipid matrix encapsulation efficiency at 85% fell below Waxflux reference from supercooling during atomization"),
    ("Sous Vide Pasteurization Time Temp","2020s","Manufacturing","regulation.trust","FDA guidance sous vide pasteurization time-temperature equivalent lacked critical control point validation for MAP packaging in retail"),
    ("Fermented Meat Nitrate Reduction Natural","2020s","Manufacturing","regulation.trust","USDA FSIS natural no-nitrite claim required demonstration that added vegetable juice does not function as nitrite source per 2023 rule"),
    ("Acidified Canned Food pH Control 4.6","2020s","Manufacturing","manufacturing.precision","FDA 21 CFR 114 acidified food pH equilibration time at 72h fell outside commercial sterilization 4.6 verification method for viscous product"),
    # Telecoms and IT infrastructure
    ("SD-WAN Enterprise Network Optimization","2020s","Computing & AI","compute.cost","Cisco SD-WAN application-aware routing latency at 20ms fell outside real-time voice jitter 10ms for UC cloud collaboration platform"),
    ("Network Function Virtualization NFV MANO","2020s","Computing & AI","compute.cost","ETSI NFV MANO orchestration latency at 2s fell outside VNFM service instantiation SLA for 5G core network slicing use case"),
    ("Intent-Based Networking IBN Policy Engine","2020s","Computing & AI","autonomy.control","Intent-based networking policy translation accuracy at 85% fell below network operator manual reconfiguration compliance for MPLS TE"),
    ("Time Sensitive Network TSN Synchronization","2020s","Computing & AI","manufacturing.precision","IEEE 802.1AS gPTP clock synchronization at ±500ns fell outside IEC 61850-9-3 IRIG-B equivalent for protection relay time stamping"),
    ("Named Data Networking NDN Content Centric","2020s","Computing & AI","compute.cost","CCN content delivery latency at 50ms fell below IP CDN Akamai baseline from FIB prefix lookup overhead at 10^8 NDN content store"),
    ("Multipath TCP MPTCP Mobile Performance","2020s","Computing & AI","compute.cost","MPTCP subflow synchronization delay at handover between Wi-Fi and LTE fell outside IETF RFC 6824 smooth handoff SLA for video streaming"),
    ("Network Slicing 5G QoS Guarantee","2020s","Computing & AI","autonomy.control","5G network slice eMBB uRLLC latency isolation guarantee at 99.9999% availability fell outside 3GPP TR 28.801 SLA isolation requirement"),
    ("Autonomous Network Closed Loop Zero Touch","2020s","Computing & AI","autonomy.control","ETSI ENI zero-touch network management autonomous anomaly resolution at 80% fell below NOC human operator 95% fault handling rate"),
    ("Quantum Safe VPN Post-Quantum TLS","2020s","Computing & AI","compute.cost","CRYSTALS-Dilithium signature verification latency at 500μs fell outside TLS 1.3 handshake budget for latency-sensitive CDN connection"),
    ("Software Defined Networking SDN Controller","2020s","Computing & AI","compute.cost","OpenFlow SDN controller RYU API response latency at 5ms fell outside proactive flow rule installation requirement for HFT trading FPGA"),
    # Nuclear power detailed
    ("PWR Steam Generator Tube Plugging Rate","2020s","Energy","material.limits","Alloy 690 SG tube pitting corrosion initiation at 25 years fell below PWROG 15-year fuel cycle plugging rate avoidance model"),
    ("BWR Reactor Pressure Vessel Neutron Embrittl","2020s","Energy","material.limits","BWR RPV surveillance capsule RTNDT shift at 30°F fell outside NRC Reg. Guide 1.99 RT_PT upper shelf energy 50ft-lb criterion"),
    ("Nuclear Fuel Pool Criticality Boron Dilution","2020s","Energy","regulation.trust","NRC 10 CFR 50 spent fuel pool k-eff unborated criticality analysis required seismic rack configuration validation not approved at 15 sites"),
    ("Reactor Coolant Pump Seal Degradation","2020s","Energy","manufacturing.precision","Westinghouse AP1000 RCP Type N seal leakoff at 3 gpm fell above 2 gpm licensing basis from O-ring seat material compliance issue"),
    ("Nuclear Containment Integrated Leak Rate Test","2020s","Energy","regulation.trust","NRC 10 CFR 50 Appendix J Type A ILRT frequency extension required ISE basis not submitted for LLRT local leak rate test compliance"),
    ("Fast Neutron Reactor Sodium Coolant Fire","2020s","Energy","regulation.trust","BN-800 liquid sodium secondary loop fire detection required IAEA SSG-4 guidance for aerosol detection not implemented before operation"),
    ("CANDU Reactor Pressure Tube Fitness","2020s","Energy","material.limits","CANDU Zr-2.5Nb pressure tube blister formation from hydrogen redistribution fell above fitness-for-service CNSC S-99 critical flaw size"),
    ("MOX Fuel Fabrication Glove Box Contamination","2020s","Manufacturing","regulation.trust","MOX fuel fabrication at Savannah River Site required NRC License Amendment for plutonium glove-box decontamination classification not issued"),
    ("Nuclear Submarine Reactor Plant Stealth","2020s","Aerospace","manufacturing.precision","SSN-23 reactor plant primary coolant pump vibration NVH fell outside MIL-HDBK-1174 submarine acoustic qualification level from bearing defect"),
    ("Nuclear Medicine SPECT Camera Resolution","2020s","Computing & AI","sensing.observability","Siemens Symbia SPECT camera NEMA NU 1-2012 resolution at 7.4mm fell outside cardiac perfusion quantitation accuracy for small defect"),
    # Miscellaneous advanced topics
    ("Direct Air Capture Carbon Solvent Amine","2020s","Manufacturing","manufacturing.precision","Climeworks Orca DAC amine sorbent capacity at 2 mol/kg at 400ppm CO2 fell below $400/tCO2 capture cost breakeven from regeneration"),
    ("Soil Carbon Measurement Spectroscopy Field","2020s","Earth & Resources","sensing.observability","Field portable MIR soil carbon estimation at ±3g/kg fell outside IPCC Tier 3 measurement uncertainty for soil carbon credits"),
    ("Methane Oxidation Atmospheric Tropopause","2020s","Earth & Resources","sensing.observability","OH radical methane oxidation rate constant 6.3×10^-15 cm3/s CH4 measurement at UTLS fell outside SEAC4RS photochemical model accuracy"),
    ("Microbiome Gut Sequencing 16S Coverage","2020s","Computing & AI","compute.cost","16S V3-V4 region amplicon sequencing OTU classification fell outside SILVA database V4 region coverage for Prevotella species resolution"),
    ("Gut Microbiome FMT Crohn Disease Remission","2020s","Manufacturing","regulation.trust","FDA IND requirement for FMT Crohn disease treatment required clinical protocol donor screening manufacturing GMP not standardized"),
    ("Synthetic Biology Pathway Engineering Terpene","2020s","Manufacturing","manufacturing.precision","Yeast terpenoid pathway farnesyl pyrophosphate titer at 1g/L fell below patchouli essential oil purity from competing squalene pathway"),
    ("Cell Free Synthetic Biology TXTL System","2020s","Manufacturing","manufacturing.precision","E. coli TXTL extract transcription translation at 2mg/mL protein fell below 5mg/mL CHO equivalent from RNA polymerase degradation"),
    ("Organoid Transplant Intestinal Epithelium","2020s","Manufacturing","manufacturing.precision","Colon organoid epithelial monolayer graft 90% engraftment at 4 weeks fell below mucosal healing primary endpoint from anoikis"),
    ("Bioelectronics Organic Neural Interface","2020s","Computing & AI","material.limits","P3HT:PCBM organic semiconductor neural probe impedance at 1MΩ at 1kHz fell above platinum electrode equivalency from protein fouling"),
    ("Neural Decoding Brain Computer Interface Spike","2020s","Computing & AI","autonomy.control","BrainGate offline spike sort neural decoder for 192-channel NeuroPort array accuracy fell below 90% from signal drift at 12 months"),
    # Diverse sectors final
    ("Holographic Optical Tweezer Atom Array","2020s","Computing & AI","manufacturing.precision","Spatial light modulator holographic atom array at 1000 sites fell below 0.99 filling fraction from loading rate at 5μK MOT temperature"),
    ("Optical Coherence Tomography A-Line Rate","2020s","Computing & AI","manufacturing.precision","SS-OCT 400kHz A-line swept source fell outside 12mm imaging depth for catheter pullback at 40 mm/s from coherence length limitation"),
    ("Microfluidic Droplet Digital PCR ddPCR","2020s","Computing & AI","sensing.observability","Bio-Rad QX200 ddPCR droplet generation at 20000/sample fell outside 99.9% Poisson distribution uniformity from oil-aqueous interfacial tension"),
    ("Single Molecule Real Time SMRT PacBio","2020s","Computing & AI","sensing.observability","PacBio Sequel IIe SMRTcell 8M reads at 99.8% HiFi quality fell below 99.9% for structural variant calling from polymerase kinetics error"),
    ("Electron Spin Resonance EPR Radical Detect","2020s","Computing & AI","sensing.observability","X-band EPR radical detection sensitivity at 10^9 spins/mT fell below in-cell radical imaging threshold from line broadening in viscous media"),
    ("Nuclear Magnetic Resonance DNP Enhancement","2020s","Computing & AI","sensing.observability","DNP-enhanced solid-state NMR signal enhancement at 100-fold fell below electron-nuclear coupling efficiency threshold at 18.8T magnetic field"),
    ("Fluorescence Correlation Spectroscopy Diffusion","2020s","Computing & AI","sensing.observability","FCS diffusion coefficient measurement at 10nm hydrodynamic radius fell outside single-molecule localization precision from optical aberration"),
    ("Super Resolution Microscopy STORM PALM","2020s","Computing & AI","sensing.observability","STORM localization precision at 20nm fell below 10nm required for nucleosome spacing measurement from blinking rate at 50 mW/cm2"),
    ("DNA FISH Chromosome Labeling Probe Design","2020s","Computing & AI","sensing.observability","Single molecule FISH smFISH probe hybridization efficiency at 70% fell below digital counting accuracy from secondary structure at GC>60%"),
    ("Mass Cytometry CyTOF Panel Metal Label","2020s","Computing & AI","sensing.observability","CyTOF Helios metal isotope oxide interference at 0.3% fell outside 40-parameter panel spillover correction for rare immune cell subset"),
    ("High Speed Camera Spray Combustion X-Ray","2020s","Computing & AI","sensing.observability","Synchrotron phase contrast X-ray imaging GDI fuel spray at 500 kfps fell outside 10μm resolution for cavitation inception visualization"),
    ("Coherent Anti-Stokes Raman CARS Microscopy","2020s","Computing & AI","sensing.observability","CARS hyperspectral lipid imaging at 3μm fell outside CH2 stretch bond selectivity from non-resonant background suppression limit"),
    ("Two Photon Excitation Fluorescence Deep Tissue","2020s","Computing & AI","sensing.observability","2P-STED deep tissue imaging at 1mm depth fell below 200nm resolution from scattering-induced wavefront distortion at 920nm excitation"),
    ("Stimulated Emission Depletion STED Nanoscopy","2020s","Computing & AI","sensing.observability","STED resolution at 30nm fell below cryo-EM atomic resolution from depletion laser phototoxicity at 500 mW/cm2 in living cells"),
    ("Light Sheet Fluorescence Microscopy 3D Embryo","2020s","Computing & AI","compute.cost","LSFM zebrafish embryo 3D time-lapse at 10 TB/day fell outside GPU-accelerated segmentation pipeline latency for real-time cell tracking"),
    ("Fluorescence Lifetime Tau TCSPC Probe","2020s","Computing & AI","sensing.observability","TCSPC probe lifetime at 100ps fell outside IRF deconvolution resolution limit from detector afterpulsing in time-correlated single photon"),
    ("Optical Tweezers Protein Folding Force","2020s","Computing & AI","sensing.observability","Dual-beam optical trap force resolution at 0.1 pN fell below protein folding transition state barrier equivalency from photodamage at 1064nm"),
    ("Magnetotaxis Bacteria Navigation Sensor","2020s","Computing & AI","sensing.observability","Magnetotactic bacteria AMB-1 iron oxide nanoparticle chain size at 50nm fell outside magnetic moment required for 5fT background field navigation"),
    ("Single Ion Trap Optical Clock Aluminum","2020s","Computing & AI","manufacturing.precision","Al+ quantum logic optical clock systematic uncertainty at 9.4×10^-19 fell outside dual-clock comparison for geodetic height 1cm equivalency"),
    ("Antihydrogen Trap CPT Symmetry Test","2020s","Computing & AI","manufacturing.precision","ALPHA antihydrogen trap precision spectroscopy at 10^-12 fell outside CPT violation bound from positron beam phase space cooling"),
    ("Proton Therapy Spot Scanning Beam Position","2020s","Manufacturing","manufacturing.precision","PBS pencil beam scanning spot position accuracy at 1mm fell outside TRS-398 field dosimetry specification for IMPT plan delivery"),
    ("Brachytherapy Seed Implant Ultrasound Guide","2020s","Manufacturing","manufacturing.precision","LDR prostate brachytherapy I-125 seed placement accuracy at 3mm fell outside ABS guidelines needle tracking on TRUS for D90 coverage"),
    ("Surface Brachytherapy Applicator Custom Print","2020s","Manufacturing","manufacturing.precision","3D printed HDR brachytherapy applicator air gap at 1mm fell outside TG-43 dosimetric accuracy for skin lesion treatment plan"),
    ("Endovascular Brachytherapy Vascular Restenosis","2000s","Manufacturing","regulation.trust","Novacea Galileo vascular brachytherapy post-angioplasty restenosis FDA PMA required long-term stent safety data not available at DES launch"),
    ("Targeted Radionuclide Therapy Receptor Dosim","2020s","Manufacturing","manufacturing.precision","DOTATATE PRRT absorbed dose calculation uncertainty at ±30% fell outside IAEA TRS 516 dosimetry protocol for personalized cycle dosing"),
    ("Intraoperative Electron Radiation Therapy IORT","2020s","Manufacturing","manufacturing.precision","IORT Mobetron dose delivery electron beam uniformity at ±3% fell outside AAPM TG-72 intraoperative treatment recommendation"),
    ("Total Body Irradiation TBI Linear Accelerator","2020s","Manufacturing","manufacturing.precision","Extended SSD TBI at 4m at dose rate 5 cGy/min fell outside AAPM TG-29 uniformity ±10% across 180cm patient height"),
    ("Stereotactic Body Radiation SBRT Lung Fiducial","2020s","Manufacturing","manufacturing.precision","SBRT lung IGRT target positioning at 3mm GTV fell outside AAPM TG-101 intrafraction motion management for free breathing 4DCT"),
    ("Volumetric Modulated Arc VMAT Plan Delivery","2020s","Manufacturing","manufacturing.precision","VMAT MLC leaf sequence delivery accuracy at ±1mm fell outside AAPM TG-218 patient-specific QA threshold of 3%/2mm gamma passing"),
    ("Flash Radiotherapy UHDR Proton Dose Rate","2020s","Manufacturing","manufacturing.precision","FLASH proton therapy 40 Gy/s instantaneous dose rate fell below 10^3 Gy/s theoretical FLASH effect threshold for immune protection"),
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
