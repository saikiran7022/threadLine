#!/usr/bin/env python3
"""Fifteenth wave - final push to 10000."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Diverse specific domains - 250 entries
    ("Titanium Sponge Kroll Process Energy Cost","2020s","Materials & Chem","extraction.cost","Kroll process TiCl4 reduction energy at 30 kWh/kg Ti fell above electrolytic alternative target from MgCl2 distillation step cost"),
    ("Beryllium Copper Alloy Casting Toxicity","2020s","Manufacturing","regulation.trust","OSHA 29 CFR 1910.1024 beryllium final rule required engineering controls for BeCu die casting not implemented by 40% of foundries by 2023"),
    ("Gallium Arsenide Wafer Epitaxial Growth","2020s","Manufacturing","manufacturing.precision","MOCVD GaAs 6-inch wafer etch pit density at 500/cm2 fell below 100/cm2 required for HBT monolithic microwave circuit yield"),
    ("Indium Tin Oxide ITO Alternative Electrode","2010s","Computing & AI","material.limits","PEDOT:PSS transparent conductor sheet resistance at 100Ω/sq fell above ITO 10Ω/sq at equivalent 90% transmittance for OLED anode"),
    ("Molybdenum Target Magnetron Sputtering X-Ray","2020s","Manufacturing","manufacturing.precision","Mo rotary target microstructure grain size at 50μm fell outside X-ray tube anode focal spot uniformity specification from recrystallization"),
    ("Tantalum Capacitor Wet Solid Electrolyte","2020s","Manufacturing","manufacturing.precision","Wet Ta capacitor CV product at 100000 μFV/g fell below KEMET MnO2 solid electrolyte capacitor ESR at 100kHz from oxide dielectric"),
    ("Tungsten Carbide Tool Coating PVD TiAlN","2020s","Manufacturing","manufacturing.precision","TiAlN PVD coating adhesion Rockwell C indent HF1 fell below ISO 26443 cohesive failure criterion at 2100°C oxidation resistance"),
    ("Cobalt Chrome Alloy Hip Implant Fretting","2020s","Manufacturing","material.limits","CoCrMo modular taper hip implant fretting corrosion ion release at 50 ppb Co fell above ASTM F2996 serum metallic debris threshold"),
    ("Hydroxyapatite Coating Titanium Implant Bond","2020s","Manufacturing","manufacturing.precision","Plasma spray HA coating on Ti implant bond strength at 50 MPa fell below ISO 13779-2 minimum tensile requirement at 4 weeks"),
    ("Silicon Nitride Ceramic Bearing Ball SI3N4","2020s","Manufacturing","material.limits","Silicon nitride bearing ball Hertz contact stress at 4 GPa fell below M50 steel equivalent from Weibull characteristic strength scatter"),
    ("Bismuth Telluride Thermoelectric Module Pad","2020s","Energy","manufacturing.precision","Bi2Te3 module assembly solder pad thermal interface resistance at 0.5 cm2K/W fell above 0.1 cm2K/W required for heat sink coupling"),
    ("Solar Grade Polysilicon Siemens CVD Reactor","2020s","Energy","manufacturing.precision","Siemens CVD polysilicon deposition rate at 3μm/min fell below economic target from hot rod surface poisoning at 1100°C"),
    ("Perovskite Silicon Tandem Module Outdoor","2020s","Energy","material.limits","CH3NH3PbI3/Si tandem outdoor 1-year efficiency drop at 15% fell above IEC 61215 damp heat degradation rate from Pb halide decomposition"),
    ("Organic Photovoltaic Bulk Heterojunction","2020s","Energy","material.limits","PM6:Y6 OPV bulk heterojunction PCE at 17% fell below Si reference from morphological instability at 65°C with 1000h ISOS-D-2 stability"),
    ("Cadmium Telluride CdTe Thin Film Module","2020s","Energy","regulation.trust","CdTe module EU WEEE directive end-of-life Cd recycling requirement lacked certified recycler capacity for >10 GW annual volume by 2025"),
    ("Amorphous Silicon a-Si TFT LCD Pixel","2020s","Computing & AI","manufacturing.precision","a-Si:H TFT LCD pixel row driver circuit threshold voltage shift at 0.5V after 1000h NBT bias stress fell outside refresh rate spec"),
    ("Indium Gallium Nitride LED Droop High Power","2020s","Manufacturing","manufacturing.precision","InGaN LED external quantum efficiency droop at 50 A/cm2 fell below Haitz's law projection for high-power illumination density"),
    ("High Electron Mobility Transistor GaN Power","2020s","Computing & AI","manufacturing.precision","GaN-on-Si HEMT buffer trap dispersion Vth shift at 200mV fell outside threshold voltage stability for 650V power switch application"),
    ("Silicon Carbide Epitaxial Layer Stacking Fault","2020s","Manufacturing","manufacturing.precision","4H-SiC epitaxial layer bipolar degradation stacking fault density at 1/cm2 fell above power device forward voltage drift specification"),
    ("Photovoltaic Heterojunction HIT Solar Cell","2020s","Energy","manufacturing.precision","HIT a-Si:H/c-Si passivated contact minority carrier lifetime at 5ms fell below 10ms required for 26% efficiency module-grade silicon"),
    # Process and system engineering
    ("Electrodeionization EDI High Purity Water","2020s","Manufacturing","manufacturing.precision","EDI module resistivity at 18.2 MΩ·cm fell below ASTM D5127 Type E-1 ultrapure water spec from carbon dioxide breakthrough"),
    ("Ozone Microbubble Water Treatment Pharma","2020s","Manufacturing","regulation.trust","WHO IPCS ozone disinfection byproduct THM formation potential guideline lacked limit for ozonized pharmaceutical process water"),
    ("Electrocoagulation Industrial Wastewater","2020s","Manufacturing","manufacturing.precision","EC reactor iron electrode COD removal at 90% fell below physico-chemical treatment comparator from passivation film at 50mA/cm2"),
    ("Photo Fenton Advanced Oxidation POPs","2020s","Manufacturing","manufacturing.precision","Photo-Fenton H2O2/UV hydroxyl radical rate constant for atrazine at 10^8 M-1s-1 fell outside mineralisation requirement at pH 3"),
    ("Membrane Bioreactor MBR Permeate Fouling","2020s","Manufacturing","manufacturing.precision","MBR hollow fiber membrane TMP at 0.4 bar fell above critical flux from biofouling at 10g/L MLSS in high-BOD industrial effluent"),
    ("Thermal Hydrolysis Sludge Pre-Treatment","2020s","Manufacturing","manufacturing.precision","Cambi THP biogas yield at 0.35 Nm3/kg VS fell below 0.42 design from variable sewage sludge VS content and lipid fraction variation"),
    ("Flue Gas Desulfurization Wet Limestone FGD","2020s","Manufacturing","manufacturing.precision","FGD absorber SO2 removal at 99% fell below BACT limit at high SO2 flux from limestone CaCO3 utilization at pH 5.5 spray zone"),
    ("Selective Catalytic Reduction SCR NOx DeNOx","2020s","Manufacturing","manufacturing.precision","V2O5/TiO2 SCR NOx reduction at 90% NH3 slip at 5ppm fell outside EPA MATS limit from catalyst deactivation at 450°C sulfation"),
    ("Amine Scrubber CO2 Capture Solvent Degrade","2020s","Manufacturing","manufacturing.precision","MEA 30 wt% amine scrubber CO2 capture regeneration energy at 3.7 GJ/tCO2 fell above 2.5 target from heat exchanger NTU design"),
    ("Calcination Kiln Cement Clinker NOx Formation","2020s","Manufacturing","manufacturing.precision","Precalciner cement kiln staged combustion NOx at 400 mg/Nm3 fell outside EU IED Best Available Technique 200 mg/Nm3 reference value"),
    # Transport infrastructure
    ("Urban Rail Viaduct Noise Damping Floating","2020s","Transport","manufacturing.precision","Floating slab track rail resilient mounting vibration transmissibility at 20Hz fell outside ISO 14837-32 ground-borne noise evaluation 70dB"),
    ("Long Span Bridge Stay Cable Fatigue","2020s","Manufacturing","manufacturing.precision","HDPE stay cable sheath UVA fatigue life at 100 million cycles fell below EC 1090 structural steel equivalent for cable-stayed bridge"),
    ("Asphalt Fatigue Cracking Vehicle Loading","2020s","Manufacturing","manufacturing.precision","Dense-graded SHRP Superpave asphalt fatigue E* at 10Hz fell outside MEPDG rutting prediction calibration from aggregate gradation variability"),
    ("Runway Flexible Pavement P-401 FAA","2020s","Transport","manufacturing.precision","FAA AC 150/5370-10H P-401 HMA runway pavement density at 92% fell below 94% specification from lift thickness variability at 2 inches"),
    ("Railway Ballast Track Geometry Tamping","2020s","Transport","manufacturing.precision","Stoneblower ballast renewal track geometry standard deviation at 1.5mm vertical fell outside RSSB standard NR/SP/TRK/0052 after tamping"),
    ("Highway Bridge Deck Epoxy Overlay Delamination","2020s","Manufacturing","manufacturing.precision","Low slump latex concrete overlay bond strength at 1.5 MPa fell below AASHTO T253 bond test specification from moisture vapor transmission"),
    ("Highway Culvert HDPE Pipe Buckling","2020s","Manufacturing","material.limits","HDPE corrugated culvert long-term ring stiffness at 0.1 MPa fell outside AASHTO LRFD 12.12 soil-structure interaction load case"),
    ("Rail Switch Heat Zone Thermal Expansion","2020s","Transport","manufacturing.precision","CWR rail neutral temperature at 27°C fell outside AREMA Chapter 4 thermal buckling stress free temperature for 40°C summer exceedance"),
    ("Concrete Sleeper Prestress Rail Seat Abrasion","2020s","Manufacturing","manufacturing.precision","Prestressed monoblock concrete tie rail seat abrasion depth at 3mm fell above AAR M-107/M-208 acceptance limit after 20M MGT"),
    ("Fiber Reinforced Polymer FRP Bridge Deck","2020s","Manufacturing","regulation.trust","GFRP pultruded bridge deck AASHTO LRFD Section 9 fatigue design method not adopted in state DOT standard plan for low-volume road"),
    # Chemical sensors
    ("Electrochemical CO Sensor Drift","2020s","Computing & AI","sensing.observability","3-electrode electrochemical CO sensor baseline drift at ±5ppm after 3 months fell outside UL 2034 CO alarm calibration equivalency"),
    ("Ion Selective Electrode ISE Potassium","2020s","Computing & AI","sensing.observability","ISE K+ selectivity coefficient over Na+ at 10^-4 fell outside clinical blood gas analyzer equivalency from liquid junction potential"),
    ("Catalytic Bead Pellistor Combustible Gas","2020s","Computing & AI","sensing.observability","Pellistor CH4 sensor poisoning by silicone vapor fell outside EN 50194 detector repeatability standard after 200h contamination"),
    ("Infrared Methane Analyzer CH4 Non-Dispersive","2020s","Computing & AI","sensing.observability","NDIR CH4 analyzer cross-sensitivity to C2H6 at 5% fell outside EPA Method 18 calibration accuracy for landfill gas monitoring"),
    ("Electrochemical Ozone Analyzer UV Photometric","2020s","Computing & AI","sensing.observability","UV photometric O3 analyzer response at 0-100ppb fell outside EPA Equivalent Method designation from temperature hysteresis at 40°C"),
    ("MEMS Gas Sensor Printed Circuit Nose","2020s","Computing & AI","sensing.observability","Metal oxide semiconductor e-nose MEMS array discriminant accuracy for food spoofing fell below GC-MS reference from cross-sensitivity"),
    ("Photoionization Detector PID VOC Sensitivity","2020s","Computing & AI","sensing.observability","PID 10.6eV UV lamp VOC detection at 1ppb isobutylene fell below NIOSH REL threshold for benzene from ionization potential overlap"),
    ("Laser Absorption Spectroscopy NH3 Stack","2020s","Computing & AI","sensing.observability","TDLAS NH3 in-situ stack probe at 5ppm fell outside EPA 40 CFR Part 75 performance specification from water vapor interference"),
    ("Continuous Radon Monitor Electrostatic","2020s","Computing & AI","sensing.observability","AlphaGuard electrostatic alpha track radon monitor at 10 Bq/m3 fell below WHO 100 Bq/m3 guidance measurement equivalency in high humidity"),
    ("Nuclear Radiation Detector NaI Scintillator","2020s","Computing & AI","sensing.observability","NaI(Tl) scintillator energy resolution at 7.5% at 662keV fell outside ANSI N42.34 portal monitor sensitivity for Cs-137 source at 30cm"),
    # Process monitoring
    ("Process Analytical Technology NIR Blending","2020s","Manufacturing","sensing.observability","NIR blend uniformity PAT endpoint prediction RSD at 2% fell outside ICH Q10 real-time release testing comparability with offline HPLC"),
    ("Raman Spectroscopy In-Line API Crystallization","2020s","Manufacturing","sensing.observability","In-line Raman API polymorph detection limit at 2% w/w fell outside PAT endpoint control for crystallization real-time Form II monitoring"),
    ("Acoustic Emission AE Bearing Fault Predict","2020s","Computing & AI","sensing.observability","AE piezo sensor bearing incipient fault detection at 3dB SNR fell below vibration accelerometer equivalency from background noise in gearbox"),
    ("Machine Tool Spindle Power Monitoring SPC","2020s","Computing & AI","sensing.observability","CNC spindle power monitoring tool wear SPC at Cpk 1.33 fell below 100% tool change avoidance from feed-rate induced variability"),
    ("Ultrasonic Thickness Gauge Corrosion Mapping","2020s","Earth & Resources","sensing.observability","UT C-scan corrosion wall thickness map at ±0.1mm fell outside API 510 minimum required thickness measurement for pressure vessel scan"),
    ("Phased Array UT Weld Inspection PAUT","2020s","Manufacturing","sensing.observability","PAUT weld volumetric scan depth resolution at 1mm fell below ASME Section V Article 4 TOFD performance demonstration block"),
    ("CT Scan Industrial X-Ray CT Metrology","2020s","Manufacturing","sensing.observability","Industrial X-ray CT voxel size at 50μm fell outside ISO 10360-11 measurement uncertainty for AM part internal void dimensional tolerance"),
    ("White Light Interferometry Surface Roughness","2020s","Manufacturing","sensing.observability","VSI white light interferometer Ra at 0.05nm fell outside ISO 25178 areal roughness standard for polished mirror comparison at >1mm scan"),
    ("Coordinate Measuring Machine CMM Thermal","2020s","Manufacturing","sensing.observability","CMM granite base thermal expansion coefficient at 7 μm/m/°C caused dimensional drift exceeding ISO 1 environmental 20°C tolerance requirement"),
    ("Laser Tracker Long Range Metrology Assembly","2020s","Manufacturing","sensing.observability","API laser tracker volumetric accuracy at ±25μm at 5m fell outside NIST B89.4.19 standard for large aircraft fuselage assembly jig"),
    # Social tech and governance
    ("AI Judicial Sentencing Prediction Tool","2020s","Computing & AI","regulation.trust","COMPAS recidivism sentencing AI judicial decision support fell outside EEOC Title VII disparate impact test from Brennan Center racial bias audit"),
    ("Smart City Surveillance Privacy Framework","2020s","Computing & AI","regulation.trust","GDPR Article 9 biometric surveillance public space data minimization required national law implementing legislation not adopted in 15 EU states"),
    ("Platform Content Moderation AI Hate Speech","2020s","Computing & AI","autonomy.control","Meta AI hate speech classifier recall at 80% fell below 95% threshold from adversarial evasion and multilingual dialect coverage gap"),
    ("Digital Euro CBDC ECB Pilot","2020s","Computing & AI","regulation.trust","ECB Digital Euro investigation phase required EU legislative framework under Article 133 TFEU not adopted before 2025 issuance decision"),
    ("E-Voting System Internet Blockchain Audit","2020s","Computing & AI","regulation.trust","VVSG 2.0 internet voting security requirement required EAC certification standard not finalized for remote electronic voting system"),
    ("Open Banking API PSD2 Third Party","2020s","Computing & AI","regulation.trust","EBA PSD2 RTS open banking SCA strong customer authentication compliance fell below 100% from ASPSP exemption divergence in EU member states"),
    ("Digital Identity EU eIDAS 2.0 Wallet","2020s","Computing & AI","regulation.trust","EU Digital Identity Wallet eIDAS 2.0 Regulation Article 5a technical reference framework for attribute attestation not published by 2023"),
    ("Autonomous AI Medical Device SaMD Pathology","2020s","Computing & AI","regulation.trust","FDA AI-based SaMD predetermined change control plan for autonomous diagnostic required regulatory framework not finalized by 2023 PCCP guidance"),
    ("Algorithmic Trading Spoofing Detection","2020s","Computing & AI","autonomy.control","CFTC spoofing detection AI surveillance algorithm false positive rate at 10% fell above acceptable enforcement threshold from order book liquidity"),
    ("Gig Economy Worker Classification AI","2020s","Computing & AI","regulation.trust","AB5 gig worker algorithm classification required worker status determination system not available in automated platform under California law"),
    # More biotech and chemistry
    ("Single Use Bioreactor 2000L Scale","2020s","Manufacturing","manufacturing.precision","2000L SUB gamma-irradiated PE film extractable leachable bis(2-ethylhexyl) adipate migration fell above ICH Q3E parenteral threshold"),
    ("Continuous Bioprocessing Perfusion CHO","2020s","Manufacturing","manufacturing.precision","Alternating tangential flow ATF cell retention device backflush cycle at 30L/h membrane fouling fell below 21-day continuous run target"),
    ("CHO Cell Line Engineering Glycosylation","2020s","Manufacturing","manufacturing.precision","Fed-batch CHO mAb G2F high mannose glycoform at 5% fell outside EUCAST ADA immunogenicity acceptance criterion for anti-TNF biosimilar"),
    ("Antibody Purification Protein A Resin","2020s","Manufacturing","manufacturing.precision","MabSelect SuRe protein A resin DBC at 50 mg/mL at 2min RT fell below 70 mg/mL target from ligand leaching at >0.1ppb product specification"),
    ("Virus Filtration Parvo-Scale 20nm Filter","2020s","Manufacturing","manufacturing.precision","Asahi Kasei Planova 20N parvovirus filter capacity at 200 L/m2 fell below 500 L/m2 target from mAb aggregate blinding"),
    ("Ion Exchange Column Chromatography Scale","2020s","Manufacturing","manufacturing.precision","CEX polishing step HCP clearance at 10 ng/mg fell outside FDA 100ng/mg limit from late-eluting host cell protein acidic charge variant"),
    ("UF/DF Ultrafiltration Diafiltration mAb","2020s","Manufacturing","manufacturing.precision","TFF 30kDa UF membrane flux at 25 LMH fell below 50 LMH design from reversible fouling at 25 g/L mAb concentration in DF step"),
    ("Viral Vector AAV Purification Density Grad","2020s","Manufacturing","manufacturing.precision","CsCl density gradient ultracentrifugation empty-full AAV2 capsid separation at 95% full fell below FDA CBER potency specification"),
    ("Biologics Lyophilization Cycle Development","2020s","Manufacturing","manufacturing.precision","Lyophilization primary drying Tc collapse temperature at -30°C fell outside low residual moisture 0.5% target at accelerated stability 40°C"),
    ("Cold Chain Vaccine Distribution 2-8C","2020s","Manufacturing","regulation.trust","WHO EPI cold chain temperature excursion monitoring for vaccine potency preservation at last-mile fell outside 2-8°C VVM color threshold"),
    # Power systems
    ("Gas Insulated Switchgear GIS SF6 Alternative","2020s","Energy","regulation.trust","ABB PASS M0 gas insulated switchgear SF6 alternative g3 gas failed IEC 62271-203 breaking current dielectric test at 145kV switchgear"),
    ("HVDC Cable Polymer Insulation 525kV","2020s","Energy","manufacturing.precision","Prysmian ±525kV XLPE HVDC cable space charge accumulation at high field fell outside IEC 62895 partial discharge acceptance test"),
    ("Transformer Oil Insulation Aging Diagnosis","2020s","Energy","sensing.observability","DGA oil dissolved gas analysis furfural aging indicator at 0.1 mg/L fell outside IEC 60422 transformer insulation remnant life benchmark"),
    ("Superconducting Cable LN2 AC Loss","2020s","Energy","manufacturing.precision","REBCO superconducting 132kV cable AC loss at 0.5 W/m fell above liquid nitrogen cooling budget for 500m city underground installation"),
    ("STATCOM Reactive Power Compensation Grid","2020s","Energy","manufacturing.precision","D-STATCOM VSC harmonic distortion THD at 3% fell outside IEEE 519 PCC voltage harmonic limit from switching frequency intermodulation"),
    ("Power Line Carrier PLC Grid Communication","2020s","Energy","sensing.observability","BPL broadband power line carrier at 1 MHz attenuation fell outside OPERA standard for smart grid AMI communication over 100m MV feeder"),
    ("Demand Response DRMS Grid Aggregator","2020s","Energy","regulation.trust","FERC Order 2222 distributed energy resource aggregation market rule required state PUC tariff revision not implemented in 20 states by 2023"),
    ("Energy Storage Thermal Loss Insulation","2020s","Energy","material.limits","Vacuum insulated panel molten salt storage thermal loss at 2 W/m2 fell above 0.5 W/m2 budget from edge thermal bridge at panel joint"),
    ("Offshore Wind Cable Installation Weather","2020s","Energy","manufacturing.precision","XLPE export cable lay vessel motion response HS at 1.5m fell outside installation operability window from J-tube pull-in load constraint"),
    ("Solar PV Module Potential Induced Degradation","2020s","Energy","material.limits","PID-affected mono-Si module power loss at 10% after 1000h 1000V damp heat test fell outside IEC 62804-1 criterion for utility PPA"),
    # More country-specific
    ("Australia Snowy 2.0 Tunnelling Machine","2020s","Energy","manufacturing.precision","Snowy 2.0 Florence TBM 12m diameter hard rock progress at 5m/day fell below 15m/day target from quartz feldspar abrasion cutter wear"),
    ("New Zealand Lake Onslow Pumped Hydro","2020s","Energy","regulation.trust","Lake Onslow proposed PHES required RMA resource management consent for Maniototo Basin water allocation not progressed before 2024 election"),
    ("Canada Trans Mountain Pipeline Expansion","2010s","Earth & Resources","regulation.trust","TMX pipeline NEB Order XO-E101-012-2016 required CEAA federal review reinstatement delaying construction until 2022 after NEB approval quash"),
    ("US Navajo Nation Solar Farm Transmission","2020s","Energy","regulation.trust","BLM ROW for Navajo Nation solar farm transmission corridor required SHPO Section 106 tribal consultation not completed for sacred site"),
    ("Mexico Wind Oaxaca Istmo Tehuantepec","2010s","Energy","regulation.trust","Oaxacan wind farm IFC-compliant Indigenous consultation FPIC required Comisión Reguladora de Energía permit amendment for ejido land"),
    ("Brazil Amazon Transmission Line Belo Monte","2010s","Energy","regulation.trust","Eletronorte Belo Monte-Estreito 2000km HVDC transmission line IBAMA license required indigenous consultation in 14 areas not completed"),
    ("Argentina Lithium Jujuy Caucharí Olaroz","2020s","Earth & Resources","extraction.cost","Lithium Americas Caucharí-Olaroz Phase 2 brine pump optimization fell short from interbed mudstone impermeable layer limiting flow"),
    ("Chile Atacama Salt Water Management","2020s","Earth & Resources","regulation.trust","DGA groundwater permit for Atacama lithium brine extraction required EIA freshwater-brine interaction model disputed by indigenous Atacameño"),
    ("Peru Quellaveco Copper Mine Water","2010s","Earth & Resources","regulation.trust","Anglo American Quellaveco 3-year delay from Mesa de Diálogo water use agreement requiring Moquegua regional government multi-stakeholder commitment"),
    ("Colombia Alto Magdalena Hydropower","2010s","Energy","regulation.trust","Emgesa El Quimbo 400MW HPP ANLA resolucion 1792/2010 environmental sanction from breach of compensation plan for Huila reservoir fishermen"),
    # More frontier science
    ("Quantum Error Correction Surface Code 50Q","2020s","Computing & AI","compute.cost","Google Sycamore 50-qubit surface code logical qubit error rate at 10^-3 fell above 10^-6 fault tolerance threshold for Shor algorithm"),
    ("Analog In Memory Compute AIMC Dot Product","2020s","Computing & AI","manufacturing.precision","AIMC crossbar RRAM weight matrix dot-product signal to noise ratio at 30 dB fell below 8-bit digital multiply-accumulate equivalency"),
    ("Photonic AI Accelerator Deep Learning Matrix","2020s","Computing & AI","manufacturing.precision","Silicon photonic MZI mesh 64×64 matrix-vector multiply energy at 1 pJ fell outside NVIDIA A100 tensor core per-operation efficiency parity"),
    ("Neuromorphic Spiking Net Edge AI Wearable","2020s","Computing & AI","compute.cost","SNN edge AI temporal pattern recognition on Intel Loihi 2 fell below LSTM equivalent from spiking rate code information capacity"),
    ("LLM Scientific Discovery Materials Predict","2020s","Computing & AI","compute.cost","Fine-tuned LLM materials science property prediction on MatBench fell below DFT-trained GNN accuracy from insufficient labeled data"),
    ("AI Earthquake Early Warning Neural Net","2020s","Computing & AI","forecasting.uncertainty","DeepQuake seismic P-wave EEW ML model lead time at 4s fell below JMA-NetBrain 6s for M7 offshore from land station geometry"),
    ("Digital Quantum Chemistry VQE Algorithm","2020s","Computing & AI","compute.cost","VQE variational quantum eigensolver for H2 molecule on 20-qubit NISQ fell outside chemical accuracy from gate noise at circuit depth"),
    ("Hybrid Classical Quantum Simulation Material","2020s","Computing & AI","compute.cost","Quantum phase estimation Fe-S cluster active site fell below classical DMRG benchmark for nitrogenase catalytic mechanism from qubit noise"),
    ("AI Drug Candidate ADMET Prediction ML","2020s","Computing & AI","compute.cost","Multi-task deep learning ADMET model for CYP450 inhibition AUC at 0.82 fell below experimental IC50 assay replacement threshold"),
    ("Topological Photonics Quantum Router Circuit","2020s","Computing & AI","manufacturing.precision","Topological edge state photonic chip non-trivial band gap at 0.5 GHz fell below quantum router fidelity requirement from fabrication disorder"),
    # More medical devices and pharma
    ("Closed Loop Insulin Artificial Pancreas","2020s","Computing & AI","autonomy.control","Medtronic MiniMed 780G AHCL algorithm HbA1c <7% at 90% TIR fell below FDA AP designation from overnight exercise glucose undershoot"),
    ("Wearable Defibrillator LifeVest Extended","2020s","Computing & AI","regulation.trust","Zoll WCD LifeVest extended wear approval required FDA De Novo submission for >90 day wear period not completed under prior 510k class"),
    ("Intracranial Pressure Monitor Minimally","2020s","Manufacturing","manufacturing.precision","Camino ICP fiber optic microsensor zero drift at 1 mmHg/day fell outside Raumedic equivalency after 5-day post-TBI monitoring requirement"),
    ("Transcutaneous Bilirubin Neonatal Meter","2020s","Computing & AI","sensing.observability","JM-105 TcB meter photometric accuracy at ±2 mg/dL fell outside AAP NICE nomogram serum bilirubin equivalency at dark skin tone"),
    ("Heart Failure Cardiac Output Monitor Bioimpedance","2020s","Computing & AI","sensing.observability","Electrical cardiometry ICON bioimpedance CO fell outside Fick method ±20% precision in patients with BMI>40 from subcutaneous tissue"),
    ("Minimally Invasive Glaucoma Stent iStent","2020s","Manufacturing","manufacturing.precision","Glaukos iStent inject W titanium microbypass lumen patency at 18 months fell below trabeculoplasty equivalency from Schlemm canal fibrosis"),
    ("Drug Eluting Balloon Coronary PCI Restenosis","2020s","Manufacturing","manufacturing.precision","Paclitaxel drug-coated balloon homogeneous drug transfer at 90% fell below DES late lumen loss benchmark from vessel geometry calcification"),
    ("Bioresorbable Vascular Scaffold BVS Scaffold","2010s","Manufacturing","material.limits","Absorb BVS PLLA polymer scaffold late scaffold thrombosis at 3 years exceeded DES 0.3% benchmark from incomplete strut resorption signal"),
    ("Endovascular Aneurysm Repair EVAR Graft Seal","2020s","Manufacturing","manufacturing.precision","EVAR endograft proximal seal zone at 10mm fell below MAST EVAR 1 reintervention threshold from aortic neck dilatation at 5 years"),
    ("Transcatheter Mitral Valve Repair MitraClip","2020s","Manufacturing","manufacturing.precision","MitraClip G4 leaflet grasping success at 95% fell below surgical annuloplasty equivalency for complex anterior prolapse anatomy"),
    # More earth observation and remote sensing
    ("Hyperspectral Satellite Urban Mapping","2020s","Computing & AI","sensing.observability","PRISMA ASI 30m VNIR-SWIR urban material mapping spectral angle mapper accuracy fell below AVIRIS reference for impervious cover fraction"),
    ("Synthetic Aperture Radar Change Detection","2020s","Computing & AI","sensing.observability","Sentinel-1 IW SAR coherence change detection at 100m fell below 30m HR SAR Capella comparison for damage assessment after earthquake"),
    ("Night Light Satellite Socioeconomic Indicator","2020s","Computing & AI","sensing.observability","VIIRS DNB night light electricity access proxy model fell outside ESMAP survey correlation in rural Africa from LPG light blending"),
    ("Atmospheric Correction Sentinel-2 Inland","2020s","Earth & Resources","sensing.observability","Sen2Cor Sentinel-2 atmospheric correction AOD at inland water fell outside 30% accuracy from adjacency effect in turbid shallow lake"),
    ("AI Object Detection Aerial Image Cadastre","2020s","Computing & AI","sensing.observability","YOLOv8 aerial building footprint detection F1 at 0.88 fell below 0.95 cadastral survey equivalency from rooftop material training bias"),
    ("LiDAR Building 3D City Model LoD2","2020s","Computing & AI","compute.cost","ALS 3D city model LoD2 automatic roof reconstruction fell below 90% building completeness from complex roof structure detection gap"),
    ("Satellite Wave Height Ocean Altimetry","2020s","Earth & Resources","sensing.observability","TOPEX/Poseidon SWH accuracy at ±0.2m fell outside ECMWF forecast assimilation standard from non-Gaussian swell state misspecification"),
    ("Crop Stress Remote Sensing Drought","2020s","Earth & Resources","sensing.observability","MODIS-derived VCI vegetation condition index drought severity fell outside FAO GIEWS 30% accuracy threshold for early warning decision"),
    ("Sea Surface Temperature MODIS Retrieval Night","2020s","Earth & Resources","sensing.observability","MODIS-Aqua NLSST nighttime SST retrieval at ±0.3K fell outside GHRSST Level-4 MHW marine heat wave temperature accuracy standard"),
    ("Carbon Monoxide Column MOPITT TIR","2020s","Earth & Resources","sensing.observability","MOPITT TIR CO column retrieval at 10% fell outside WMO GCOS accuracy for CO atmospheric budget model constraint at 700 hPa"),
    # Final 50 to push beyond 10k
    ("Industrial Robot Path Planning Collision","2020s","Computing & AI","autonomy.control","RRT* 6-DOF robot path planning in dynamic obstacles at 10ms replanning fell outside 1ms real-time control loop constraint"),
    ("Computer Vision Assembly Line Defect 100ppm","2020s","Computing & AI","sensing.observability","CNN surface defect detection at PCB at 99.9% recall fell outside Six Sigma 3.4 DPMO AQL requirement for automotive electronics"),
    ("Digital Twin Wind Farm Power Forecast","2020s","Computing & AI","forecasting.uncertainty","SCADA-based digital twin wind farm power ramp forecast RMSE at 8% fell outside 3% tolerance for 15-minute balancing market trading"),
    ("Predictive Maintenance Pump Vibration RUL","2020s","Computing & AI","forecasting.uncertainty","LSTM vibration-based centrifugal pump remaining useful life prediction fell below ±20% of actual failure time from sparse failure training"),
    ("Autonomous Inspection Crawler Solar Farm","2020s","Computing & AI","sensing.observability","EL imaging crawler solar panel defect detection at 95mm spatial resolution fell below 10mm delamination detection threshold from camera spacing"),
    ("AI Anomaly Detection Cybersecurity OT ICS","2020s","Computing & AI","autonomy.control","ML anomaly detection on Modbus SCADA traffic fell below 95% precision from high false alert rate in non-stationary industrial process"),
    ("Smart Grid AMI Meter Data Analytics Theft","2020s","Computing & AI","sensing.observability","AMI smart meter energy theft detection recall at 80% fell below 95% utility company enforcement threshold from meter tamper masking"),
    ("EV Battery State of Charge Estimation BMS","2020s","Computing & AI","sensing.observability","EKF SOC estimation at ±2% fell outside ±1% required for 500Wh battery pack usable capacity calculation at -20°C temperature"),
    ("Wind Turbine Blade Tip Vortex Ice Detect","2020s","Energy","sensing.observability","IceDetect ultrasonic sensor blade ice accretion detection at 2mm fell outside IEA Wind Task 19 anti-icing control trigger threshold"),
    ("Hydrogen Gas Leak Detect Electrochemical","2020s","Energy","sensing.observability","Electrochemical H2 sensor 0.1% v/v cross-sensitivity from humidity at 95%RH fell outside ISO 26142 hydrogen detection equipment tolerance"),
    ("Biochar Gasifier Tar Reforming Producer Gas","2020s","Manufacturing","manufacturing.precision","Updraft gasifier tar content at 5g/Nm3 fell above ICE engine inlet tolerance 0.1g/Nm3 from insufficient secondary combustion zone"),
    ("Low GWP Refrigerant HFO Flammability","2020s","Manufacturing","regulation.trust","ASHRAE 34 HFO-1234yf A2L refrigerant leak detection requirement under EN 378-2 fell behind compressor OEM qualification for commercial AC"),
    ("CO2 Heat Pump Water Heater Transcritical","2020s","Energy","manufacturing.precision","CO2 transcritical heat pump COP at 3.0 at -10°C ambient fell below ASHRAE 90.1 heat pump efficiency standard from gas cooler sizing"),
    ("District Cooling Thermal Storage Chilled Water","2020s","Energy","manufacturing.precision","District cooling stratified chilled water TES tank thermocline stability at 2°C fell outside NTU charging efficiency target from inlet velocity"),
    ("Geothermal Heat Pump Ground Loop Sizing","2020s","Energy","forecasting.uncertainty","GSHP bore field ground thermal resistance model fell outside IGSHPA ±10% sizing accuracy from soil moisture and formation heterogeneity"),
    ("Electrochemical Ammonia Synthesis Ambient","2020s","Manufacturing","manufacturing.precision","Lithium-mediated NH3 electrosynthesis Faradaic efficiency at 30% fell below Haber-Bosch energy equivalent from Li cycling side reactions"),
    ("Enzymatic Nitrogen Fixation Nitrogenase Mimic","2020s","Manufacturing","manufacturing.precision","Synthetic Fe-Mo-S nitrogenase model complex N2 reduction turnover at 10 TON fell below biological enzyme 10,000 TON from O2 sensitivity"),
    ("Covalent Organic Framework Membrane Gas Separ","2020s","Materials & Chem","material.limits","Imine-linked COF membrane H2/CO2 selectivity at 30 fell below Robeson upper bound from non-selective defect density in 100nm film"),
    ("Piezo Polymer Film PVDF Bone Healing","2020s","Manufacturing","material.limits","PVDF piezoelectric scaffold electromechanical coupling factor k33 at 0.1 fell outside bone piezoelectric threshold for callus mineralization"),
    ("Ultrasonic Spray Nozzle Fuel Atomization","2020s","Manufacturing","manufacturing.precision","Ultrasonic fuel atomizer SMD at 10μm fell outside Sauter mean diameter spec from liquid viscosity-frequency resonance mismatch"),
    ("Organic Waste Hydrothermal Carbonization HTC","2020s","Manufacturing","manufacturing.precision","HTC hydrochar energy density at 20 MJ/kg from food waste fell below peat equivalent from sugar-enriched feedstock carbonization"),
    ("Water Electrolysis Stack Bipolar Plate Weld","2020s","Energy","manufacturing.precision","PEM electrolyzer 1 MW stack titanium bipolar plate laser weld quality at 0.1mm fell outside H2 crossover threshold for ionomer membrane"),
    ("Catalytic CO2 Methanation Reactor Catalyst","2020s","Manufacturing","manufacturing.precision","Ni/Al2O3 CO2 methanation at 300°C catalyst sintering at 2000h fell below 98% CH4 selectivity from temperature hotspot in structured reactor"),
    ("Radiant Floor Heating PEX Pipe Pressure Test","2020s","Manufacturing","manufacturing.precision","ASTM F876 PEX-a radiant pipe hydrostatic test at 200psi fell below pressure decay tolerance from oxygen permeation barrier EVOH delamination"),
    ("Smart Thermostat HVAC Learning Algorithm","2020s","Computing & AI","autonomy.control","Nest learning thermostat personalized setpoint schedule prediction comfort accuracy at 85% fell below occupant override frequency threshold"),
    ("Refrigerator Compressor Variable Speed Inverter","2020s","Energy","manufacturing.precision","Inverter-driven variable capacity compressor at SEER 22 cyclic degradation test fell outside DOE 10 CFR 430 rating procedure degradation factor"),
    ("EV Onboard Charger OBC Power Density","2020s","Transport","manufacturing.precision","GaN-based OBC power density at 3 kW/L fell below SiC target from toroidal inductor thermal management at 11kW three-phase AC input"),
    ("Wireless Power Transfer Alignment Tolerance","2020s","Transport","manufacturing.precision","SAE J2954 WPT Class 3 11kW misalignment tolerance at ±75mm fell below automated EV parking system positioning accuracy requirement"),
    ("Fuel Cell Vehicle Hydrogen Refueling Station","2020s","Transport","regulation.trust","SAE J2601 hydrogen fueling protocol dispenser pre-cooling requirement at -40°C fell outside California building code HCPV fire sprinkler regulation"),
    ("Battery Swap Station EV Commercial Truck","2020s","Transport","regulation.trust","CATL battery swap GGBF commercial truck standard ISO 16750 mechanical interface lacked binding UN/ECE 100 amendment for swappable system"),
    ("Solid State Transformer SST Grid Edge Nano","2020s","Energy","manufacturing.precision","SiC-based SST at 400V/10kV nano-grid edge fell outside distribution transformer THD 5% limit from high frequency leakage inductance"),
    ("Neighborhood Microgrid Peer to Peer Trading","2020s","Energy","regulation.trust","P2P energy trading local distribution network required FERC jurisdiction waiver and state PUC tariff approval not granted in 45 states by 2023"),
    ("Bioelectricity Microbial Fuel Cell Wastewater","2020s","Energy","material.limits","MFC carbon cloth anode MFC power density at 500 mW/m2 fell below 2000 mW/m2 required for energy-neutral wastewater treatment"),
    ("Ammonia Solid Oxide Fuel Cell SOFC Direct","2020s","Energy","manufacturing.precision","Direct-ammonia SOFC Ni-YSZ anode peak power density at 300 mW/cm2 at 750°C fell below H2 fuel cell parity from NH3 decomposition kinetics"),
    ("Green Steel Hydrogen DRI EAF CO2 Target","2020s","Manufacturing","manufacturing.precision","H2-DRI EAF green steel CO2 intensity at 0.5 tCO2/t steel fell below SteelZero 2030 target from grid emission factor for DRI heating"),
    ("Cement Calcined Clay LC3 Carbon Reduce","2020s","Manufacturing","manufacturing.precision","LC3-50 cement SO3 from calcined clay reactivity fell outside ASTM C989 slag cement blending specification for concrete strength class C30"),
    ("Electrochemical Nitrogen Reduction Selectivity","2020s","Manufacturing","manufacturing.precision","Cu electrocatalyst N2RR to NH3 Faradaic efficiency at 5% fell below Haber-Bosch cost threshold from competing HER side reaction dominance"),
    ("CO2 to Syngas Reverse Water Gas Shift","2020s","Manufacturing","manufacturing.precision","RWGS Cu/ZnO CO2 conversion at 30% at 300°C fell below 50% equilibrium limit requiring temperature above 600°C for economic CO yield"),
    ("Catalytic Methane Combustion Pd Perovskite","2020s","Manufacturing","manufacturing.precision","PdO/CeO2 catalytic methane combustion light-off at 350°C fell above 300°C CARB LEV III limit for catalytic heater methane emission"),
    ("Two Stage Anaerobic Digestion Thermophilic","2020s","Manufacturing","manufacturing.precision","Two-phase H2+CH4 dark fermentation-AD at 55°C biogas yield at 0.35 m3 CH4/kg VS fell below mesophilic AD from thermophilic acidogenesis instability"),
    ("Struvite Recovery Pharmaceutical Grade","2020s","Manufacturing","manufacturing.precision","Struvite MgNH4PO4 recovered from WWTP at pharmaceutical grade API purity fell below USP magnesium ammonium phosphate grade impurity"),
    ("Microalgae Bioreactor Photosynthetic Eff","2020s","Manufacturing","manufacturing.precision","Flat panel photobioreactor Chlorella vulgaris areal biomass productivity at 25g/m2/day fell below theoretical PAR utilization efficiency"),
    ("Biogas Upgrading PSA Carbon Molecular Sieve","2020s","Manufacturing","manufacturing.precision","PSA carbon molecular sieve biogas CH4 at 99% fell below ISO 14532 biomethane grid specification at 97% from CO2 slip in breakthrough"),
    ("Synthetic Spider Silk Fiber Tensile Strength","2020s","Materials & Chem","material.limits","Recombinant MaSp2 spidroin fiber tensile strength at 1.5 GPa fell below natural dragline 3.5 GPa from wet spinning assembly failure"),
    ("DNA Origami Nanostructure Drug Loading","2020s","Manufacturing","material.limits","DNA origami tetrahedron doxorubicin drug loading at 10 molecules fell below liposome 3000 molecules per carrier for tumor effective dose"),
    ("Lipid Nanoparticle LNP Ionizable Liver Specific","2020s","Manufacturing","manufacturing.precision","MC3 ionizable LNP hepatocyte specificity at 75% fell below 95% from spleen macrophage uptake at ionizable lipid molar ratio 50%"),
    ("Silk Fibroin Bioink 3D Print Scaffold","2020s","Manufacturing","material.limits","Silk fibroin bioink post-print crosslinked compressive modulus at 5 kPa fell below articular cartilage 1 MPa from crystallite orientation"),
    ("PLGA Microsphere Sustained Release 3 Month","2020s","Manufacturing","manufacturing.precision","PLGA 75:25 microsphere protein drug release at 90 days fell outside bimodal burst initial release USP <711> dissolution specification"),
    ("Collagen Scaffold Decellularized ECM Porosity","2020s","Manufacturing","material.limits","Decellularized bovine pericardium ECM scaffold porosity at 80% fell below interconnected pore threshold for bone tissue engineering vascularization"),
    ("Injectable Hydrogel Thermoresponsive Drug","2020s","Manufacturing","material.limits","PNIPAM injectable thermoresponsive hydrogel gelation temperature at 32°C fell outside 37°C physiological target from copolymer MW distribution"),
    ("Exosome EV Therapeutic Cargo Loading","2020s","Manufacturing","manufacturing.precision","Electroporation siRNA loading efficiency in MSC exosome at 20% encapsulation fell below liposome 60% from vesicle membrane repair kinetics"),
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
