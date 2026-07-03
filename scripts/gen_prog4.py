#!/usr/bin/env python3
"""Eighth wave - more unique programs."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Pharmaceutical manufacturing
    ("Continuous Wet Granulation Twin Screw API","2020s","Manufacturing","manufacturing.precision","Twin screw wet granulation API content uniformity at 0.5% drug load fell below USP <905> acceptance value L1=15 in 3/30 units"),
    ("Hot Melt Extrusion Amorphous Dispersion","2020s","Manufacturing","manufacturing.precision","HME amorphous solid dispersion drug-polymer miscibility at 30% drug load fell below single Tg criterion from DSC phase separation"),
    ("Nanoparticle Drug Suspension Nanosizing","2020s","Manufacturing","manufacturing.precision","Wet media milling nanocrystal particle size d90 below 500nm fell outside target at 50L batch scale from mill bead wear metal"),
    ("Lyophilized Protein Reconstitution Time","2020s","Manufacturing","manufacturing.precision","mAb lyophilized cake reconstitution time at 5mL vial with 20% sucrose fell above 5min FDA guidance at 2°C reconstitution temperature"),
    ("Metered Dose Inhaler Dose Uniformity","2020s","Manufacturing","manufacturing.precision","pMDI valve crimping force uniformity at 3kg tolerance caused ±5% delivered dose variability exceeding Ph. Eur. 2.9.18 limit"),
    ("Prefilled Syringe Silicone Oil Particle","2020s","Manufacturing","manufacturing.precision","Silicone oil particle count in baked-on siliconized prefilled syringe fell above USP <788> visible particle limit for mAb biologics"),
    ("Transdermal Patch Drug Flux Membrane","2020s","Manufacturing","manufacturing.precision","EVA membrane drug permeation flux uniformity for fentanyl transdermal patch fell outside ±10% tolerance across 10cm2 adhesive area"),
    ("Oral Film Dissolution Uniformity Cast","2020s","Manufacturing","manufacturing.precision","Cast oral thin film drug content uniformity at 5mg per strip fell below USP content uniformity acceptance value at 20% RSD"),
    ("Parenteral Drug Extractable Container","2020s","Manufacturing","regulation.trust","ICH Q3E extractable leachable guidance for new plastic parenteral container required polymer-specific study not available for approval"),
    ("Nasal Spray Droplet Size Distribution","2020s","Manufacturing","manufacturing.precision","Nasal spray pump actuator spray angle uniformity at 60-degrees fell outside laser diffraction Dv50 specification at cold temperature"),
    # Process chemistry
    ("Flow Chemistry Continuous Nitration Scale","2020s","Manufacturing","manufacturing.precision","Microreactor continuous nitration temperature control at ±1°C fell below exotherm management spec at 100g/min throughput"),
    ("Electrochemical Fluorination Selectivity","2020s","Manufacturing","manufacturing.precision","Anodic fluorination of organic substrate electrode current density uniformity fell below 95% selectivity at >5 F/mol scale"),
    ("Photocatalytic Asymmetric Synthesis Chiral","2020s","Manufacturing","manufacturing.precision","Visible light photocatalyst chiral induction er fell below 95:5 for beta-amino acid synthesis from amine substrate at >1g scale"),
    ("Continuous Flow Organolithium Chemistry","2020s","Manufacturing","manufacturing.precision","Cryogenic flow reactor (-78°C) organolithium addition uniform temperature maintained in 10mL reactor fell below ±2°C tolerance"),
    ("Biocatalytic Reductive Amination Ketone","2020s","Manufacturing","manufacturing.precision","IRED enzyme reductive amination product ee fell below 99.5% required for pharmaceutical chiral amine at >50mM substrate loading"),
    ("Palladium Catalyzed Cross Coupling Scale","2020s","Manufacturing","manufacturing.precision","Pd-catalyzed Suzuki coupling ppm-level Pd residual in API fell above ICH Q3D 10 ppm oral PDE without Pd scavenger resin step"),
    ("Racemic Switch Chiral Resolution Mandelic","2020s","Manufacturing","manufacturing.precision","Classical resolution of racemic amine with mandelic acid crystallization yield fell below 35% theoretical max from polymorphic impurity"),
    ("Enzymatic Desymmetrization Prochiral Diol","2020s","Manufacturing","manufacturing.precision","Lipase-catalyzed desymmetrization of prochiral diol ee fell below 98% at substrate concentration above 50mM from enzyme inhibition"),
    ("High Pressure Hydrogenation Asymmetric Rh","2020s","Manufacturing","manufacturing.precision","Rh-DuPhos asymmetric hydrogenation of enamide at 50 bar H2 pressure ee fell below 99% from catalyst deactivation at >10 bar"),
    ("Continuous Crystallization API Polymorph","2020s","Manufacturing","manufacturing.precision","MSMPR continuous crystallizer polymorphic form control at seeded condition fell outside XRD ratio spec from nucleation burst"),
    # Materials characterization
    ("SAXS Polymer Nanocomposite Structure","2020s","Materials & Chem","sensing.observability","SAXS nanoparticle dispersion index in polymer nanocomposite at 0.5% vol fell below Porod invariant accuracy from polydispersity"),
    ("Neutron Reflectometry Thin Film Interface","2020s","Materials & Chem","sensing.observability","Neutron reflectometry buried polymer-metal interface roughness at 0.3nm fell below specular reflectivity statistics at low d-spacing"),
    ("Dynamic Mechanical Analysis Tg Polymer Blend","2020s","Materials & Chem","sensing.observability","DMA tan delta peak breadth for miscible polymer blend Tg measurement fell outside 5°C resolution from thermal gradient in specimen"),
    ("X-Ray Diffraction Residual Stress Weld","2020s","Materials & Chem","sensing.observability","XRD sin2psi residual stress measurement in austenitic stainless steel weld fell below ±20 MPa required for fatigue life model input"),
    ("TEM EELS Elemental Mapping Battery","2020s","Computing & AI","sensing.observability","EELS elemental mapping of Li-Mn-O cathode at 0.2nm spatial resolution required beam current causing radiation damage before spectrum"),
    ("Nanoindentation Hardness Small Volume Film","2020s","Materials & Chem","sensing.observability","Nanoindentation hardness measurement of 100nm PVD coating fell below Oliver-Pharr substrate-free accuracy at 10nm max depth"),
    ("Atom Force Microscope Friction Tribology","2020s","Materials & Chem","sensing.observability","AFM lateral force calibration for tribological coefficient measurement fell below 10% accuracy from cantilever torsional spring constant"),
    ("Raman Spectroscopy Graphene Layer Count","2020s","Materials & Chem","sensing.observability","2D-peak FWHM Raman spectroscopy for bilayer graphene identification fell below 3cm-1 resolution from substrate doping variation"),
    ("Ellipsometry Optical Constants NIR Film","2020s","Materials & Chem","sensing.observability","Spectroscopic ellipsometry optical constant n,k fit for NIR-transparent thin film on absorbing substrate fell below chi-squared threshold"),
    ("Differential Scanning Calorimetry Protein Stability","2020s","Manufacturing","sensing.observability","DSC Tm measurement reproducibility for mAb formulation at 0.5mg/mL concentration fell outside ±0.5°C between instrument lots"),
    # Robotics and automation continued
    ("Robotic Laparoscopic Suturing Force Control","2020s","Computing & AI","autonomy.control","Da Vinci robotic suture tension control at 0.1N fell below tissue tearing threshold discrimination in low-friction wet operative field"),
    ("Autonomous Boat Harbor Navigation Dock","2020s","Transport","autonomy.control","Autonomous surface vessel harbor entry path planning at 2 knots in crowded berth fell below COLREGS Rule 9 narrow channel compliance"),
    ("Smart Exoskeleton Stairs Descending Balance","2020s","Computing & AI","autonomy.control","Powered exoskeleton stair descent phase detection from IMU fell below 95% accuracy causing stumble in 3% of step transitions"),
    ("Warehouse Robot Pick Rate Mixed SKU","2020s","Computing & AI","autonomy.control","Vision-to-grasp robot picks per hour for mixed-category SKU bins fell below 600/hr economic threshold from 12% grasp failure rate"),
    ("Aerial Manipulation UAV Contact Force","2020s","Computing & AI","autonomy.control","Hexarotor UAV contact force control for valve-turning task fell outside ±5N disturbance rejection from rotor-wall aerodynamic coupling"),
    ("Assistive Robot Drinking Cup Assistance","2020s","Computing & AI","autonomy.control","Assistive robot drink delivery 6-DOF trajectory planning fell below 90% task completion for tremor-impaired users from force estimation error"),
    ("Snake Robot Pipeline Internal Inspection","2020s","Computing & AI","autonomy.control","Hyper-redundant snake robot locomotion gait in corroded 4-inch gas pipe caused loss of traction at 15% friction degradation"),
    ("Warehouse Depalletizer Vision Mixed Layer","2020s","Computing & AI","autonomy.control","Mixed-SKU depalletizer point cloud segmentation for arbitrary layer pattern fell below 95% carton separation success rate"),
    ("Agricultural Weeding Robot Crop Safety","2020s","Computing & AI","autonomy.control","Intra-row weed removal robot inter-plant classification fell below 99% accuracy required to prevent 1% crop plant damage tolerance"),
    ("Demolition Robot Concrete Breaking Indoor","2020s","Computing & AI","autonomy.control","Hydraulic breaker robot rebar detection and avoidance during concrete demolition fell below 95% safety margin for structural column"),
    # Space science continued
    ("Asteroid Deflection Kinetic Impactor Telemetry","2020s","Aerospace","sensing.observability","DART spacecraft impact momentum transfer beta factor measurement from ground-based photometry fell below ±10% accuracy for Dimorphos model"),
    ("Solar Wind Particle Instrument Calibration","2020s","Aerospace","sensing.observability","Solar Orbiter SWA particle instrument energy resolution at 5% fell below electron distribution function measurement for switchback science"),
    ("Jovian Magnetosphere Plasma Wave Sensor","2020s","Aerospace","sensing.observability","Europa Clipper WAVES instrument plasma wave electric field sensitivity at 10 nV/m fell below electron cyclotron resonance threshold"),
    ("Exoplanet Atmosphere Transmission Spectrum","2020s","Computing & AI","sensing.observability","JWST NIRSpec transmission spectrum CO2 detection in TRAPPIST-1e atmosphere fell below 5-sigma confidence after 50 transit observations"),
    ("Gravitational Wave Detector LISA Arm Length","2020s","Aerospace","manufacturing.precision","LISA pathfinder free-fall residual acceleration noise at 10^-14 m/s2/rtHz fell above test mass disturbance from thermal noise floor"),
    ("Dark Matter Direct Detection Xenon","2020s","Computing & AI","sensing.observability","XENONnT nuclear recoil WIMP signal discrimination from NR/ER background fell below 50 GeV/c2 cross-section sensitivity target"),
    ("Pulsar Timing Array Gravitational Wave Background","2020s","Computing & AI","compute.cost","PTA gravitational wave background Bayesian analysis Markov chain convergence for 100-pulsar dataset required 10^6 GPU-hours"),
    ("Cosmic Microwave Background B-Mode Polarization","2020s","Computing & AI","sensing.observability","CMB-S4 B-mode polarization dust foreground cleaning for primordial gravitational wave r<0.001 fell below Simons Observatory sensitivity"),
    ("Solar Coronal Mass Ejection 24h Forecast","2020s","Earth & Resources","forecasting.uncertainty","ENLIL solar wind CME arrival time prediction RMSE at 8h fell above ±5h required for grid operator 24h pre-alert protection"),
    ("Lunar Regolith Water Ice ISRU Extraction","2020s","Aerospace","manufacturing.precision","Thermal excavation water vapor extraction from PSR regolith at 0.5 wt% ice fell below 50g/hr required for LOX/LH2 propellant production rate"),
    # Climate technology
    ("Carbon Capture Direct Air DAC Sorbent Cycle","2020s","Manufacturing","manufacturing.precision","DAC solid sorbent amine loading capacity after 5000 temperature-vacuum swing cycles fell below 2 mol CO2/kg sorbent working capacity"),
    ("Industrial CCS Post-Combustion Amine Pilot","2020s","Manufacturing","manufacturing.precision","MEA solvent post-combustion CO2 capture at cement kiln with 14% CO2 concentration fell below 90% capture rate from SO2 poisoning"),
    ("Blue Hydrogen SMR CCUS Capture Rate","2020s","Manufacturing","manufacturing.precision","Steam methane reformer hydrogen with 95% CO2 capture required autothermal reforming process not commercially demonstrated at 100MW"),
    ("Green Ammonia Haber-Bosch Flexible Operation","2020s","Manufacturing","manufacturing.precision","Iron catalyst Haber-Bosch synthesis loop flexible load-following from 20% to 100% capacity fell below 98% conversion stability"),
    ("Methanol-to-Olefins MTO Catalyst Regeneration","2020s","Manufacturing","manufacturing.precision","SAPO-34 zeolite coke deposition from MTO at 450°C required regeneration at 500/day exceeding cyclone separator throughput"),
    ("Bio-LNG Upgrading Biomethane Quality","2020s","Manufacturing","manufacturing.precision","Biogas upgrading membrane CO2/CH4 permselectivity at 97% biomethane purity fell below ISO 15403 CNG quality without additional PSA step"),
    ("Fischer-Tropsch Synthetic Fuel Cobalt Deactivation","2020s","Manufacturing","manufacturing.precision","Co/Al2O3 FT catalyst sintering at 230°C in syngas caused C5+ selectivity drop from 85% to 70% after 2000h fixed-bed operation"),
    ("Geothermal Binary ORC Low Temperature","2020s","Energy","manufacturing.precision","R-245fa ORC expander efficiency at 120°C brine inlet fell below 80% isentropic efficiency from partial admission nozzle loss"),
    ("Bioenergy Willow Short Rotation Coppice Yield","2020s","Earth & Resources","forecasting.uncertainty","Salix SRC energy yield model 10-year projection for marginal land fell outside ±20% from soil moisture and frost heave interaction"),
    ("Pyrolysis Oil Catalytic Upgrading Hydrotreating","2020s","Manufacturing","manufacturing.precision","Fast pyrolysis bio-oil hydrodeoxygenation Ni-Mo catalyst deactivation from organic acid corrosion caused oxygen content above 2 wt%"),
    # More unique programs
    ("Noise Canceling Headphone ANC Deep Band","2020s","Computing & AI","manufacturing.precision","Feed-forward ANC headphone attenuation at 50Hz fell below 20dB from microphone-to-speaker latency phase error at low frequency"),
    ("Smart Watch Blood Pressure Optical PPG","2020s","Computing & AI","sensing.observability","Photoplethysmography-based blood pressure estimation accuracy fell outside AAMI SP10 ±5mmHg SD requirement during exercise"),
    ("Hearing Aid AI Noise Suppression Cocktail","2020s","Computing & AI","autonomy.control","Hearing aid deep learning cocktail party speech separation fell below SNR improvement required for open-ear pinna-absent fitting"),
    ("Augmented Hearing Aid OTC Fitting App","2020s","Computing & AI","regulation.trust","FDA OTC hearing aid rule required smartphone fitting app audiogram accuracy equivalent to audiologist; ANSI S3.22 test method unclear"),
    ("Foldable Smartphone Display Crease Reduction","2020s","Computing & AI","manufacturing.precision","Ultra-thin glass UTG cover lens bend radius at 4mm fold fell outside crease visibility threshold at 500 nit brightness level"),
    ("MicroLED Display Pixel Transfer Mass","2020s","Computing & AI","manufacturing.precision","Mass transfer of 4-μm MicroLED pixels to backplane at 99.9999% yield fell below economic threshold for 4K display manufacturing"),
    ("Liquid Crystal on Silicon LCoS 4K Waveguide","2020s","Computing & AI","manufacturing.precision","LCoS spatial light modulator pixel fill factor at 90% for 0.37-inch 4K panel fell outside AR waveguide efficiency budget"),
    ("Electrowetting Display Bistable Color","2020s","Computing & AI","manufacturing.precision","Electrowetting on dielectric pixel oil dewetting switching speed at 30ms fell above video-rate refresh for bistable color display"),
    ("E-Ink Display Update Speed Video Rate","2020s","Computing & AI","manufacturing.precision","Electrophoretic ink capsule switching time at 5ms fell above video-rate threshold from charged particle mobility ceiling in fluid"),
    ("Holographic Display Speckle Reduction","2020s","Computing & AI","manufacturing.precision","Computer-generated hologram speckle contrast at 0.01 required for display fell above 0.1 from coherence length of laser source"),
    # More transport
    ("Autonomous Excavator Earthwork Grading","2020s","Computing & AI","autonomy.control","Autonomous excavator GPS-RTK grading accuracy at ±20mm fell outside Trimble Earthworks grade control tolerance in soft clay material"),
    ("Electric Bulldozer Battery Duty Cycle","2020s","Energy","energy.density","Battery electric dozer 8-hour shift energy at 200 kWh fell below diesel D8T equivalent per shift from ripping duty factor"),
    ("Autonomous Haul Truck Mine Slip Detection","2020s","Computing & AI","autonomy.control","Haul truck wheel slip detection algorithm on wet clay ROM pad fell below 95% traction control intervention accuracy at 90t payload"),
    ("Drone Delivery BVLOS Detect and Avoid","2020s","Computing & AI","autonomy.control","UAS detect-and-avoid encounter geometry resolution for manned aircraft fell below FAA SC-228 DAA MOPS collision avoidance standard"),
    ("Electric VTOL Cargo Drone Payload Range","2020s","Aerospace","energy.density","Electric lift+cruise cargo drone 30kg payload at 100km range required battery 500 Wh/kg exceeding current cell energy density"),
    ("Subway Train Regenerative Brake Grid Feedback","2020s","Transport","manufacturing.precision","Regenerative braking energy feedback to 750V DC third rail fell below 80% receptivity from insufficient receptive train proximity"),
    ("Ferry Hybrid Diesel Electric Fuel Saving","2020s","Transport","manufacturing.precision","Peak shaving hybrid ferry battery power electronics cooling at 1MW discharge fell outside marine vibration MIL-STD-167 qualification"),
    ("Airport People Mover Guideway Expansion","2020s","Transport","regulation.trust","FAA DOT funding for automated people mover APM extension required EIS not available for concurrent gate expansion tender"),
    ("Bicycle Lane Autonomous Cargo Bike Logistics","2020s","Computing & AI","regulation.trust","EU bicycle infrastructure directive did not accommodate autonomous cargo bike >25kg in protected cycle lane without local waiver"),
    ("Shared Micromobility Sidewalk E-Scooter","2020s","Transport","regulation.trust","NACTO urban street guide sidewalk e-scooter operating speed standard not adopted by 65% of US municipalities causing patchwork rules"),
    # More earth science
    ("Airborne Quantum Gravimeter Geophysics","2020s","Earth & Resources","manufacturing.precision","Atom interferometer airborne gravimeter vibration isolation at 5 mgal accuracy fell below marine ship-based gravity standard"),
    ("Downhole Distributed Acoustic Sensing DAS","2020s","Earth & Resources","sensing.observability","DAS fiber-optic seismic monitoring sensitivity at 10^-10 m/s in >5km borehole fell below hydrophone geophone noise equivalence"),
    ("Autonomous Lidar Forest Biomass Survey","2020s","Earth & Resources","sensing.observability","UAV lidar tree height estimation for canopy biomass in closed-canopy tropical forest at 5m accuracy fell below 10% AGB uncertainty"),
    ("Coral Reef eDNA Biodiversity Survey","2020s","Earth & Resources","sensing.observability","Seawater eDNA species detection sensitivity for rare reef fish at 1 individual per 500m2 fell below qPCR LOD for habitat assessment"),
    ("Bathymetric Lidar Coastal Shallow Water","2020s","Earth & Resources","sensing.observability","532nm green lidar depth penetration in turbid estuary at Secchi depth <2m fell below 0.5m depth accuracy for FEMA flood map update"),
    ("Satellite Altimetry Inland Lake Water Level","2020s","Earth & Resources","sensing.observability","ICESat-2 lake water level change detection at ±3cm fell below 1cm WMO accuracy standard for small reservoirs <1km2"),
    ("Drone Magnetometry Buried Ordnance Detect","2020s","Earth & Resources","sensing.observability","UAV fluxgate magnetometer UXO detection at 0.3m burial depth fell below 50nT anomaly threshold from rotor electromagnetic noise"),
    ("Ground Deformation GPS InSAR Landslide","2020s","Earth & Resources","sensing.observability","Combined GPS+InSAR landslide displacement rate at 5mm/year fell below SLOPE prediction model calibration threshold for early warning"),
    ("Underwater Gravimeter Submarine Hull Survey","2020s","Earth & Resources","sensing.observability","AUV gravimeter repeatability at 0.5 mgal for submarine gravity survey fell below BGS Lacoste-Romberg land gravity accuracy benchmark"),
    ("Eddy Current Subsea Pipeline Inspection","2020s","Earth & Resources","sensing.observability","Pulsed eddy current wall thickness inspection through marine growth at 6mm coating fell below API 570 minimum measurement accuracy"),
    # More AI applications
    ("AI Wildfire Detection Satellite Real-Time","2020s","Computing & AI","autonomy.control","Geostationary satellite wildfire detection AI false alarm rate fell above 5/day per satellite affecting emergency response resources"),
    ("Flood Inundation Model AI Hybrid Physics","2020s","Computing & AI","forecasting.uncertainty","Physics-informed neural network flood inundation at 10m resolution 6h forecast fell below HEC-RAS benchmark at peak flow from sparse training"),
    ("AI Agricultural Yield Forecast County Level","2020s","Computing & AI","forecasting.uncertainty","Satellite-ML corn yield prediction at county level 60-day before harvest fell outside USDA NASS ±5% accuracy benchmark"),
    ("Oil Spill Detection SAR Satellite AI","2020s","Computing & AI","sensing.observability","Sentinel-1 SAR dark spot oil spill classification AI fell below 90% accuracy from look-alike false positive in low wind speed"),
    ("Deforestation Alert ML Near Real-Time","2020s","Computing & AI","sensing.observability","Planet NICFI near-real-time forest loss alert false positive rate in cloud shadow and burn scar regions fell above 10%"),
    ("Urban Traffic Flow RL Optimization","2020s","Computing & AI","autonomy.control","Multi-intersection reinforcement learning traffic controller generalization from training city to new city topology fell 20% below baseline"),
    ("Power Grid Outage Prediction AI","2020s","Computing & AI","forecasting.uncertainty","Transmission line failure probability AI model 24h ahead fell below 70% recall for weather-induced outages at distribution level"),
    ("Natural Language Processing Legal Document","2020s","Computing & AI","autonomy.control","BERT-based contract clause extraction fell below 95% precision on non-standard boilerplate clauses across jurisdictions for automated review"),
    ("AI Based Crop Insurance Remote Sensing","2020s","Computing & AI","sensing.observability","Satellite NDVI crop damage assessment for parametric insurance fell outside ±15% yield loss correlation with ground truth indemnity"),
    ("Autonomous Security Drone Perimeter Monitor","2020s","Computing & AI","autonomy.control","Fixed-wing patrol drone intruder classification from 100m altitude in low-light fell below 85% accuracy required for guard replacement"),
    # More medical and pharma
    ("AI Protein Structure Antibody Design","2020s","Computing & AI","compute.cost","AlphaFold2 antibody-antigen docking prediction accuracy for conformational epitope fell 30% below crystallographic binding pose benchmark"),
    ("Gene Therapy Hemophilia A Factor VIII","2020s","Manufacturing","manufacturing.precision","AAV5 Factor VIII transgene expression durability fell below therapeutic range in 30% of patients after 5 years from immune silencing"),
    ("Islet Transplant Edmonton Protocol Immune","2020s","Manufacturing","manufacturing.precision","Pancreatic islet transplant insulin independence rate fell from 70% at 1 year to 30% at 5 years from progressive immune rejection"),
    ("Stem Cell Eye Disease RPE Transplant","2020s","Manufacturing","manufacturing.precision","iPSC-derived RPE cell sheet transplant visual acuity improvement in geographic atrophy fell below 5-letter ETDRS threshold at 12 months"),
    ("Liver on Chip Drug Toxicity Prediction","2020s","Manufacturing","manufacturing.precision","OOC liver chip ALT enzyme release from hepatotoxic compounds fell below 80% correlation with in vivo rat hepatotoxicity DILI threshold"),
    ("Adipose Tissue Engineering Soft Fill","2020s","Manufacturing","material.limits","Decellularized adipose matrix graft volume retention at 12 months fell below 50% from host remodeling and macrophage resorption"),
    ("Corneal Endothelium Cell Injection Therapy","2020s","Manufacturing","manufacturing.precision","Cultivated corneal endothelial cell injection density at 2000 cells/mm2 fell below specular microscopy primary graft failure threshold"),
    ("Skin Autograft Cultured Epidermal Sheet","2020s","Manufacturing","manufacturing.precision","Cultured epithelial autograft sheet fragility during intraoperative transfer caused graft take failure rate above 20% in burn units"),
    ("Periosteum Derived Bone Repair Scaffold","2020s","Manufacturing","material.limits","Periosteum-derived cell seeded PLGA scaffold mechanical strength at 4 weeks in vivo fell below cortical bone equivalency for load bearing"),
    ("Bioprinted Cartilage Ear Reconstruction","2020s","Manufacturing","manufacturing.precision","Auricular cartilage bioink chondrocyte viability after extrusion through 22G nozzle fell below 80% required for shape retention at 6 months"),
    # More energy grid
    ("Offshore HVDC Cable Subsea Splice Repair","2020s","Energy","manufacturing.precision","Subsea HVDC ±320kV cable factory splice resistance at 50MΩ·m insulation fell below CIGRE B1.40 quality test threshold"),
    ("Grid Battery Inverter Black Start Capability","2020s","Energy","manufacturing.precision","4-hour BESS inverter black start energization sequence at 100MW fell below NERC FAC-001 voltage recovery criterion at 1 minute"),
    ("Synchronous Condenser Reactive Power Grid","2020s","Energy","regulation.trust","FERC Order 827 synchronous condenser interconnection queue reactive capability requirements conflicted with state RPS procurement rules"),
    ("Floating Solar Panel Mooring Wave Load","2020s","Energy","manufacturing.precision","Floating PV HDPE pontoon HDPE stress cracking at UV exposure after 10 years fell below IEC 61215 module stress test equivalency"),
    ("Community Solar Virtual Net Metering","2020s","Energy","regulation.trust","State PUC virtual net metering tariff for community solar subscriber billing methodology varied in 35 states causing project uncertainty"),
    ("Agrivoltaic Dual Use Solar Crop Yield","2020s","Earth & Resources","sensing.observability","Bifacial agrivoltaic panel shade modeling for crop PPFD measurement at canopy level fell below ±10% uniformity for yield model calibration"),
    ("Battery Storage Wildfire Risk Management","2020s","Computing & AI","forecasting.uncertainty","BESS thermal runaway probability at elevated ambient temperature forecast for PSPS wildfire event fell outside PG&E safety model bounds"),
    ("Distributed Renewable Energy Virtual Inertia","2020s","Energy","autonomy.control","Virtual synchronous generator algorithm frequency stability at low short circuit ratio grid fell below rate-of-change-of-frequency limit"),
    ("Nuclear Waste Dry Cask Monitoring Sensor","2020s","Earth & Resources","sensing.observability","Gamma radiation sensor drift in NUHOMS dry cask storage at 100 year monitoring fell below NRC ISFSI inspection frequency requirement"),
    ("Pumped Hydro Variable Speed Reversible Machine","2020s","Energy","manufacturing.precision","Doubly-fed motor-generator variable speed reversible unit slip ring brush maintenance interval fell below 2-year target at 300MW power"),
    # Global health programs
    ("Oral Rehydration Salt Heat Stable Formulation","2020s","Manufacturing","manufacturing.precision","WHO-UNICEF ORS sachet hygroscopic degradation at 40°C/75% RH exceeded osmolality drift above WHO 245 mOsm/L limit at 6 months"),
    ("Malaria Rapid Diagnostic Test HSP2 Antigen","2020s","Computing & AI","sensing.observability","HRP2 malaria RDT false negative rate in HRP2-gene-deleted P. falciparum infections fell above 5% in high-deletion zone Africa"),
    ("Tuberculosis Xpert MTB/RIF Ultra Sensitivity","2020s","Computing & AI","sensing.observability","Xpert MTB/RIF Ultra sputum sensitivity for paucibacillary TB fell below 90% in smear-negative HIV-positive patients under WHO target"),
    ("HIV Self-Test Oral Fluid Detection Window","2020s","Computing & AI","sensing.observability","OraQuick HIV self-test oral fluid sensitivity in acute HIV (Fiebig I-II) fell below 100% due to pre-seroconversion window period"),
    ("Cholera Oral Vaccine Two Dose Coverage","2020s","Manufacturing","regulation.trust","WHO pre-qualification for single-dose OCV required protective efficacy data not available from truncated outbreak trial in DRC"),
    ("Leprosy MDT Drug Shortage Procurement","2020s","Manufacturing","regulation.trust","WHO MDT blister pack clofazimine API procurement tendering required single qualified manufacturer not maintaining minimum safety stock"),
    ("Meningitis A MenAfriVac Heat Stable","2020s","Manufacturing","manufacturing.precision","PsA-TT meningococcal conjugate vaccine thermostability at 40°C extended cold chain reached 3-month limit below African dry season requirement"),
    ("Sleeping Sickness Fexinidazole Pediatric","2020s","Manufacturing","manufacturing.precision","Fexinidazole dispersible tablet pediatric dose granulation flowability fell below 90% content uniformity in <20kg weight-band dose"),
    ("Visceral Leishmaniasis AmBisome Thermostable","2020s","Manufacturing","material.limits","Liposomal amphotericin B thermostability at 37°C for single-dose VL treatment fell below WHO EPI cold-chain exemption requirements"),
    ("Chagas Disease Benznidazole Pediatric Form","2020s","Manufacturing","manufacturing.precision","Benznidazole dispersible tablet dissolution at 30 minutes pH 6.8 fell below 85% USP specification from API particle size variability"),
    # Finance and economics tech
    ("Real Time Payments RTP Instant Settlement","2020s","Computing & AI","compute.cost","FedNow instant payment system transaction throughput at 1000 TPS fell below peak retail volume requiring infrastructure capacity upgrade"),
    ("Climate Risk Scenario TCFD Reporting AI","2020s","Computing & AI","forecasting.uncertainty","AI TCFD physical risk scenario transition pathway model uncertainty for 2050 financial portfolio stranded asset fell outside 30% confidence"),
    ("DeFi Yield Optimizer Gas Cost Ethereum","2020s","Computing & AI","compute.cost","DeFi auto-compound yield optimizer Ethereum gas cost at $50 per rebalance exceeded optimal harvest threshold for <$10k positions"),
    ("Algorithmic Trading Latency Co-location","2020s","Computing & AI","manufacturing.precision","FPGA market data processing latency at 5 nanoseconds fell above CME Group co-location one-way fiber propagation budget"),
    ("Insurance Claims NLP Auto Adjudication","2020s","Computing & AI","autonomy.control","P&C insurance claim NLP auto-adjudication denial accuracy fell below 95% from ambiguous policy coverage language interpretation"),
    ("Central Bank Systemic Risk Stress Test AI","2020s","Computing & AI","compute.cost","Fed DFAST systemic risk contagion network model simulation for 37 LISCC institutions required 72h compute exceeding quarterly submission window"),
    ("Mortgage Underwriting AI Fair Lending","2020s","Computing & AI","regulation.trust","HMDA reporting AI mortgage underwriting model required disparate impact testing under ECOA Reg B not standardized for ML models"),
    ("Supply Chain Finance Dynamic Discounting","2020s","Computing & AI","regulation.trust","SEC True Sale opinion for supply chain finance receivables securitization required bankruptcy-remote SPV structure not available for SMEs"),
    ("Satellite AIS Maritime Trade Volume Track","2020s","Computing & AI","sensing.observability","Satellite AIS vessel position deduplication for dark vessel gap detection fell below 95% accuracy from signal spoofing and collision"),
    ("Crypto Exchange Proof of Reserves Audit","2020s","Computing & AI","regulation.trust","Merkle tree proof of reserve cryptographic audit methodology lacked AICPA AT-C 305 attestation standard for exchange solvency verification"),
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
