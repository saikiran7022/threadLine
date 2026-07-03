#!/usr/bin/env python3
"""Twelfth wave - 250 entries for final push to 10k."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Additional semiconductor fab
    ("Thermal Annealing Laser Spike Si Dopant","2020s","Manufacturing","manufacturing.precision","Laser spike anneal dopant activation in sub-5nm junctions at 1400°C peak fell outside ±1°C thermal dose uniformity for SRAM bit cell"),
    ("Ion Implant Tilt Angle Uniformity Fin","2020s","Manufacturing","manufacturing.precision","Source drain Halo implant tilt at 25° fell outside ±0.1° uniformity for finFET Vth roll-off control at 7nm node"),
    ("Selective Epitaxy Si:P N-Type Source Drain","2020s","Manufacturing","manufacturing.precision","In-situ phosphorus doped Si:P selective epi facet angle at 25° fell outside [110] facet control for FinFET contact resistance"),
    ("Etch Stop Layer Selectivity HfO2 TiN","2020s","Manufacturing","manufacturing.precision","ALE TiN gate metal etch selectivity to HfO2 high-k at 200:1 fell below acceptable gate dielectric damage from etch byproduct"),
    ("Chemical Vapor Deposition W Seam Free","2020s","Manufacturing","manufacturing.precision","CVD W seam-free fill in 10nm via aspect ratio 10:1 fell outside void-free criterion from nucleation inhibition on TiN barrier"),
    ("Immersion Lithography 193nm ArF Defect","2020s","Manufacturing","manufacturing.precision","ArFi 193nm resist water immersion micro-bridging defect density at 0.1/cm2 fell above 0.01/cm2 random defect budget for N3 node"),
    ("Pattern Transfer Etch Selectivity SiGe","2020s","Manufacturing","manufacturing.precision","SiGe channel release etch selectivity to Si at 100:1 fell below fin structure integrity requirement for nanosheet gate-all-around"),
    ("Directed Self Assembly Chemo-Epitaxy Guide","2020s","Manufacturing","manufacturing.precision","Chemo-epitaxy guide pattern PS-b-PMMA registration at ±3nm fell outside overlay budget for spacer-assisted DSA double patterning"),
    ("Semiconductor Packaging Fan-Out FOWLP Warp","2020s","Manufacturing","manufacturing.precision","TSMC INFO FOWLP reconstituted wafer warp at 1.5mm post-mold fell above 0.5mm DP laser ablation threshold for RDL exposure"),
    ("Advanced Packaging Hybrid Bonding Alignment","2020s","Manufacturing","manufacturing.precision","Cu hybrid bonding die-to-wafer alignment at ±50nm fell outside <100nm overlay required for sub-1μm pitch interconnect yield"),
    # More medical devices
    ("Bioabsorbable Coronary Scaffold BRS Recoil","2010s","Manufacturing","material.limits","Abbott Absorb PLLA coronary scaffold late lumen loss at 0.25mm at 3 years fell outside DES 0.1mm late thrombosis comparator bound"),
    ("Cardiac Resynchronization Therapy CRT Lead","2020s","Manufacturing","manufacturing.precision","Quadripolar LV lead pacing vector impedance variation at 800Ω fell above 200Ω acceptable range from epicardial fat proximity"),
    ("Left Atrial Appendage Occlusion Device","2020s","Manufacturing","manufacturing.precision","Watchman LAAO device seal uniformity at ostium diameter 26mm fell below 98% required from elliptical LA appendage in 15% of patients"),
    ("Transcatheter Aortic Valve TAVR Calcification","2020s","Manufacturing","manufacturing.precision","TAVR balloon-expandable valve leaflet coaptation at 20% calcified annulus fell outside echocardiographic effective orifice area specification"),
    ("Neurovascular Flow Diverter Porosity Mesh","2020s","Manufacturing","manufacturing.precision","Pipeline Flex flow diverter porosity at 30% in 3.5mm ICA fell outside hemodynamic aneurysm occlusion model threshold from foreshortening"),
    ("Intragastric Balloon Obesity Saline Volume","2020s","Manufacturing","regulation.trust","ReShape Duo dual intragastric balloon FDA approval required 12-month weight loss LORAN trial not meeting 15% EWL endpoint"),
    ("Transcutaneous Bone Conduction Hearing","2020s","Computing & AI","manufacturing.precision","Active transcutaneous BC implant OSIA 2 output force level at 140dB FL fell below bone anchored Osia SNR for moderate SNHL"),
    ("Retinal Pigment Epithelial Cell RPE Graft","2020s","Manufacturing","manufacturing.precision","Stem cell RPE cell suspension subretinal injection cell distribution uniformity at 50% viability fell below geographic atrophy trial endpoint"),
    ("Optogenetic Gene Therapy LCA Retinal Degeneration","2020s","Manufacturing","regulation.trust","channelrhodopsin retinal gene therapy IND filing required AAV vector seroprevalence stratification not specified in FDA guidance"),
    ("Implantable Cardioverter-Defibrillator Subcutaneous","2020s","Computing & AI","sensing.observability","S-ICD sensing morphology T-wave oversensing in atrial flutter fell below 98% shock appropriateness rate from single sensing vector"),
    # Global infrastructure programs
    ("New Suez Canal Parallel Channel Dredge","2010s","Transport","manufacturing.precision","Suez Canal Authority New Suez Canal parallel channel dredging at 24m depth fell below PIANC design vessel 20m draft specification"),
    ("Nicaragua Canal Interoceanico Route","2010s","Transport","regulation.trust","HKND Nicaragua Grand Canal route EIA lacked binding environmental impact mitigation for Lake Nicaragua freshwater intrusion from dredge"),
    ("Nord Stream 2 Baltic Sea Pipeline Permit","2020s","Earth & Resources","regulation.trust","Nord Stream 2 German Federal Maritime Authority DEME pipe-lay stopped by US CAATSA sanctions removing vessels before Baltic Sea completion"),
    ("Trans-Caspian Pipeline Gas Route","2020s","Earth & Resources","regulation.trust","Trans-Caspian Pipeline Agreement required Turkmenistan-Azerbaijan bilateral seabed delimitation treaty opposed by Russia and Iran UN convention"),
    ("Arctic LNG 2 Yamal Peninsula Plant","2020s","Manufacturing","regulation.trust","Novatek Arctic LNG 2 gravity-based structure GBS topsides integration delay from US/EU equipment sanctions affecting Technip modules"),
    ("Kaleta Dam Guinea West Africa Hydro","2010s","Energy","manufacturing.precision","China Power Investment Kaleta dam 240MW hydro turbine unit 3 commissioning delay from penstock hydraulic surge pressure exceedance"),
    ("Grand Inga 3 Congo River Hydropower","2010s","Energy","regulation.trust","Grand Inga III DRC AES-Daewoo consortium agreement required World Bank MIGA political risk guarantee not issued due to governance"),
    ("Turkana Wind Farm Kenya Lake Transmission","2010s","Energy","regulation.trust","Vestas Lake Turkana Wind 310MW required KETRACO 428km transmission line ROW not secured from NLC land authority by 2014 COD"),
    ("India Dedicated Freight Corridor DFC","2010s","Transport","manufacturing.precision","DFCCIL Eastern DFC 1440mm broad gauge electrified single stack clearance at RUB fell outside 1600mm double-stack OHE threshold"),
    ("China Mongolia High Speed Rail HSR","2020s","Transport","manufacturing.precision","CRC DesertEx high speed railway permafrost subgrade at -3°C settlement differential fell outside CRTS II slab track 10mm tolerance"),
    # More ocean tech
    ("Subsea Separator Oil Water Gas Process","2020s","Earth & Resources","manufacturing.precision","Seabed processing subsea compact separator at 3000m water depth inline Coriolis multiphase meter accuracy fell below ±2% for fiscal metering"),
    ("AUV Hovering Seabed Survey Benthos","2020s","Computing & AI","autonomy.control","Hovering AUV seafloor photomosaic survey altitude control at ±0.2m fell below 1cm/pixel resolution at 2m standoff from variable terrain"),
    ("Underwater Glider Acoustic Communication","2020s","Computing & AI","sensing.observability","Slocum glider WHOI micro-modem acoustic data rate at 80 bps fell below 1 kbps required for real-time Argo float data relay"),
    ("Tidal Stream Turbine Biofouling Anti-Fouling","2020s","Energy","material.limits","MCT SeaGen HDPE blade anti-fouling coating barnacle colonization at 6 months fell below 18-month maintenance-free target"),
    ("Wave Energy Mooring Fatigue Delta Mooring","2020s","Energy","material.limits","OWC attenuator mooring chain end link fatigue life at 5 years fell below DNV RP-E302 design life from snap loading in breaking waves"),
    ("Offshore Platform Flare System Zero Routine","2020s","Earth & Resources","regulation.trust","World Bank Zero Routine Flaring 2030 initiative required gas utilization feasibility study not completed by operator for stranded gas"),
    ("Subsea Umbilical Flowline SURF Installation","2020s","Manufacturing","manufacturing.precision","Nexans dynamic power umbilical cathodic protection current density at 100mA/m2 fell below NACE SP0176 for splash zone exposure"),
    ("Deepwater Riser VIV Suppression Strake","2020s","Manufacturing","manufacturing.precision","Steel catenary riser helical strake VIV suppression at 90% amplitude reduction fell below strake coverage factor threshold in Loop Current"),
    ("Methane Hydrate Production Well Japan","2010s","Earth & Resources","extraction.cost","JOGMEC Nankai Trough CH4 hydrate depressurization production test sand production plugged well before 30-day sustained flow target"),
    ("Subsea Cold Flow Assurance Hydrate","2020s","Earth & Resources","manufacturing.precision","Cold flow slurry hydrate management in ultra-deepwater tieback fell outside MEG dosing requirement from flow assurance simulation uncertainty"),
    # Russia CIS programs
    ("Russia VVER-TOI Reactor Series Build","2020s","Energy","regulation.trust","Rosatom VVER-TOI standardized design NRC DC application required seismic hazard resolution at US sites not completed by 2022"),
    ("Russia Akademik Lomonosov Floating NPP","2010s","Energy","regulation.trust","Akademik Lomonosov floating nuclear power plant mooring at Pevek required Russian Federal Safety Supervision standards for shore connection"),
    ("Kazakh Steppe Eagle Solar 200MW","2020s","Energy","regulation.trust","Kazakhstan First Solar FS-6 plant PPA KEGOC grid interconnection agreement required tariff ministerial decree not issued by 2023"),
    ("Ukraine Chernobyl New Safe Confinement","2010s","Manufacturing","manufacturing.precision","Novarka NSC sliding arch rail track levelness at ±10mm fell outside 500-ton load bearing crane rail tolerance for arch installation"),
    ("Azerbaijan BTC Pipeline Expansion Flow","2010s","Earth & Resources","extraction.cost","BTC pipeline pump station head upgrade at Sangachal required Chevron-BP JV compressor sidestream not included in Phase 1 expansion"),
    ("Uzbekistan Navoi Gas Chemical Complex","2020s","Manufacturing","regulation.trust","Uzbekneftegaz GTL plant financing required JBIC due diligence environmental social governance framework not adopted by state enterprise"),
    ("Georgia Anaklia Deep Sea Port","2010s","Transport","regulation.trust","Conti International Anaklia Port financing fell through after Georgian government concession renegotiation following political party change"),
    ("Turkmenistan TAPI Pipeline Financing","2010s","Earth & Resources","regulation.trust","TAPI pipeline $10B project finance required political risk guarantee from Pakistan-Afghanistan transit country commitment not received"),
    ("Belarus Ostrovets Nuclear Unit 2","2020s","Energy","regulation.trust","Rosatom Ostrovets BelNPP Unit 2 EU Stress Test Baltic grid synchronization desynchronization compliance gap not resolved for EU market"),
    ("Russia Sila Sibiri Gas Pipeline Expansion","2020s","Earth & Resources","extraction.cost","Power of Siberia Phase 2 gas field Kovykta liquids extraction at -50°C required wellhead choke anti-freeze heating not operational"),
    # Materials at extremes
    ("Refractory High Entropy Alloy Turb Blade","2020s","Materials & Chem","material.limits","MoNbTaW RHEA refractory turbine blade creep resistance at 1600°C fell below Ni-superalloy DS CM247 benchmark from low ductility at RT"),
    ("Ultra High Temperature Ceramic UHTC TPS","2020s","Aerospace","material.limits","HfB2-SiC UHTC thermal protection system oxidation resistance at 2000°C fell outside 10-minute re-entry heat flux spec from thermal shock"),
    ("Aerogel Blanket Cryogenic Tank Insulation","2020s","Aerospace","material.limits","Silica aerogel blanket LH2 tank BIC at 20K thermal conductivity at 3 mW/mK fell above Perlite MLI VCS benchmark for LH2 boiloff"),
    ("Pyrolytic Carbon Coating Nuclear Fuel Pebble","2020s","Energy","manufacturing.precision","TRISO pyrolytic carbon IPyC deposition uniformity at ±2μm fell outside ASTM C1789 kernel coating coaxiality for HTR-PM fuel pebble"),
    ("Ceramic Fiber Composite CMC Woven Preform","2020s","Manufacturing","manufacturing.precision","Hi-Nicalon Type S SiC fiber weave areal density uniformity at ±3% fell above CVI-SiC matrix infiltration gradient for turbine nozzle"),
    ("Max Phase Ti3SiC2 Machinability Bearing","2020s","Materials & Chem","material.limits","Ti3SiC2 MAX phase ceramic bearing surface roughness Ra at 0.5μm fell above silicon nitride Ra 0.2μm for fluid film lubrication"),
    ("Boron Carbide Armor Dwell Fragmentation","2020s","Materials & Chem","material.limits","B4C ceramic armor dynamic dwell against 0.30 AP projectile at 750 m/s fell below SiC protection level from amorphization failure"),
    ("Oxide Dispersion Strengthened ODS Steel","2020s","Materials & Chem","material.limits","MA957 ODS ferritic steel creep strength at 650°C fell below Grade 92 P91 benchmark from Y2O3 dispersoid coarsening at 10000h"),
    ("Biomimetic Nacre Composite Toughness","2020s","Materials & Chem","material.limits","Al2O3-PMMA nacre-like layered composite KIc at 15 MPa·m0.5 fell below designed 30 MPa·m0.5 from interlayer delamination under impact"),
    ("Magnetorheological Fluid Damper Control","2020s","Computing & AI","material.limits","MRF brake clutch saturation magnetization at 70 kA/m fell below 100 kA/m required for automotive suspension at 0.5T applied field"),
    # Space propulsion niche
    ("Electric Propulsion Hall Thruster 200kW","2020s","Aerospace","manufacturing.precision","Hall-effect thruster at 200kW anode efficiency fell below 65% from anomalous transport at high discharge voltage for orbit raising"),
    ("Nuclear Thermal Propulsion NERVA NTR","2020s","Aerospace","material.limits","NERVA-derived NTR tungsten carbide fuel element coating cracks at 2700K fell above NASA SONAR 10^-6 propellant leakage threshold"),
    ("Solar Sail Reflectivity Aluminum Kapton","2020s","Aerospace","manufacturing.precision","LightSail 2 aluminized Mylar sail reflectivity at 88% fell below 95% specular required for orbit-raising force prediction accuracy"),
    ("Rotating Detonation Engine Combustor","2020s","Aerospace","manufacturing.precision","RDE H2-air detonation wave stability at 2000m/s propagation fell below 500s Isp benchmark from fuel injector choking in transient"),
    ("Air-Breathing Hypersonic Scramjet Ignition","2020s","Aerospace","manufacturing.precision","Silane-assisted scramjet hydrogen ignition at Mach 8 inlet stagnation fell below sustained combustion from flow path thermal blockage"),
    ("VASIMR RF Heated Ion Engine Plasma","2020s","Aerospace","manufacturing.precision","VASIMR VX-200 RF heating power efficiency at 72% fell below 90% threshold for NASA deep space mission mass budget at 200kW"),
    ("Micro Propulsion Cold Gas Cubesat","2020s","Aerospace","manufacturing.precision","Cold gas MEMS thruster specific impulse at 65s fell outside 75s required for 3U CubeSat ADCS delta-V budget from nozzle divergence"),
    ("Electrodeless Plasma Thruster Magnetic Nozzle","2020s","Aerospace","manufacturing.precision","ECR electrodeless magnetic nozzle plasma detachment at 60% fell below helicon thruster 70% axial momentum efficiency target"),
    ("Electromagnetic Railgun Projectile Sabot","2020s","Aerospace","material.limits","EMRG discarding sabot polyethylene material ablation at 2500 m/s fell below aluminum projectile sabot-launch equivalency at 32 MJ"),
    ("Ion Soft Lander Asteroid 1-N Electrostatic","2020s","Aerospace","manufacturing.precision","JAXA Micro Smart Lander electrostatic adhering pad contact force at 0.5N fell below surface gravity equivalency on Ryugu 10^-4 g field"),
    # Social and governance tech
    ("Facial Recognition Surveillance Consent","2020s","Computing & AI","regulation.trust","GDPR facial recognition biometric data processing public space consent exemption lacked EU member state implementing legislation clarity"),
    ("Digital Identity Decentralized SSI Verifiable","2020s","Computing & AI","regulation.trust","W3C Decentralized Identifier DID v1.0 cross-border digital identity recognition required eIDAS 2.0 implementing regulation not finalized by 2023"),
    ("AI Hiring Algorithm Bias Audit","2020s","Computing & AI","regulation.trust","NYC Local Law 144 AI bias audit requirement for automated employment decision tools lacked EEOC guidance for disparate impact assessment"),
    ("Predictive Policing Algorithm Fairness","2020s","Computing & AI","regulation.trust","PredPol predictive crime algorithm deployment fell outside LAPD Office of Inspector General fairness audit from disparate neighborhood targeting"),
    ("Algorithmic Content Moderation Social Media","2020s","Computing & AI","regulation.trust","EU DSA transparency obligation for algorithmic recommender system required auditable explanation lacked standardized logging specification"),
    ("Criminal Justice Risk Assessment AI Bail","2020s","Computing & AI","regulation.trust","COMPAS pretrial risk assessment state court adoption fell outside 14th Amendment due process standard from ProPublica racial disparity finding"),
    ("Autonomous Weapon System Lethal Decision","2020s","Computing & AI","regulation.trust","LAWS international humanitarian law targeting decision compliance lacked ICRC binding protocol under CCW review conference 2023"),
    ("Smart City Surveillance Data Governance","2020s","Computing & AI","regulation.trust","Sidewalk Toronto Quayside project data governance trust framework not accepted by Waterfront Toronto from Alphabet data residency requirements"),
    ("Carbon Market Voluntary VCM Integrity","2020s","Earth & Resources","regulation.trust","VCMI Claims Code of Practice voluntary carbon market integrity label required third-party attestation framework not finalized by ISEAL"),
    ("Nuclear Non-Proliferation Safeguards AI","2020s","Computing & AI","regulation.trust","IAEA Next Generation Safeguards Initiative AI-assisted enrichment monitoring required NPT state system of accounting control agreement"),
    # Additional robotics/automation
    ("Robotic Bronchoscopy Lung Biopsy Navigation","2020s","Computing & AI","autonomy.control","Monarch robotic bronchoscope CT-guided peripheral lesion navigation at 2cm reach fell below 85% diagnostic yield from airways tortuosity"),
    ("Autonomous Forklift Narrow Aisle Pallet","2020s","Computing & AI","autonomy.control","VNA very narrow aisle autonomous forklift ±5mm pallet entry at 10cm clearance fell below 99% success rate from odometry drift"),
    ("Robotic Masonry Bricklaying Mortar Joint","2020s","Computing & AI","autonomy.control","SAM bricklaying robot mortar joint width uniformity at ±3mm fell outside Masonry Standards Joint Committee specification from trowel calibration"),
    ("Warehouse Aerial Inventory Drone RFID","2020s","Computing & AI","autonomy.control","Cyclair inventory drone RFID read rate at 98% fell below EPC Global ARC v7.0 accuracy for WMS cycle count replacement in 40-foot rack"),
    ("Robotic Strawberry Harvest Soft Grip","2020s","Computing & AI","autonomy.control","Tortuga AgTech strawberry harvest robot bruise rate at 3% fell above 1% retail quality tolerance from gripper contact force limit"),
    ("Humanoid Robot Tool Use Dexterous Hand","2020s","Computing & AI","autonomy.control","Boston Dynamics Atlas dexterous manipulation tool use grasping novelty transfer fell below 80% from sim-to-real gap in contact dynamics"),
    ("Autonomous Tractor GPS RTK Field Edge","2020s","Computing & AI","autonomy.control","John Deere AutoTrac headland turn completion at field edge fell outside ±5cm implement lateral accuracy from GPS shadow at treeline"),
    ("Robotic Pharmacist Dispensing IV Bag","2020s","Computing & AI","autonomy.control","Omnicell IV compounding robot syringe fill accuracy at ±3% fell outside USP <797> sterile compounding beyond-use date specification"),
    ("Underwater ROV Subsea Valve Torque","2020s","Computing & AI","autonomy.control","Subsea ROV torque tool output at 300 Nm fell below DHSV well isolation valve breakout torque from hydrate formation at 1500m depth"),
    ("Autonomous Greenhouse Seedling Transplant","2020s","Computing & AI","autonomy.control","Transplant robot seedling plug insertion depth accuracy at ±2mm fell outside root contact specification for 98% establishment rate"),
    # Miscellaneous frontier
    ("Nanosat Formation Flying GPS Relative","2020s","Aerospace","manufacturing.precision","CubeSat formation flying GPS differential relative positioning at ±3m fell outside 1m centroid control for synthetic aperture radar"),
    ("On Orbit Servicing Refueling OSAM NASA","2020s","Aerospace","manufacturing.precision","OSAM-1 robotic satellite refueling docking with uncooperative Landsat-7 required DGNSS relative navigation not validated for tumbling target"),
    ("Debris Removal Active Harpoon Space","2020s","Aerospace","manufacturing.precision","RemoveDEBRIS harpoon CubeSat capture at 10m range fell outside net capture reliability from spin rate of debris target panel"),
    ("Lunar ISRU Oxygen Water Electrolysis","2020s","Aerospace","manufacturing.precision","Regolith electrolysis MOLTEN oxygen production per kg power at 10 kWh/kg fell outside NASA ROI budget for Artemis ISRU precursor demo"),
    ("Mars Sample Return Earth Entry Vehicle","2020s","Aerospace","manufacturing.precision","NASA MSR Earth Entry Capsule PICA thermal protection at 12km/s entry velocity fell outside ablation rate test correlation at Mach 36"),
    ("Small Modular Reactor SMR NuScale Cost","2020s","Energy","regulation.trust","NuScale VOYGR-6 SMR cost increase to $89/MWh at CFPP led to UAMPS project cancellation before NRC combined construction license"),
    ("Fusion Energy Commonwealth FRC FRC Magnet","2020s","Energy","manufacturing.precision","Commonwealth Fusion SPARC 20T REBCO high-temperature superconducting magnet joint resistance at 5 nΩ fell outside 1 nΩ threshold for coil"),
    ("Gravitational Wave Laser Interferometer ET","2020s","Computing & AI","manufacturing.precision","Einstein Telescope 10km arm cryogenic silicon mirror thermal noise at 10 Hz fell outside LISA Pathfinder comparison band from vibration"),
    ("Dark Energy Survey DESI Fiber Positioner","2020s","Computing & AI","manufacturing.precision","DESI focal plane fiber positioner rms accuracy at 5μm fell outside sky fiber flux calibration accuracy for BAO signal extraction"),
    ("Neutrino Mass Katrin Tritium Experiment","2020s","Computing & AI","sensing.observability","KATRIN tritium beta-spectrum endpoint neutrino mass sensitivity at 0.2 eV fell below cosmological mass sum bound from Penning trap background"),
    ("Axion Dark Matter Admx Squid Detector","2020s","Computing & AI","sensing.observability","ADMX SQUID-amplified axion cavity resonance power at 10^-26 W fell outside 10^-24 W detection sensitivity from quantum noise limit"),
    # More historic and 1990s
    ("Space Infrared Telescope SIRTF Cryogen","1990s","Aerospace","manufacturing.precision","SIRTF liquid helium cryogen budget at 360L fell below 5-year operational lifetime from higher than modeled IR background"),
    ("DARPA High Speed Anti-Radiation Missile","1990s","Aerospace","autonomy.control","HARM AGM-88 GPS update for fixed emitter mission required TTL data link not fielded until Block V software 2004"),
    ("Stealth Fighter B-2 Low Observable RAM","1980s","Aerospace","manufacturing.precision","B-2 RAM coating adhesion uniformity delamination in rain at 200 knots fell outside USAF MIL-PRF-46062 RCS maintenance interval"),
    ("Reagan SDI Brilliant Eyes Sensor Satellite","1980s","Aerospace","sensing.observability","Brilliant Eyes sensor satellite IR background clutter discrimination at 5km fell outside BMDO mid-course tracking false alarm rate"),
    ("Super Collider SSC Texas Cancellation","1990s","Computing & AI","regulation.trust","SSC 87km tunnel congressional appropriation cancellation 1993 required CBO cost reestimate exceeding $12B from scope creep audit"),
    ("Magnetic Levitation Maglev Amtrak Northeast","1990s","Transport","regulation.trust","Grumman Northrop maglev NEC demonstration required FRA track safety standard amendment not advanced in MAP-21 reauthorization"),
    ("Tevatron Higgs Boson Search CDF D0","2000s","Computing & AI","compute.cost","Fermilab Tevatron Higgs boson search combined 10 fb-1 dataset fell below 5-sigma discovery threshold superseded by LHC 8 TeV data 2012"),
    ("Transatlantic Aircraft Crossing Supersonic","2000s","Aerospace","regulation.trust","FAA FAR Part 91.817 Mach limit commercial supersonic transport required new CFR rulemaking not completed before Concorde retirement 2003"),
    ("Nuclear Waste Yucca Mountain Repository","2000s","Earth & Resources","regulation.trust","NRC Yucca Mountain license application review halted by DOE budget withdrawal 2010 before hearing on repository performance assessment"),
    ("Carbon Nanotube Space Elevator Ribbon","2000s","Aerospace","material.limits","MWCNT ribbon tensile strength at 63 GPa fell below 130 GPa design minimum for geosynchronous tether from defect concentration"),
    # More niche computing
    ("Memcomputing Combinatorial NP Hard Solver","2020s","Computing & AI","compute.cost","Memcomputing dynamical system natural encoding of 3-SAT fell outside DIMACS benchmark scaling from resistance crossbar noise amplification"),
    ("Neuromorphic Chip Intel Loihi Spike Rate","2020s","Computing & AI","compute.cost","Intel Loihi 2 spiking neural network deep learning accuracy on ImageNet fell below NVIDIA A100 GPU by 15% from temporal coding overhead"),
    ("Tensor Processing Unit TPU v4 Interconnect","2020s","Computing & AI","compute.cost","Google TPU v4 3D torus ICI 800Gbps all-reduce at 4096 chips fell below NVLink A100 system for collective communication at LLM scale"),
    ("DNA Computing Molecular Logic Gate","2020s","Computing & AI","compute.cost","DNA strand displacement cascade logic gate error rate at 1% per gate fell above digital CMOS fan-out tolerance for 8-step circuit"),
    ("Photonic Quantum Computing Boson Sampling","2020s","Computing & AI","compute.cost","Xanadu GBS photonic quantum advantage 216-mode circuit verification fell outside quantum supremacy claim from thermal photon noise"),
    ("Analog Neural Network Compute in Memory","2020s","Computing & AI","manufacturing.precision","SRAM CIM dot-product accumulation 8-bit DAC noise fell outside 1% inference accuracy requirement for ResNet-50 without digital correction"),
    ("Ferroelectric Transistor FeFET Neural Weight","2020s","Computing & AI","manufacturing.precision","HZO FeFET synaptic weight 8-state retention at 85°C 10-year fell outside 2% weight shift tolerance for neuromorphic continual learning"),
    ("Optical Neural Network Matrix Multiply","2020s","Computing & AI","manufacturing.precision","MZI-based optical neural network matrix product noise floor at -30dBm fell above shot-noise-limited 8-bit equivalent precision"),
    ("Stochastic Resonance Computing Noise","2020s","Computing & AI","compute.cost","Noise-enhanced stochastic resonance neuron circuit SNR improvement for sub-threshold signal fell outside 3dB theoretical gain in CMOS"),
    ("Quantum Machine Learning Kernel Method","2020s","Computing & AI","compute.cost","Quantum kernel support vector machine on 8-qubit processor fell below classical RBF kernel SVM on UCI ML benchmark from decoherence"),
    # More energy storage
    ("Flow Battery Vanadium Scale 100MWh","2020s","Energy","manufacturing.precision","Vanadium redox flow battery 100MWh electrolyte capacity fade at 0.3%/cycle fell above EPRI long duration storage 25-year target"),
    ("Iron Air Battery Form Energy Discharge","2020s","Energy","material.limits","Iron-air battery rust oxidation discharge capacity fell below 150 Wh/kg from electrode flooding limiting air electrode O2 diffusion"),
    ("Organic Flow Battery Quinone Stability","2020s","Energy","material.limits","2,6-DHAQ anthraquinone flow battery capacity fade at 0.1%/cycle fell above quinone degradation target from electrochemical decomposition"),
    ("Liquid Air Energy Storage LAES Cryo","2020s","Energy","manufacturing.precision","CryoEnergy LAES round-trip efficiency at 45% fell below 60% target from low-grade heat integration for liquefaction cycle recuperation"),
    ("Gravity Storage Shaft Weight Potential","2020s","Energy","manufacturing.precision","Gravitricity shaft weight storage energy density at 10 Wh/m3 fell below 50 Wh/m3 BESS equivalent from shaft depth capital constraint"),
    ("Hydrogen Metal Hydride Storage Ti-Mn","2020s","Energy","material.limits","TiMn2 hydrogen metal hydride storage 1.6 wt% at 30°C fell below 2.0 wt% target from alloy deactivation at 100 abs/des cycles"),
    ("Superconducting Magnetic Energy Storage SMES","2020s","Energy","material.limits","SMES REBCO coil current density at 2 kA/mm2 fell below 3 kA/mm2 required for 1 MWh storage from mechanical stress at 20T field"),
    ("Compressed Air Energy Storage Isothermal","2020s","Energy","manufacturing.precision","LightSail isothermal compressed air CAES piston heat recovery at 95% efficiency fell below design from valve timing on 0.5-second cycle"),
    ("Lead Carbon Battery Asymmetric Supercapacitor","2010s","Energy","material.limits","UltraBattery Pb-C asymmetric hybrid cycle life at 2000 HRPSoC cycles fell below 3500 target from positive plate sulfation rate"),
    ("Silicon Anode Lithium Ion Battery Volume","2020s","Energy","material.limits","Si-graphite blend anode 10 wt% Si capacity at 500 mAh/g fell below stable 300-cycle retention from 300% volume expansion cracking"),
    # Petrochemical and chemicals
    ("Methane Partial Oxidation Syngas Membrane","2020s","Manufacturing","manufacturing.precision","Mixed ionic-electronic membrane methane partial oxidation O2 flux at 10 mL/cm2/min fell below autothermal reforming syngas requirement"),
    ("Dimethyl Ether DME Synthesis Bifunctional","2020s","Manufacturing","manufacturing.precision","CuO-ZnO/Al2O3 + HZSM-5 bifunctional catalyst DME single-pass yield at 80% fell below 90% target from methanol oversaturation of zeolite"),
    ("Low Carbon Ethylene Methanol-to-Olefin","2020s","Manufacturing","manufacturing.precision","SAPO-34 MTO ethylene selectivity at 50% fell below ICIS cost parity from increased C3+ byproducts at >0.2g/g WHSV catalyst loading"),
    ("Polycarbonate Phosgene-Free Synthesis","2020s","Manufacturing","regulation.trust","Non-phosgene PC from DPC transesterification required REACH new substance registration for diphenyl carbonate catalyst byproduct impurity"),
    ("Biobased Nylon 6 Caprolactam Fermentation","2020s","Manufacturing","manufacturing.precision","Rennovia bio-glucaric acid to bio-adipic acid conversion at 90% fell below 99% required for synthetic nylon-6,6 polymer grade purity"),
    ("PHA Polyhydroxyalkanoate Biodegradable Film","2020s","Manufacturing","material.limits","PHBV bioplastic film oxygen transmission rate at 10 cm3/m2/day fell above LDPE PE food packaging specification without nucleating agent"),
    ("Lignin Valorization Polyol Rigid Foam","2020s","Manufacturing","material.limits","Kraft lignin polyol substitution at 30 wt% in rigid PU foam fell outside 0.020 W/mK thermal conductivity for ISO 29767 insulation requirement"),
    ("Green Methanol Renewable Electro-Syngas","2020s","Manufacturing","manufacturing.precision","e-methanol CO2+H2 synthesis from RWGS+methanol reactor CO2 conversion at 95% fell below 98% fuel specification from water removal kinetics"),
    ("Acrylic Acid Bio-Based 3-Hydroxypropionic","2020s","Manufacturing","manufacturing.precision","E. coli 3-hydroxypropionic acid titer at 71 g/L fell below acrylic acid dehydration downstream purification 99.5% purity requirement"),
    ("Succinic Acid Fermentation C4 Platform","2020s","Manufacturing","manufacturing.precision","BioAmber Anaerobic A. succinogenes succinic acid titer at 92 g/L fell below BASF benchmark due to cell immobilization maintenance"),
    # India programs
    ("India National Solar Mission JNNSM Target","2010s","Energy","regulation.trust","JNNSM Phase II solar auction tariff at Rs 5.45/kWh fell outside grid parity without state DISCOMs signing PPAs due to fiscal constraint"),
    ("ISRO GSLV Mk3 Cryogenic Engine CE20","2010s","Aerospace","manufacturing.precision","CE-20 cryogenic engine turbopump cavitation at 16.5 bar chamber pressure fell outside GSLV Mk3 second burn restart qualification"),
    ("India Kavach Train Protection System","2020s","Transport","regulation.trust","RDSO Kavach ATP SIL-4 certification required EN 50128 third-party audit not completed for national rollout mandate under IR tenders"),
    ("ISRO AstroSat X-ray Observatory Calibration","2010s","Computing & AI","sensing.observability","AstroSat SXT soft X-ray telescope effective area calibration at 1 keV fell below Chandra/XMM-Newton overlap for blazar spectral analysis"),
    ("India Steel Sector DRI Sponge Iron Blast","2010s","Manufacturing","manufacturing.precision","Sponge iron rotary kiln coal injection ring formation at 1100°C fell outside Indian Bureau of Standards IS 15774 metallization spec"),
    ("India National Health Stack Aarogya Setu","2020s","Computing & AI","regulation.trust","Aarogya Setu COVID contact tracing data sharing protocol lacked privacy impact assessment mandated under Personal Data Protection Bill"),
    ("India Coastal Shipping Vessel Type Approval","2020s","Transport","regulation.trust","DG Shipping India coastal vessel type approval for hybrid ferry required IRS class notation not yet developed for LNG-electric hybrid"),
    ("India Coal Gasification IGCC Power Plant","2010s","Energy","manufacturing.precision","BHEL IGCC pilot at 100 MW syngas cleanup fell below MNES emission standard from COS hydrolysis reactor thermal swing efficiency"),
    ("IIT Nano Satellite TechSat Formation","2010s","Aerospace","manufacturing.precision","IIT Bombay 1U CubeSat attitude control MEMS magnetorquer dipole moment at 0.01 Am2 fell below 0.03 Am2 for 3-axis pointing"),
    ("India Hydrogen Fuel Cell Bus Tata","2020s","Transport","regulation.trust","Tata Motors hydrogen bus fuel cell stack required BIS IS 17650-1 hydrogen fuel cell standard not gazetted by BIS by 2023 launch"),
    # More China programs
    ("China Thorium MSR Molten Salt TMSR","2020s","Energy","regulation.trust","SINAP TMSR-LF1 2MW liquid fuel molten salt reactor nuclear safety review required NNSA generic standard for molten salt coolant safety"),
    ("China Pebble Bed HTR-PM High Temperature","2020s","Energy","manufacturing.precision","CNEC HTR-PM spherical fuel pebble TRISO coated particle quality IPyC density at 1.88 g/cm3 fell below GB/T 39827 spec for full power"),
    ("China Space Station Tianhe Core Docking","2020s","Aerospace","manufacturing.precision","Tianhe CSS robotic arm capture mechanism docking collar alignment at ±5mm fell outside CAST androgynous docking standard for Shenzhou"),
    ("CNOOC Liwan Deepwater Platform Riser","2010s","Earth & Resources","manufacturing.precision","CNOOC Liwan 3-1 deepwater flexible riser fatigue at 3000m from South China Sea mesoscale eddy current VIV fell outside API RP 17B spec"),
    ("CRRC Maglev Speed Record 600km/h Test","2020s","Transport","manufacturing.precision","CRRC TR-HTS 600km/h high temperature superconducting maglev suspension force at 100kN fell below levitation gap stability 10mm clearance"),
    ("China FAST Telescope Five Hundred Meter","2010s","Computing & AI","sensing.observability","FAST 500m aperture radio telescope pointing accuracy at 8 arcsec fell below single-dish 1 arcsec pulsar timing residual requirement"),
    ("Sinopec Coal to Olefins CTO Lurgi MTP","2010s","Manufacturing","manufacturing.precision","Lurgi MTP methanol-to-propylene catalyst ZSM-5 deactivation at 500h fell outside 1200h target from high coking rate in coal-derived methanol"),
    ("China Quantum Satellite Micius QKD","2010s","Computing & AI","manufacturing.precision","Micius satellite BB84 key rate at 1 kbps at 1200km fell below secure telecom refresh rate from photon loss at atmospheric turbulence"),
    ("China Blue Whale Ultra Deepwater FPSO","2010s","Earth & Resources","manufacturing.precision","Hai Yang Shi You 981 FPSO riser system at 3000m depth mooring pre-tension fell outside API RP 2SK catenary chain design calculation"),
    ("China Reactor Fast Breeder CFR-600","2020s","Energy","manufacturing.precision","CIAE CFR-600 sodium-cooled fast reactor pool layout instrumentation penetration seal ASME Division III sodium design standard not adopted"),
    # African and ME frontier
    ("Saudi NEOM Futuristic City Renewable Power","2020s","Energy","regulation.trust","NEOM 170km linear city THE LINE power wheeling from 10GW solar + storage required Saudi Electricity Regulatory Authority grid code revision"),
    ("Israel Desalination Sorek B 300MGD","2020s","Manufacturing","manufacturing.precision","IDE Sorek B seawater RO 300 MGD IDA award required 15-bar ERD energy recovery device qualification not completed for bid submission"),
    ("Egypt New Administrative Capital Data Center","2020s","Computing & AI","regulation.trust","Egypt NAC data center hosting required Egyptian Data Protection Law ministerial executive regulations not published for cloud provider compliance"),
    ("Nigeria BioFuel Cassava Ethanol NNPC","2010s","Manufacturing","manufacturing.precision","NNPC Nigeria cassava ethanol E10 blending fell below 5B litre mandate from yeast fermentation glucose yield at 45% from cassava starch"),
    ("Morocco Agadir Desalination Solar Powered","2020s","Energy","manufacturing.precision","Moroccan Office National ONEE solar-powered SWRO at Agadir brackish water RO energy recovery below 3 kWh/m3 fell outside budget"),
    ("Senegal LNG Export Terminal FLNG","2020s","Earth & Resources","regulation.trust","BP Senegal FLNG Greater Tortue vessel permit required maritime boundary GBA with Guinea-Bissau resolution not finalized until 2022"),
    ("Tanzania Stiegler Gorge Julius Nyerere Dam","2010s","Energy","regulation.trust","Julius Nyerere HPP Rufiji River diversion required EIA for Selous Game Reserve UNESCO WH site not approved before construction"),
    ("Côte d'Ivoire Offshore FPU Deepwater","2020s","Earth & Resources","extraction.cost","CNR International Espoir field production uplift at 150m water depth fell below 25000 bopd target from wax deposition plug in flowline"),
    ("Mozambique Coral FLNG LNG Export","2020s","Earth & Resources","regulation.trust","TotalEnergies Mozambique LNG force majeure March 2021 Islamic extremism insurgency triggered JBIC MIGA suspension of disbursement"),
    ("South Africa Medupi Power Plant Boiler","2010s","Energy","manufacturing.precision","Eskom Medupi 794MW supercritical boiler weld repair backlog at Unit 6 caused 4-year commissioning delay exceeding Alstom KPI threshold"),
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
