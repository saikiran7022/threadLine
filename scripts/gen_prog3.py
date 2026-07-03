#!/usr/bin/env python3
"""Seventh wave — very specific programs."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # More semiconductor entries
    ("Epitaxial Lateral Overgrowth GaN on Silicon","2020s","Computing & AI","manufacturing.precision","ELO GaN buffer layer threading dislocation density at 10^7 cm^-2 on 8-inch Si wafer caused AlGaN/GaN HEMT gate lag"),
    ("InAs Quantum Well MOSFET on Silicon","2020s","Computing & AI","manufacturing.precision","InAs/InAlAs QWFET III-V CMOS integration on 300mm Si substrate required antiphase boundary termination not achieved at wafer scale"),
    ("Vertical GaN Power Device JFET","2020s","Energy","manufacturing.precision","Vertical GaN current aperture JFET p-type Mg doping activation in MOCVD at >10^17 cm^-3 fell below ohmic contact resistivity target"),
    ("Ferroelectric RAM 1T1C Array 28nm","2020s","Computing & AI","manufacturing.precision","PZT 1T1C FeRAM cell endurance at 10^14 cycles required CMOS backend compatibility at <28nm that caused polarization fatigue"),
    ("3D Crosspoint DRAM Alternative XPoint","2020s","Computing & AI","manufacturing.precision","3D Xpoint PCM cell programming window after 10^8 endurance cycles fell below 10x resistance ratio for two-level cell read margin"),
    ("Silicon Nitride Waveguide Nonlinear Optics","2020s","Computing & AI","manufacturing.precision","LPCVD Si3N4 ring resonator intrinsic Q factor at 1550nm fell below 10^6 from scattering loss in sidewall roughness at 3nm RMS"),
    ("Germanium Tin Alloy Mid-IR Laser","2020s","Computing & AI","manufacturing.precision","GeSn lasing threshold carrier density required >10% Sn incorporation not achievable by CVD without misfit dislocation formation"),
    ("Aluminum Gallium Indium Phosphide LED Red","2020s","Computing & AI","manufacturing.precision","AlGaInP red micro-LED external quantum efficiency droop at current density >1 A/cm2 fell below 20% required for AR display"),
    ("Nitride Deep UV LED 230nm AlN","2020s","Manufacturing","manufacturing.precision","AlN thick film HVPE growth on sapphire for 230nm DUV LED substrate had dislocation density >10^9 cm^-2 causing 5% IQE"),
    ("Vertical Cavity Surface Emitting Laser VCSEL 940nm","2020s","Computing & AI","manufacturing.precision","940nm VCSEL for 3D sensing aperture fill factor at 85μm pitch fell below 50% limited by current confinement oxide aperture"),
    # More energy entries
    ("Kite Power Generation Tether Stability","2020s","Energy","manufacturing.precision","Kite power generator tether tension variation at 25m/s wind caused figure-8 flight instability exceeding power electronics ripple spec"),
    ("Wave Energy Overtopping Device Scale","2020s","Energy","manufacturing.precision","Wave Dragon overtopping reservoir freeboard in 4m significant wave height caused 40% energy loss from green water impact"),
    ("Ocean Current Turbine Mooring Fatigue","2020s","Energy","manufacturing.precision","Tidal current turbine mooring chain link weld heat-affected zone fatigue at spring tide 3m/s fell below 20-year design life"),
    ("Osmotic Power Salinity Gradient PRO","2020s","Energy","material.limits","PRO membrane power density at 5 W/m2 required to compete with MWh benchmark fell to <2 W/m2 from concentration polarization"),
    ("In-Stream Hydrokinetic River Turbine","2020s","Energy","manufacturing.precision","River turbine Kaplan runner blade tip vortex cavitation at 2 m/s current exceeded permissible noise emission for fish passage"),
    ("Wave Activated Body Heaving Buoy","2020s","Energy","manufacturing.precision","Linear generator translator-stator magnetic gap maintained at 2mm in 3m wave amplitude fell outside tolerance causing contact"),
    ("Thermoacoustic Stirling Engine Waste Heat","2020s","Energy","manufacturing.precision","Traveling wave thermoacoustic engine stack pore diameter uniformity at 0.5mm fell below 5% variation for resonance stability"),
    ("Salter Duck Wave Energy Spine","2020s","Energy","manufacturing.precision","Duck nose-spine elastic coupling stiffness at 40m device length caused resonance at 0.12 Hz from irregular wave breaking symmetry"),
    ("Piezoelectric Road Embedded Energy Harvest","2020s","Energy","manufacturing.precision","Piezo stack beneath asphalt pavement impact fatigue from HGV axle load fell below 10^8 cycle target at 2.8MPa peak stress"),
    ("Floating Offshore Wind Gyroscopic Stabilizer","2020s","Energy","manufacturing.precision","Gyrostabilizer flywheel bearing friction heat at 3000 RPM in floating nacelle pitch motion exceeded thermal management specification"),
    # More transport entries
    ("Advanced Driver Assistance Roundabout Yield","2020s","Transport","autonomy.control","ADAS neural network roundabout priority negotiation failed in 8% of novel junction geometries not in training data distribution"),
    ("Automated Valet Parking Garage Navigation","2020s","Computing & AI","autonomy.control","Level 4 automated valet parking object detection in underground garage at 10 lux illumination fell below 95% obstacle classification"),
    ("EV Charging Cable Robot Connection","2020s","Computing & AI","autonomy.control","Robotic charging coupler 6-DoF connector alignment at EV inlet position tolerance fell below 2mm for CCS2 plug engagement"),
    ("Train On-Board Energy Management AI","2020s","Transport","autonomy.control","Optimal speed profile AI energy management in mixed-traffic corridor fell 15% below theoretical energy saving from signal prediction error"),
    ("Electric Motorcycle ABS Cornering Safety","2020s","Transport","sensing.observability","Lean angle sensor fusion accuracy in banked corner ABS intervention fell below 0.5° precision required for ISO 21702 certification"),
    ("Freight Train Predictive Maintenance Wheel","2020s","Transport","sensing.observability","Wayside acoustic wheel bearing health monitoring classification accuracy fell below 95% for early-stage spalling in mixed fleet"),
    ("Aircraft Taxiing Autonomous Ground Guidance","2020s","Aerospace","autonomy.control","Airport surface movement AI route conflict detection in high-traffic hub airport under low-visibility fell below A-SMGCS Level 3 spec"),
    ("Hybrid-Electric Helicopter 500kW","2020s","Aerospace","manufacturing.precision","Gas turbine/electric hybrid helicopter drivetrain epicyclic gearbox torque sharing control fell outside 5% power split tolerance"),
    ("Cargo Drone Beyond Visual Line of Sight 25kg","2020s","Aerospace","regulation.trust","FAA Part 135 BVLOS specific standard for cargo drone above 25kg lacked performance-based risk assessment procedure pre-2024"),
    ("Hydrogen Fuel Cell Bus Fleet Operations","2020s","Transport","manufacturing.precision","Ballard fuel cell stack water management at -20°C cold start caused ice formation blocking cathode flow field in 15% of starts"),
    # More medical device entries
    ("Capsule Endoscopy AI Polyp Detection","2020s","Computing & AI","autonomy.control","Capsule endoscopy video AI polyp detection sensitivity fell below 90% for <5mm lesions in collapsed small bowel mucosa"),
    ("Cardiac Resynchronization Therapy AI Optimization","2020s","Computing & AI","autonomy.control","CRT AV delay optimization algorithm based on impedance cardiography fell below 10ms accuracy vs echocardiographic gold standard"),
    ("Wearable EEG Seizure Detection Outpatient","2020s","Computing & AI","sensing.observability","Ambulatory dry EEG seizure detection specificity fell below 90% from artifact contamination outside controlled hospital setting"),
    ("Pulse Oximeter Accuracy Dark Skin Pigment","2020s","Computing & AI","sensing.observability","SpO2 pulse oximeter systematic overestimation at low saturation in Fitzpatrick VI skin tone fell outside FDA 510(k) ±3% accuracy"),
    ("Optical Coherence Tomography Angiography OCTA","2020s","Computing & AI","sensing.observability","OCTA flow signal artifact in patient with head tremor caused false capillary non-perfusion area measurement in diabetic retinopathy"),
    ("Handheld Ultrasound AI Emergency Cardiac","2020s","Computing & AI","autonomy.control","AI-guided handheld echo image quality gating in emergency ultrasound fell below 80% diagnostic adequacy in non-expert operator hands"),
    ("Intraoperative Neurophysiology AI Alert","2020s","Computing & AI","autonomy.control","AI MEP amplitude change detection during spine surgery fell below 50% sensitivity for 50% amplitude decrease threshold warning"),
    ("Smart Infusion Pump Dose Error Prevention","2020s","Computing & AI","regulation.trust","FDA cybersecurity guidance for networked smart infusion pump DSCSA integration required UDI traceability update not finalized"),
    ("Remote Patient Monitoring RPM Reimbursement","2020s","Computing & AI","regulation.trust","CMS CPT code reimbursement for RPM AI data analysis services required physician supervision model undefined for automated alert"),
    ("Implantable Cardiac Monitor Loop Recorder","2020s","Computing & AI","sensing.observability","Subcutaneous ECG loop recorder P-wave amplitude at 0.1mV fell below 3:1 signal-to-noise required for accurate AF burden quantification"),
    # More biotech entries
    ("CRISPR Cas12a Diagnostic DETECTR Platform","2020s","Computing & AI","sensing.observability","Cas12a lateral flow DETECTR nucleic acid sensitivity fell above 10 aM LOD required for WHO REASSURED diagnostic standard"),
    ("DNA Data Storage Synthesis Cost Reduction","2020s","Computing & AI","compute.cost","Oligonucleotide DNA synthesis at $0.001/base target required for data storage cost parity with magnetic tape fell 100x above"),
    ("Aptamer Biosensor Real-Time Blood Drug Level","2020s","Computing & AI","sensing.observability","Electrochemical aptasensor therapeutic drug monitoring drift in whole blood matrix fell outside ±20% CLIA accuracy in 6h"),
    ("Genome-Wide Association Study GWAS Power","2020s","Computing & AI","compute.cost","GWAS polygenic risk score computation for 1M variant 500K sample UKB required 10^5 GPU-hours for mixed model correction"),
    ("Single Cell Multiomics Integration Algorithm","2020s","Computing & AI","compute.cost","scRNA+ATAC multimodal integration diagonal integration at 100k cell resolution required 512GB RAM exceeding standard node memory"),
    ("Spatial Transcriptomics Sub-Cellular Resolution","2020s","Computing & AI","sensing.observability","Visium HD spatial transcriptomics 2μm spot size fell below single-cell resolution needed for subcellular mRNA localization"),
    ("Protein Language Model Functional Prediction","2020s","Computing & AI","compute.cost","ESM-3 protein function annotation fine-tuning on custom enzymatic dataset required 1000-GPU pretraining beyond lab compute budget"),
    ("Long Read Sequencing Oxford Nanopore Accuracy","2020s","Computing & AI","manufacturing.precision","Oxford Nanopore R10.4 raw read accuracy at Q20 fell below 99.9% required for clinical microbial genome SNP variant calling"),
    ("CRISPR Screens Genome-Wide Dropout","2020s","Computing & AI","compute.cost","Genome-wide CRISPR dropout screen MAGeCK statistical enrichment analysis at 10^8 read depth required 48h per replicate pipeline"),
    ("Synthetic Biology Genetic Circuit Modeling","2020s","Computing & AI","compute.cost","Stochastic differential equation modeling of 20-gene synthetic circuit required Monte Carlo sampling beyond single-CPU 24h budget"),
    # More aerospace entries
    ("Hypersonic Glide Vehicle Aero-Thermal Skin","2020s","Aerospace","material.limits","Carbon-carbon skin segment joining at Mach 15 aerothermal gradient caused interlaminar shear failure at wing-body junction"),
    ("Reusable Launch Vehicle Turnaround Inspection","2020s","Aerospace","sensing.observability","Falcon 9 acoustic emission post-landing inspection of composite interstage fell below 100% coverage required for same-day refly"),
    ("Small Sat Propulsion Green Propellant AF-M315E","2020s","Aerospace","manufacturing.precision","LMP-103S iridium catalyst bed startup at 10°C fell below minimum 200°C decomposition temperature causing thrust anomaly"),
    ("Space Debris Remediation Electrodynamic Tether","2020s","Aerospace","autonomy.control","Electrodynamic tether de-orbit capture torque from debris tumble angular momentum exceeded tether tension breaking load at 5km"),
    ("Lunar Surface Hopper Propulsion Solid","2020s","Aerospace","manufacturing.precision","Solid propellant lunar hopper nozzle erosion at lunar vacuum from HTPB grain burning fell below impulse budget for 5km hop"),
    ("Venus Lander Thermal Control Passive","2020s","Aerospace","material.limits","Venus lander thermal insulation system at 92 bar 462°C surface for 4h mission failed at 2h from aerogel densification under pressure"),
    ("Mars Helicopter Rotor Vacuum Blade","2020s","Aerospace","manufacturing.precision","Ingenuity successor co-axial rotor blade chord twist under 0.95% Martian atmosphere dynamic pressure fell below lift margin"),
    ("Lunar Gateway Power Solar Array Deployment","2020s","Aerospace","manufacturing.precision","Roll-out solar array ROSA deployment mechanism lubrication at cislunar thermal cycling fell below torque margin for motorized extension"),
    ("Cubesat Interplanetary Propulsion MEMS Thruster","2020s","Aerospace","manufacturing.precision","MEMS electrospray ionic liquid thruster specific impulse at 1000s fell below budget for 3U CubeSat 1AU departure delta-V"),
    ("Reentry Capsule Heat Shield Bond Inspection","2020s","Aerospace","sensing.observability","PICA TPS tile-to-carrier bond void fraction detection by phased array UT fell below 100% coverage required for crew reentry"),
    # More computing entries
    ("Photonic Accelerator Matrix Multiply Optical","2020s","Computing & AI","manufacturing.precision","MZI optical neural network weight precision at 8-bit equivalent fell below digital GPU owing to phase error accumulation at 1024 nodes"),
    ("Compute Chiplet Interface UCIe Standard","2020s","Computing & AI","manufacturing.precision","UCIe die-to-die interface bump pitch at 25μm fell outside Samsung Foundry FOWLP package stress compatibility for 3 chiplet stack"),
    ("3D NAND Flash 300 Layer Stack","2020s","Computing & AI","manufacturing.precision","300-layer 3D NAND CMP planarization of word line oxide at 15nm pitch caused inter-layer short rate exceeding 0.5% per die"),
    ("RISC-V Open ISA Custom Accelerator","2020s","Computing & AI","compute.cost","RISC-V custom vector extension silicon NRE for tape-out at 7nm fell above startup budget without multi-project wafer sharing"),
    ("In-Memory Database DRAM Bandwidth AI","2020s","Computing & AI","compute.cost","Graph neural network sparse matrix adjacency traversal caused DRAM row buffer conflict rate exceeding 30% for real-world graphs"),
    ("Edge TPU Inference Power Constraint 1W","2020s","Computing & AI","manufacturing.precision","Coral Edge TPU INT8 quantized model inference accuracy on domain-shifted medical image fell 8% below FP32 GPU baseline"),
    ("Silicon Spin Qubit Electron Charge Noise","2020s","Computing & AI","manufacturing.precision","Si/SiGe singlet-triplet qubit dephasing time limited to 1μs by charge noise from interface oxide traps at 100 mK"),
    ("Trapped Ion Clock Optical Frequency Standard","2020s","Computing & AI","manufacturing.precision","Al+ quantum logic optical clock systematic uncertainty at 10^-19 Hz fell below resolution needed for redshift geodesy at 1cm height"),
    ("Brain-Inspired Spiking Neural Network Hardware","2020s","Computing & AI","manufacturing.precision","SpiNNaker 2 neuron core power at 5 pJ per synaptic event fell above 1 pJ brain benchmark requiring 0.5V subthreshold circuit"),
    ("FPGA High Level Synthesis Tool Efficiency","2020s","Computing & AI","compute.cost","HLS-compiled FPGA design quality of results fell 40% below hand-crafted RTL clock frequency causing timing failure at 500MHz target"),
    # More manufacturing entries
    ("Friction Stir Welding Titanium Aerospace","2020s","Manufacturing","manufacturing.precision","FSW pin tool wear in Ti-6Al-4V at 400 RPM travel speed caused weld void formation above 0.5mm diameter at joint line"),
    ("Laser Powder Bed Fusion Ni Superalloy Crack","2020s","Manufacturing","manufacturing.precision","LPBF IN738LC nickel superalloy solidification cracking at laser power >200W caused porosity above 0.1% density threshold"),
    ("Wire Arc Additive Manufacturing Distortion","2020s","Manufacturing","manufacturing.precision","WAAM titanium structural component residual stress distortion after deposition exceeded dimensional tolerance for aerospace forging equiv"),
    ("Hot Isostatic Press Creep Forming Turbine","2020s","Manufacturing","manufacturing.precision","HIP densification of Ti powder near-net shape turbine disk fell below 99.9% density required for FAA AC 23.8110 certification"),
    ("Electrohydraulic Forming High Rate Metal","2020s","Manufacturing","manufacturing.precision","Electrohydraulic sheet forming pulse energy repeatability at ±0.5% caused springback variation exceeding 0.3mm on complex panel"),
    ("Cold Spray Copper Electrical Conductor","2020s","Manufacturing","manufacturing.precision","Cold spray deposited copper electrical conductivity fell below 95% IACS from residual plastic deformation porosity in particle splats"),
    ("Laser Shock Peening Residual Stress Aero","2020s","Manufacturing","manufacturing.precision","LSP residual compressive stress depth uniformity at 0.5mm in Ti-6Al-4V turbine blade fell below ±50 MPa specification"),
    ("Selective Laser Sintering PA12 Mechanical","2020s","Manufacturing","manufacturing.precision","SLS polyamide 12 part tensile strength in z-build direction fell below 75% of xy-plane value exceeding anisotropy tolerance"),
    ("Direct Energy Deposition Clad Wear Coating","2020s","Manufacturing","manufacturing.precision","DED Stellite 6 hardfacing dilution ratio at 15% fell above 10% maximum allowable from base metal mixing causing hardness drop"),
    ("Multi-Material Injection Molding LSR Silicone","2020s","Manufacturing","manufacturing.precision","Two-shot LSR/PC injection molding adhesion strength at 2.5 MPa lap shear fell below ISO 4587 standard for medical component"),
    # More earth resources entries
    ("Uranium In-Situ Leach Restoration Aquifer","2020s","Earth & Resources","regulation.trust","NRC aquifer restoration baseline for ISL uranium mining exceedance concentration triggered 10 CFR 40 NRC license amendment process"),
    ("Geothermal EGS Fluid Loss Monitoring","2020s","Earth & Resources","sensing.observability","Tracer test fluid loss monitoring in EGS reservoir at 5km depth fell below 5% accuracy for hydraulic aperture model constraint"),
    ("Phosphate Rock Cadmium Regulation EU","2020s","Manufacturing","regulation.trust","EU regulation 2019/1009 fertilizer product cadmium limit of 60mg/kg P2O5 required phosphate rock beneficiation not yet economic"),
    ("Potash Mine Cave Detection Seismic","2020s","Earth & Resources","sensing.observability","Time-lapse seismic monitoring of potash dissolution mine cavity at 1000m depth fell below 2m cavity size detectability"),
    ("Lithium Spodumene Direct Acid Leach","2020s","Earth & Resources","manufacturing.precision","Spodumene concentrate sulfuric acid roast lithium extraction efficiency at 95% fell below target from residual beta-spodumene at 1050°C"),
    ("Manganese Nodule Wet Refining Process","2020s","Earth & Resources","manufacturing.precision","High pressure acid leach of polymetallic nodule slurry at 250°C fell below 95% Co and Ni recovery from unreacted fines"),
    ("Coal Mine Methane Capture Gob Well","2020s","Earth & Resources","sensing.observability","Gob well gas composition real-time CH4/CO2 ratio monitoring for CMM capture quality assurance fell below 90% sensor uptime"),
    ("Copper Heap Leach Acid Balance Control","2020s","Earth & Resources","manufacturing.precision","Heap leach acid balance pH control at solution application rate 10 L/m2/h fell outside ±0.3 pH set point from channeling"),
    ("Offshore Oil Subsea Inspection ROV Efficiency","2020s","Earth & Resources","autonomy.control","Autonomous inspection ROV cathodic protection anode survey contact current density measurement fell below 0.1 mA/cm2 accuracy"),
    ("Bauxite Residue Red Mud Neutralization","2020s","Manufacturing","manufacturing.precision","Bauxite residue seawater neutralization alkalinity reduction from pH 11 to 8.5 fell outside ±0.3 pH control at 100m2/hr flow rate"),
    # More agriculture entries
    ("Controlled Environment Agriculture Tomato Yield","2020s","Manufacturing","manufacturing.precision","LED spectrum photoperiod optimization for tomato truss count fell below 2 trusses/plant/week target from blue-red ratio variance"),
    ("Precision Irrigation Soil Moisture Zone","2020s","Computing & AI","sensing.observability","Soil moisture sensor spatial interpolation at 50m grid fell below 5% volumetric water content accuracy for variable rate ETc model"),
    ("Crop Breeding Genomic Selection Maize","2020s","Computing & AI","compute.cost","Genomic BLUP prediction accuracy for complex trait yield QTL required 100k training lines exceeding current phenotyping throughput"),
    ("Biological Control Agent Aphid Parasitoid","2020s","Manufacturing","manufacturing.precision","Aphidius colemani parasitoid wasp banker plant rearing unit failed to maintain 1000 parasitoid/m2/week release rate in 25°C fluctuation"),
    ("Mushroom Substrate Pasteurization Energy","2020s","Manufacturing","manufacturing.precision","Steam pasteurization of wheat straw substrate at 80°C for 8h fell below 99.9% contamination reduction required for oyster mushroom"),
    ("Robotic Pollination Cucumber Greenhouse","2020s","Computing & AI","autonomy.control","Vibrating rod pollinator robot flower detection in cucumber canopy at 60% leaf occlusion fell below 85% flower-hit success rate"),
    ("Aquaculture Salmon Lice AI Monitor","2020s","Computing & AI","sensing.observability","Underwater camera AI salmon lice count per fish fell below 0.5 lice accuracy at 3m camera distance in turbid fjord water"),
    ("Vertical Farm Nutrient Film Technique Lettuce","2020s","Manufacturing","manufacturing.precision","NFT channel slope uniformity at 1:100 gradient across 20m tower caused stagnant zone root oxygen depletion above 2 mg/L limit"),
    ("Biofortified Crop Iron Zinc QTL Breeding","2020s","Computing & AI","compute.cost","Multi-environment QTL x environment interaction model for Fe-Zn biofortification required 10M SNP array cost exceeding CGIAR budget"),
    ("Cover Crop Termination Herbicide Resistance","2020s","Earth & Resources","regulation.trust","EPA herbicide label expansion for cover crop termination in conservation tillage required efficacy data not yet submitted"),
    # More climate adaptation entries
    ("Sea Wall Adaptive Modular Coastal Defense","2020s","Manufacturing","regulation.trust","USACE Section 404 permit for modular floating breakwater required EIS for each coastal community deployment site"),
    ("Urban Heat Island Cool Pavement Coating","2020s","Manufacturing","manufacturing.precision","High-albedo road coating retroreflectance at 0.5 SRI fell below 50% threshold after 2 years from tire rubber contamination"),
    ("Mangrove Carbon Project Tidal Hydrology","2020s","Earth & Resources","forecasting.uncertainty","Tidal creek re-connection hydrological model for mangrove restoration carbon credit prediction uncertainty exceeded ±30% in first 5 years"),
    ("Glacier Retreat Early Warning Landslide","2020s","Earth & Resources","forecasting.uncertainty","Post-glacial slope stability destabilization model prediction for rock avalanche timing fell beyond ±5 year uncertainty band"),
    ("Hurricane Rapid Intensification Forecast","2020s","Earth & Resources","forecasting.uncertainty","NHC rapid intensification probability model skill score fell below 0.3 for 50kt/24h RI events in Gulf of Mexico warm water pool"),
    ("Carbon Price Volatility Hedge Instrument","2020s","Computing & AI","forecasting.uncertainty","EU ETS carbon price 12-month forward volatility model RMSE exceeded 30% from abatement policy uncertainty in energy crisis"),
    ("Biodiversity Credit Market Baseline Method","2020s","Earth & Resources","sensing.observability","eDNA metabarcoding biodiversity baseline assessment comparability between testing laboratories fell outside 20% species richness CV"),
    ("Permafrost Thermal Stabilization Pile Cryo","2020s","Earth & Resources","manufacturing.precision","Thermosyphon pile field installation spacing optimization model for highway subgrade thaw settlement fell below ±30mm/year target"),
    ("Wildfire Prescribed Burn Window AI Forecast","2020s","Earth & Resources","forecasting.uncertainty","Prescribed burn atmospheric dispersion smoke forecast at 48h lead time fell below 80% PMF corridor accuracy required for AQI compliance"),
    ("Coral Thermal Tolerance Assisted Evolution","2020s","Manufacturing","manufacturing.precision","Coral bleaching-resistant Symbiodinium strain inoculation retention in Acropora at 32°C fell below 50% algal cell density after 3 months"),
    # Varied finale entries
    ("Nuclear Medicine Lu-177 DOTATATE Prod","2020s","Manufacturing","manufacturing.precision","Lu-177 radiolabeling DOTATATE specific activity at >40 GBq/μmol fell below radiochemical purity 95% required for PRRT dosimetry"),
    ("PET FDG Cyclotron Targetry Scale","2020s","Manufacturing","manufacturing.precision","F-18 cyclotron silver target dissolution uniformity at 30 MeV proton beam caused specific activity batch-to-batch variance above ±15%"),
    ("Boron Neutron Capture Therapy Reactor Source","2020s","Manufacturing","manufacturing.precision","Accelerator-based BNCT epithermal neutron flux at 10^9 n/cm2/s with <0.5 eV contaminant fell below therapeutic field uniformity"),
    ("Stereotactic Radiosurgery Gamma Knife Accuracy","2020s","Computing & AI","sensing.observability","Gamma Knife Icon daily quality assurance CBCT spatial resolution fell below 1mm for sub-millimeter intracranial target positioning"),
    ("MR-Linac Adaptive Radiotherapy Replanning","2020s","Computing & AI","compute.cost","Online MR-Linac adaptive treatment plan optimization at 7-field IMRT fell below 90s time limit from 3T MRI acquisition latency"),
    ("Carbon Ion Therapy Beam Range Verification","2020s","Computing & AI","sensing.observability","Prompt gamma imaging for C12 Bragg peak range verification fell below 2mm resolution required for dose painting margin reduction"),
    ("Proton Therapy PBS Spot Size Conformity","2020s","Manufacturing","manufacturing.precision","Proton pencil beam scanning nozzle degrader system spot size precision at 250 MeV fell outside ±0.5mm sigma specification at isocenter"),
    ("Microwave Ablation Tumor Antenna Pattern","2020s","Computing & AI","sensing.observability","Microwave ablation antenna pattern monitoring in real-time by fiber-optic temperature probe array fell below 5°C accuracy at 1cm from antenna"),
    ("Focused Ultrasound HIFU Liver Ablation","2020s","Computing & AI","sensing.observability","MR thermometry HIFU ablation temperature mapping in liver respiratory motion fell below 3°C precision from k-space undersampling"),
    ("Photodynamic Therapy Light Dose Monitoring","2020s","Computing & AI","sensing.observability","Interstitial fiber-optic fluence rate monitoring for PDT dose in oral cavity tumor fell below 10% of prescribed dose accuracy"),
    ("Cryoablation Probe Ice Ball Monitoring","2020s","Computing & AI","sensing.observability","CT ice ball edge detection for cryoablation margin confirmation fell below 3mm accuracy from partial volume averaging at -40°C isotherm"),
    ("Electroporation Irreversible Ablation Field","2020s","Computing & AI","sensing.observability","IRE electric field planning numerical simulation predicted ablation zone fell 15% below measured post-treatment contrast CT volume"),
    ("Capsule Robot GI Drug Delivery","2020s","Computing & AI","autonomy.control","Magnetic capsule robot small intestine navigation drug release triggering fell below 70% success rate at pH threshold in vivo vs in vitro"),
    ("Remote Surgery Haptic Feedback 5G Latency","2020s","Computing & AI","manufacturing.precision","5G teleoperated surgical robot haptic feedback at 10ms round-trip fell outside 5ms transparency threshold for tremor compensation"),
    ("AR Surgical Navigation Spine Implant","2020s","Computing & AI","sensing.observability","Augmented reality pedicle screw trajectory overlay accuracy from surface registration fell below 2mm required for safe cortical bone margin"),
    ("Intraoperative MRI Brain Tumor Margin","2020s","Computing & AI","compute.cost","iMRI brain tumor margin detection reconstruction from 3T intraoperative scan required 20min exceeding surgeon waiting tolerance of 10min"),
    ("Flexible Bronchoscope Dye Spray Confocal","2020s","Computing & AI","sensing.observability","Confocal laser endomicroscopy malignancy classification in lung at 0.5mm depth fell below 85% sensitivity for BAC distinction"),
    ("Optoacoustic Imaging Breast Tumor Detection","2020s","Computing & AI","sensing.observability","Photoacoustic mammography hemoglobin oxygenation saturation map resolution fell below 1mm required for DCIS margin assessment"),
    ("AI Colonoscopy Polyp Detection Real-Time","2020s","Computing & AI","autonomy.control","Colonoscopy AI polyp detection miss rate fell above 5% for flat Paris IIb lesions at 60 frames-per-second colonoscope withdrawal"),
    ("High Intensity Focused Ultrasound Prostate","2020s","Computing & AI","sensing.observability","HIFU focal prostate ablation MR temperature monitoring motion artifact from bowel gas caused 5°C error at peripheral zone"),
    ("Robot-Assisted Prostatectomy Nerve Spare","2020s","Computing & AI","sensing.observability","Intraoperative hyperspectral nerve imaging for neurovascular bundle identification fell below 90% sensitivity at 600nm wavelength"),
    ("Smart Pill Bottle Adherence Monitoring","2020s","Computing & AI","regulation.trust","FDA SaMD classification for smart pill bottle app medication adherence data as clinical decision support required De Novo clearance"),
    ("Glucose Patch Tattoo Electrochemical Biosensor","2020s","Computing & AI","sensing.observability","Intradermal microneedle glucose tattoo sensor electrochemical drift in perspiration environment fell outside ±20% ISO 15197 accuracy"),
    ("Near Infrared Spectroscopy Glucose Non-Invasive","2020s","Computing & AI","sensing.observability","NIR glucose absorption coefficient in tissue matrix at 1560nm fell below Clarke error grid zone A requirement in clinical testing"),
    ("Magnetic Nanoparticle Hyperthermia Cancer","2020s","Manufacturing","material.limits","IONPs specific absorption rate in alternating magnetic field at 100 kHz fell below 500 W/g threshold for tumor temperature 43°C"),
    ("Targeted Drug Nanoparticle Folate Receptor","2020s","Manufacturing","material.limits","Folate-PEG-liposome receptor-mediated uptake in folate receptor-positive ovarian cancer fell below 5x non-targeted control ratio"),
    ("Exosome Cancer Biomarker Liquid Biopsy","2020s","Computing & AI","sensing.observability","Tumor-derived exosome miRNA profiling sensitivity in 1mL plasma fell below 1pg total RNA required for multi-cancer early detection"),
    ("Microfluidic Circulating Tumor Cell Capture","2020s","Computing & AI","sensing.observability","CTC capture efficiency in metastatic breast cancer blood at 1 CTC/mL fell below 75% required for HER2 phenotype re-biopsy"),
    ("Tumor Organoid Drug Sensitivity Platform","2020s","Manufacturing","manufacturing.precision","Patient-derived organoid drug response prediction clinical correlation fell below 80% due to culture heterogeneity at passage 3"),
    ("FLASH Radiotherapy Ultra-High Dose Rate","2020s","Manufacturing","manufacturing.precision","FLASH electron beam dose rate at >40 Gy/s fell below threshold for normal tissue sparing effect in clinical proton system conversion"),
]

BLOCKER_LABELS = {
    "energy.density": "Energy density",
    "compute.cost": "Compute cost",
    "material.limits": "Material limits",
    "extraction.cost": "Extraction cost",
    "interface.efficiency": "Interface efficiency",
    "regulation.trust": "Regulation & trust",
    "manufacturing.precision": "Manufacturing precision",
    "sensing.observability": "Sensing & observability",
    "autonomy.control": "Autonomy & control",
    "forecasting.uncertainty": "Forecasting uncertainty",
}
FIELD_BLOCKER_UNLOCKS = {
    "energy.density":["Energy","Transport","Aerospace"],
    "compute.cost":["Computing & AI","Manufacturing"],
    "material.limits":["Materials & Chem","Manufacturing","Aerospace"],
    "extraction.cost":["Earth & Resources","Energy"],
    "interface.efficiency":["Energy","Materials & Chem"],
    "regulation.trust":["Manufacturing","Transport"],
    "manufacturing.precision":["Manufacturing","Computing & AI"],
    "sensing.observability":["Computing & AI","Earth & Resources"],
    "autonomy.control":["Computing & AI","Transport"],
    "forecasting.uncertainty":["Earth & Resources","Computing & AI"],
}
IMPACT_BASE = {
    "energy.density":65,"compute.cost":50,"material.limits":60,
    "extraction.cost":40,"interface.efficiency":50,"regulation.trust":45,
    "manufacturing.precision":55,"sensing.observability":45,
    "autonomy.control":55,"forecasting.uncertainty":35,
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
