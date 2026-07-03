#!/usr/bin/env python3
"""Ninth wave - 200 more unique entries."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Semiconductor / chip manufacturing continued
    ("EUV Mask Absorber Low Reflectivity TaN","2020s","Manufacturing","manufacturing.precision","TaN EUV mask absorber actinic at-wavelength reflectivity measurement at 0.5% fell below SEMATECH defect sensitivity benchmark"),
    ("Deep Trench Capacitor DRAM Storage Node","2020s","Manufacturing","manufacturing.precision","Deep trench 100:1 AR etch uniformity for DRAM storage node capacitor fell outside ±2% depth tolerance across 300mm wafer"),
    ("GAA MBCFET Process Variability Control","2020s","Manufacturing","manufacturing.precision","Gate-all-around multi-bridge-channel FET nanosheet width LWR at 0.3nm 3-sigma fell above circuit performance guard-band"),
    ("Cu-Cu Direct Bonding Wafer Interface Void","2020s","Manufacturing","manufacturing.precision","Cu-Cu thermocompression direct bonding interface void density at >10^3/cm2 fell above HBM stacking yield loss model for chiplet"),
    ("Atomic Layer Etch ALE Silicon Uniformity","2020s","Manufacturing","manufacturing.precision","Thermal ALE silicon etch per cycle uniformity at ±0.01nm fell outside HF/DMSO dose uniformity required for FinFET fin shape"),
    ("Plasma Atomic Layer Deposition HfO2 EOT","2020s","Manufacturing","manufacturing.precision","PEALD HfO2 high-k dielectric EOT at 0.5nm uniformity fell outside ±0.02nm required for 3nm node gate stack capacitance"),
    ("CMP Tungsten Plug Dishing Erosion","2020s","Manufacturing","manufacturing.precision","W-CMP tungsten plug dishing at 20nm contact resistance fell above 15 ohm target from slurry selectivity ratio instability"),
    ("Nanoimprint Lithography Template Lifetime","2020s","Manufacturing","manufacturing.precision","NIL quartz template imprint count fell below 10000 impressions from anti-stiction coating wear impacting defect density"),
    ("Spin Torque MRAM Write Endurance","2020s","Manufacturing","manufacturing.precision","STT-MRAM magnetic tunnel junction endurance at 10^12 write cycles fell below 10^15 NOR flash parity in embedded memory application"),
    ("Ferroelectric HZO Capacitor Retention","2020s","Manufacturing","manufacturing.precision","HZO ferroelectric capacitor charge retention at 85°C 10 year fell below FeRAM window margin from wake-up and fatigue imbalance"),
    # Communications and networking
    ("5G Open RAN O-RU Fronthaul Timing","2020s","Computing & AI","manufacturing.precision","O-RAN split 7.2x fronthaul timing synchronization at ±65ns TE fell outside 3GPP TS 38.104 TAE requirement for 100MHz TDD carrier"),
    ("Terahertz 6G Channel Measurement Indoor","2020s","Computing & AI","sensing.observability","THz 300 GHz indoor channel measurement at 1Gb/s fell below Shannon capacity limited by oxygen absorption at 3m distance"),
    ("Low Earth Orbit Satellite Handover Latency","2020s","Computing & AI","autonomy.control","LEO satellite inter-beam handover latency at 20ms fell above 10ms hard requirement for mobile broadband QoS guarantee"),
    ("Reconfigurable Intelligent Surface Beamform","2020s","Computing & AI","manufacturing.precision","RIS 256-element passive beamforming array phase quantization at 2-bit fell outside 3dB SNR gain target from quantization lobe"),
    ("Optical Wireless Communication OWC Blockage","2020s","Computing & AI","sensing.observability","FSO optical wireless Gbps link availability at 99.9% fell below 99.99% carrier-grade from rain attenuation at 10km path"),
    ("OFDM Underwater Acoustic Modem Doppler","2020s","Computing & AI","sensing.observability","OFDM underwater acoustic modem at 5kbps at 3km range fell below required BER 10^-6 from multipath Doppler spread in littoral"),
    ("Low Power Wide Area LPWAN Distance Farm","2020s","Computing & AI","sensing.observability","LoRa LPWAN sensor uplink distance at 15km rural agriculture fell below 99% PDR from interference at ISM 915MHz band"),
    ("Millimeter Wave Backhaul PtP Rain Fade","2020s","Computing & AI","manufacturing.precision","E-band 80GHz P2P wireless backhaul at 10Gbps availability fell below 99.999% from rain fade margin insufficiency at 3km link"),
    ("Wi-Fi 7 Multi-Link Operation Coexistence","2020s","Computing & AI","autonomy.control","IEEE 802.11be MLO simultaneous link management fell below 40% throughput gain from inter-band interference in dense apartment OBSS"),
    ("Quantum Key Distribution QKD Metro Network","2020s","Computing & AI","manufacturing.precision","QKD BB84 protocol secure key rate at 1Mbps over 80km SMF fell below AES-256 refresh rate from detector dark count noise"),
    # Aviation systems
    ("Hydrogen Fuel Cell Regional Aircraft Range","2020s","Aerospace","energy.density","Liquid hydrogen fuel cell propulsion 200-seat regional aircraft 1000km range fell outside MTOW limit from cryo tank gravimetric density"),
    ("Supersonic Business Jet Sonic Boom ICAO","2020s","Aerospace","regulation.trust","ICAO noise standard for overland supersonic flight lacked PLdB limit definition required for Boom Overture type certification"),
    ("Electric Propulsion CRJ200 Retrofit PMA","2020s","Aerospace","regulation.trust","FAA Parts Manufacturer Approval for hybrid-electric retrofit of CRJ200 required novel airworthiness criteria not available in AC 20-XXX"),
    ("Advanced Air Mobility AAM Corridor BVLOS","2020s","Aerospace","regulation.trust","FAA UAS Flight Rules Part 108 final rulemaking for AAM corridor BVLOS operations delayed beyond eVTOL type certificate issue"),
    ("Engine Health Monitoring PHM Vibration AI","2020s","Computing & AI","sensing.observability","CFM56 vibration AI PHM remaining useful life prediction at 90% recall fell below MRO reliability centered maintenance threshold"),
    ("Pilot Physiological Monitoring Hypoxia","2020s","Computing & AI","sensing.observability","Pilot wearable SpO2 sensor at 10s refresh fell below FAA AC 120-82 hypoxia incapacitation early warning standard for cabin altitude"),
    ("Airport Surface Surveillance ADS-B Ground","2020s","Computing & AI","sensing.observability","Airport surface ADS-B multilateration coverage gap at Taxiway G intersection fell below FAA SURF-IA AC 90-114B position accuracy"),
    ("Wing Morphing Actuator Piezo Fatigue","2020s","Aerospace","material.limits","Piezoelectric actuator morphing wing camber at 10^8 cycles fell below FAA AC 25.571 damage tolerance equivalency for composite structure"),
    ("Icing Certification Appendix O Crystal Ice","2020s","Aerospace","regulation.trust","FAA 14 CFR Part 25 Appendix O SLD icing certification test matrix for high-altitude ice crystal environment not fully defined for turboprop"),
    ("Unmanned Cargo Freighter FAA Part 135","2020s","Aerospace","regulation.trust","FAA Part 135 BVLOS cargo air carrier certification lacked operational approval process for fully autonomous MTOW >55 lb aircraft"),
    # Water and wastewater
    ("Nanofiltration PFAS Removal Drinking Water","2020s","Manufacturing","manufacturing.precision","NF membrane PFAS rejection at 99.9% for PFOS/PFOA at 70ppt MCL fell below EPA PFAS NPDWR compliance requirement"),
    ("Forward Osmosis Seawater Desalination","2020s","Manufacturing","manufacturing.precision","FO hollow fiber membrane water flux at 20 LMH with NH3/CO2 draw fell below RO energy equivalence for 35g/L seawater at 25°C"),
    ("Electrochemical Nitrate Removal Selective","2020s","Manufacturing","manufacturing.precision","Electrochemical reduction reactor nitrate-to-nitrogen selectivity fell below 85% at 50mg/L NO3-N from ammonium byproduct at cathode"),
    ("Bioelectrochemical Treatment Pharmaceutical","2020s","Manufacturing","manufacturing.precision","Microbial electrochemical reactor pharmaceutical micropollutant removal at 90% for diclofenac fell below activated sludge polishing"),
    ("UV-LED Pathogen Inactivation DWTP","2020s","Manufacturing","manufacturing.precision","UV-C 265nm LED array 4-log Giardia inactivation dose at 40 mJ/cm2 fell below conventional LP mercury equivalency in turbid water"),
    ("Reservoir Blue-Green Algae Dosing Hydrogen Peroxide","2020s","Earth & Resources","regulation.trust","Hydrogen peroxide algaecide treatment for Microcystis bloom in drinking water reservoir lacked EPA emergency exemption under FIFRA"),
    ("Wastewater Phosphorus Recovery Struvite","2020s","Manufacturing","manufacturing.precision","Struvite crystallization reactor phosphorus recovery at 80% from anaerobic digester centrate fell below 90% target from Mg dosing inconsistency"),
    ("Sewer Overflow CSO Real-Time Control","2020s","Computing & AI","autonomy.control","Real-time control combined sewer overflow volume reduction at 50% fell below EPA consent decree target from sewer level sensor dropout"),
    ("Constructed Wetland Polishing Effluent","2020s","Earth & Resources","forecasting.uncertainty","Free water surface wetland total nitrogen polishing model prediction fell outside ±30% from seasonal temperature and plant biomass variation"),
    ("Biogas Desulfurization H2S Removal Foam","2020s","Manufacturing","manufacturing.precision","Foam scrubber biogas H2S polishing at <10ppm for biomethane injection fell above network quality standard from bypass at peak generation"),
    # Industrial biotechnology
    ("Bacterial Cellulose Production Fermentation Scale","2020s","Manufacturing","manufacturing.precision","Gluconacetobacter xylinus static culture cellulose film productivity at 100L fell below 2g/L/day from oxygen transfer limitation"),
    ("PHB Polyhydroxybutyrate Extraction Solvent","2020s","Manufacturing","extraction.cost","Chloroform PHB extraction from Cupriavidus necator biomass at 90% yield required solvent recovery not economically viable at 10t/yr"),
    ("Mycelium Composite Molding Mechanical","2020s","Manufacturing","material.limits","Ganoderma mycelium composite flexural modulus at 2 GPa fell below expanded polystyrene substitute requirement for packaging drop test"),
    ("Insect Protein Black Soldier Fly Scale","2020s","Manufacturing","manufacturing.precision","BSFL protein conversion efficiency at 15% organic waste to insect biomass fell below economic threshold from thermal regulation energy cost"),
    ("Single Cell Protein Hydrogen Oxidizing Bacteria","2020s","Manufacturing","manufacturing.precision","Hydrogenophilus thermoluteolus SCP productivity at 1g/L/h in pressurized bioreactor fell below cost parity with soy protein at H2 price"),
    ("Algae Omega-3 DHA EPA Fermentation","2020s","Manufacturing","manufacturing.precision","Schizochytrium DHA productivity at 5g/L fell below fish oil cost parity from glucose substrate cost and extraction purification losses"),
    ("Xylose Fermentation Lignocellulosic Ethanol","2020s","Manufacturing","manufacturing.precision","Recombinant S. cerevisiae xylose fermentation ethanol yield at 0.4g/g fell below glucose equivalent from pentose phosphate pathway competition"),
    ("Lactic Acid Fermentation Food Grade PLA","2020s","Manufacturing","manufacturing.precision","L-lactic acid optical purity >99.9% from engineered Lactobacillus fell below polylactic acid polymer crystallinity requirement"),
    ("Isobutanol Fermentation Yeast Tolerance","2020s","Manufacturing","material.limits","Isobutanol yeast toxicity tolerance at 3% v/v concentration fell below distillation energy breakeven threshold from membrane stress"),
    ("Glucaric Acid Bio-based Nylon Precursor","2020s","Manufacturing","manufacturing.precision","Glucaric acid titer from engineered E. coli at 5g/L fell below polymer-grade purity at 99% optical purity purification step"),
    # Materials continued
    ("Shape Memory Polymer 4D Printing Recovery","2020s","Materials & Chem","material.limits","SMPU 4D printed actuator shape recovery ratio at 97% fell below 99.5% required for sequential morphing at 200-cycle fatigue"),
    ("Piezoelectric PVDF Film Sensor Sensitivity","2020s","Materials & Chem","sensing.observability","PVDF piezoelectric sensor g33 coefficient at 300 mV·m/N fell below PZT-5A reference for structural health monitoring embedded in composite"),
    ("Magnetocaloric Refrigerant Gadolinium Alloy","2020s","Materials & Chem","material.limits","Gd5Si2Ge2 magnetocaloric effect delta-T at 4K fell below 6K room-temperature magnetic refrigerant target for active regenerator COP"),
    ("Solid-State Hydrogen Storage MgH2 Kinetics","2020s","Energy","material.limits","MgH2 hydrogen desorption kinetics at 300°C achieved 4.8 wt% capacity but required 400°C temperature exceeded vehicle waste-heat budget"),
    ("Metal Organic Framework CO2 Capture","2020s","Manufacturing","material.limits","MOF-177 CO2 working capacity at 7mmol/g fell below energy penalty target from swing regeneration heat required per CO2 ton at 120°C"),
    ("Fluoride Ion Battery FeF3 Cathode Cycle","2020s","Energy","material.limits","FeF3 fluoride-ion battery cathode volume expansion at 50% per cycle caused cracking capacity fade to 30% after 50 cycles"),
    ("Organic Semiconductor OFET Mobility Water","2020s","Materials & Chem","material.limits","Pentacene OFET field effect mobility at 1 cm2/Vs fell below IGZO TFT for flexible display backplane from water vapor degradation"),
    ("Phosphorene 2D Semiconductor Stability","2020s","Materials & Chem","material.limits","Black phosphorene FET mobility at 1000 cm2/Vs degraded in ambient from oxidation within 24h without encapsulation"),
    ("Thermoelectric Bi2Te3 Module ZT Factor","2020s","Energy","material.limits","Bi2Te3 thermoelectric module ZT at 1.0 fell below 2.0 target required for waste heat recovery efficiency equivalent to Rankine ORC"),
    ("Carbon Nanotube Composite Tensile Strength","2020s","Materials & Chem","material.limits","SWCNT-epoxy composite longitudinal tensile strength at 2.5 GPa fell below theoretical SWCNT fiber 50 GPa from CNT alignment losses"),
    # Quantum continued
    ("Nitrogen Vacancy NV Center Diamond Sensor","2020s","Computing & AI","sensing.observability","NV center magnetometer sensitivity at 10 fT/rtHz fell below SQUID benchmark for brain magnetoencephalography at room temperature"),
    ("Trapped Ion Quantum Computer Gate Fidelity","2020s","Computing & AI","compute.cost","Yb+ trapped ion two-qubit gate fidelity at 99.5% fell below 99.9% fault-tolerant threshold for surface code logical qubit overhead"),
    ("Photonic Integrated Circuit Quantum Squeezing","2020s","Computing & AI","manufacturing.precision","GKP qubit squeezing at 10 dB from integrated waveguide OPO fell below 15 dB required for fault-tolerant bosonic code error rate"),
    ("Neutral Atom Qubit Array Rydberg Gate","2020s","Computing & AI","manufacturing.precision","Rydberg atom two-qubit CZ gate fidelity at 99.3% fell below 99.5% threshold from Rydberg state lifetime optical trap heating"),
    ("Superconducting Qubit T2 Coherence Time","2020s","Computing & AI","manufacturing.precision","Transmon qubit T2 echo dephasing at 500μs fell below surface code error correction threshold from TLS defect bath noise"),
    ("Quantum Dot Single Photon Indistinguishable","2020s","Computing & AI","manufacturing.precision","InAs/GaAs QD single-photon indistinguishability at 93% fell below 99% threshold for linear optical quantum computing Bell state measurement"),
    ("Topological Qubit Majorana Zero Mode","2020s","Computing & AI","manufacturing.precision","InAs-Al heterostructure Majorana zero mode signature topological gap at 50μeV fell below 100μeV for qubit stability from disorder"),
    ("Quantum Repeater Entanglement Distribution","2020s","Computing & AI","manufacturing.precision","Rb-vapor quantum memory DLCZ entanglement distribution rate at 1 Hz fell below 1 kHz needed for metropolitan QKD network"),
    ("Quantum Sensor Inertial Navigation MEMS","2020s","Aerospace","sensing.observability","Cold atom accelerometer bias drift at 1μg fell below navigation-grade requirement for submarine INS position error over 24h patrol"),
    ("Quantum Random Number Generator QRNG","2020s","Computing & AI","manufacturing.precision","Phase noise QRNG throughput at 1 Gbps fell below post-processing XOR whitening rate for NIST SP 800-90B entropy certification"),
    # Niche manufacturing and process
    ("Ceramic Matrix Composite SiC/SiC CVI","2020s","Manufacturing","manufacturing.precision","SiC/SiC CMC chemical vapor infiltration matrix density at 85% fell below creep stress requirement at 1200°C for turbine shroud"),
    ("Thermal Barrier Coating EB-PVD Columnar","2020s","Manufacturing","manufacturing.precision","EB-PVD TBC columnar microstructure porosity at 15% fell below thermal conductivity reduction target from deposition pressure instability"),
    ("Metal Additive Directed Energy Deposition","2020s","Manufacturing","manufacturing.precision","Laser DED Ti-6Al-4V repair deposit hardness uniformity at ±10HV fell outside substrate metallurgical compatibility for aerospace overhaul"),
    ("Powder Bed Fusion Inconel 718 Hot Crack","2020s","Manufacturing","manufacturing.precision","LPBF Inconel 718 weld hot cracking susceptibility at ≥200ppm Nb/C ratio caused surface crack density above ASTM E399 fracture threshold"),
    ("Vacuum Brazing Titanium Honeycomb Panel","2020s","Manufacturing","manufacturing.precision","Vacuum brazed Ti-6Al-4V honeycomb panel joint shear strength at 100MPa fell below ASTM C273 core sandwich specification at 150°C"),
    ("High Velocity Oxygen Fuel HVOF Cermet Coat","2020s","Manufacturing","manufacturing.precision","HVOF WC-10Co4Cr thermal spray coating porosity at 0.5% fell outside hard chrome replacement specification for hydraulic actuator"),
    ("Electroless Nickel PTFE Composite Coat","2020s","Manufacturing","manufacturing.precision","EN-PTFE composite coating tribological wear at 100mm3/Nm fell above FDA implant sliding surface biocompatibility wear particle limit"),
    ("Cold Spray Copper Deposition Electrical","2020s","Manufacturing","manufacturing.precision","Cold spray copper deposit electrical conductivity at 85% IACS fell below electroplated copper for bus bar contact resistance requirement"),
    ("Ion Beam Figuring Optics Sub-nm Surface","2020s","Manufacturing","manufacturing.precision","IBF final polishing convergence for 1m telescope mirror at 1nm RMS WFE fell outside JWST-class pointing stability requirement"),
    ("Ultrasonic Additive Manufacturing Aluminum","2020s","Manufacturing","manufacturing.precision","UAM Al-3003 layer bond strength at 75% of parent material fell below tensile shear standard for embedded electronics heat sink"),
    # Biomedical engineering additional
    ("Optogenetics Viral Vector Delivery Brain","2020s","Computing & AI","manufacturing.precision","AAV9 ChR2 viral vector transduction efficiency at 80% in cortical Layer V fell below fMRI signal amplitude threshold for human BCI"),
    ("Brain Organoid Vascularization Culture","2020s","Manufacturing","material.limits","iPSC-derived brain organoid maximum viable diameter at 4mm fell below vascularization threshold from oxygen diffusion limit in 3D culture"),
    ("Retinal Prosthesis Epiretinal Pixel Array","2020s","Computing & AI","manufacturing.precision","PRIMA photovoltaic retinal implant 100-electrode pixel pitch at 70μm fell below 20/200 visual acuity threshold for legal blindness threshold"),
    ("Intracortical Microelectrode Chronic Stability","2020s","Computing & AI","material.limits","Michigan probe neural recording quality fell below 50% unit yield after 6 months from glial scarring foreign body response"),
    ("EEG Dry Electrode BCI Consumer Signal","2020s","Computing & AI","sensing.observability","Dry foam EEG electrode contact impedance at >50kΩ fell above 10kΩ threshold for reliable motor imagery classification accuracy"),
    ("Ultrasound Neuromodulation HIFU Targeting","2020s","Computing & AI","manufacturing.precision","Transcranial focused ultrasound thalamus VIM target positioning at 3mm fell below 1mm Gamma Knife radiosurgery co-registration accuracy"),
    ("Vagus Nerve Stimulation Closed Loop AI","2020s","Computing & AI","autonomy.control","Closed-loop VNS seizure prediction algorithm sensitivity at 75% fell below 90% required for on-demand stimulation replacing scheduled VNS"),
    ("Cochlear Implant Pitch Discrimination","2020s","Computing & AI","manufacturing.precision","Cochlear implant 22-electrode array place pitch discrimination at 1 semitone fell below acoustic hearing equivalency for music appreciation"),
    ("Spinal Cord Stimulation Dorsal Root Target","2020s","Computing & AI","manufacturing.precision","Dorsal root ganglion SCS electrode 8-contact array paresthesia mapping accuracy at 80% fell below pain coverage threshold in foot"),
    ("Implantable Glucose Monitor MRI Safe","2020s","Manufacturing","regulation.trust","FDA PMA conditional MRI safety labeling for subcutaneous CGM required MRI heating test under ASTM F2182 not completed at 3T"),
    # Environmental monitoring
    ("Drone Air Quality Methane Localization","2020s","Computing & AI","sensing.observability","UAV-borne cavity ring-down spectrometer CH4 source localization at 50g/h threshold fell below EPA Subpart W reporting level for oil well"),
    ("Wearable Personal Air Pollution Sensor","2020s","Computing & AI","sensing.observability","Electrochemical personal NO2 sensor cross-sensitivity from O3 and humidity fell outside EPA FRM±25% equivalency without co-location correction"),
    ("Continuous Emission Monitor CEMS DOAS","2020s","Computing & AI","sensing.observability","UV DOAS SO2 CEMS at 30m path length fell below EPA Performance Specification PS-2 at 10ppm for low-emission gas turbine source"),
    ("Ocean Microplastic Sensor Trawl Optical","2020s","Earth & Resources","sensing.observability","Shipboard flow-through microplastic optical counter identification at 10μm fell below reference Fourier transform infrared spectroscopy accuracy"),
    ("Soil Carbon Stock Remote Sensing Model","2020s","Earth & Resources","sensing.observability","Multispectral satellite SOC prediction model at 30m pixel fell outside ±15% RMSE for carbon market verification at 1 ha scale"),
    ("Atmospheric CO2 Flux Eddy Covariance","2020s","Earth & Resources","sensing.observability","EC tower NEE gap-filling uncertainty at annual scale fell outside ±30 gC/m2/yr for FLUXNET forest carbon balance attribution"),
    ("Glacier Mass Balance Satellite Gravimetry","2020s","Earth & Resources","sensing.observability","GRACE-FO glacier mass balance monthly uncertainty at ±20 Gt fell below ±5 Gt required for sea level rise attribution to ice loss"),
    ("Tropospheric Ozone Lidar Vertical Profile","2020s","Earth & Resources","sensing.observability","DIAL tropospheric O3 lidar vertical profile accuracy at 5% fell below ozonesonde in-situ 2% standard for satellite validation"),
    ("Forest Carbon Credit Verification LiDAR","2020s","Earth & Resources","sensing.observability","Airborne lidar AGB uncertainty at 20% for REDD+ carbon credit verification fell above VCS Verra 10% monitoring requirement"),
    ("Urban Heat Island Satellite Land Surface Temp","2020s","Earth & Resources","sensing.observability","ECOSTRESS LST urban heat island retrieval at ±1°C fell outside SUHI intensity mapping accuracy for heat health risk zonation"),
    # More robotics
    ("Surgical Robot Soft Tissue Force Haptics","2020s","Computing & AI","sensing.observability","Robotic surgical system force feedback haptic fidelity at 0.1N threshold fell below expert laparoscopic surgeon tissue sense equivalency"),
    ("Legged Robot Terrain Adaptation Soft Soil","2020s","Computing & AI","autonomy.control","Boston Dynamics Spot foot penetration force prediction on sand fell below 90% gait stability adaptation success for payload delivery"),
    ("Robotic Arm Tactile Grasping Deformable","2020s","Computing & AI","autonomy.control","Tactile sensor array robotic grasp of food items deformable object fell below 95% success rate from slip detection latency"),
    ("Swarm Drone Indoor Formation GPS-Denied","2020s","Computing & AI","autonomy.control","IR-based indoor swarm drone localization at ±3cm fell below formation control bandwidth required for 20-drone GPS-denied inspection"),
    ("Collaborative Robot Force Limiting ISO Safety","2020s","Computing & AI","regulation.trust","ISO/TS 15066 power-force limiting collaborative robot biomechanical injury force at 150N elbow fell above validated HRI pain threshold"),
    ("Vineyard Robot Selective Berry Harvest","2020s","Computing & AI","autonomy.control","Vision-guided grape cluster harvest robot detachment force control at ±0.5N fell outside stem-detach without bruise on 15% of clusters"),
    ("Nuclear Decommission Robot Characterization","2020s","Computing & AI","autonomy.control","Hot cell decommission robot radiation survey mapping at 50μSv/h resolution fell below NRC characterization accuracy for waste classification"),
    ("Pipe Inspection Autonomous SLAM Mapping","2020s","Computing & AI","autonomy.control","SLAM pipe inspection robot localization drift at 3m/100m fell above allowable defect positioning accuracy for NDE fitness-for-service"),
    ("Autonomous Floor Cleaning Robot Obstacle","2020s","Computing & AI","autonomy.control","Commercial cleaning robot obstacle avoidance fell below 99.9% from dynamic human pedestrian prediction error in office environment"),
    ("Robotic Greenhouse Tomato Scouting Pest","2020s","Computing & AI","sensing.observability","RGB-D camera robot scouting Botrytis blight detection at 80% fell below agronomist 95% early detection threshold on under-leaf scans"),
    # Miscellaneous underexplored domains
    ("Antarctic Krill Aquaculture Land Based","2020s","Earth & Resources","manufacturing.precision","Euphausia superba land-based krill aquaculture survival rate at 50% fell below economic threshold from aggregate formation light sensitivity"),
    ("Cultured Pearl Mantle Tissue Grafting","2020s","Manufacturing","manufacturing.precision","Pearl oyster mantle graft tissue implantation success rate at 70% at south sea pearl farm fell below 85% industry standard"),
    ("Bamboo Engineered Lumber CLT Building","2020s","Manufacturing","material.limits","Moso bamboo cross-laminated timber CLT panel E-modulus at 9 GPa fell below ISO 22156 structural bamboo standard for 5-story construction"),
    ("Hemp Fiber Reinforced Biopolymer Auto Part","2020s","Manufacturing","material.limits","Hemp fiber reinforced PLA bio-composite tensile modulus at 6 GPa fell below PP-GF30 automotive bumper beam specification"),
    ("Seaweed Bioplastic Film Packaging Water","2020s","Manufacturing","material.limits","Agar seaweed biopolymer film water vapor transmission rate at 500 g/m2/day fell above PE packaging moisture barrier specification"),
    ("Mushroom Leather Mycelium Tensile","2020s","Materials & Chem","material.limits","Mycelium-based leather tensile strength at 4 MPa fell below bovine leather 10 MPa for footwear abrasion durability requirement"),
    ("Sodium Ion Battery Anode Hard Carbon","2020s","Energy","material.limits","Hard carbon anode Na-ion specific capacity at 300 mAh/g fell below Li-ion graphite gravimetric energy density parity for e-bike application"),
    ("Zinc Ion Battery Aqueous Electrolyte Dendrite","2020s","Energy","material.limits","Zn metal anode zinc dendrite suppression at 1000 cycles fell below 80% capacity retention from separator puncture short circuit"),
    ("Lithium Sulfur Battery Polysulfide Shuttle","2020s","Energy","material.limits","Li-S cell capacity fade from polysulfide shuttle fell below 500 cycle target from dissolved LixSy catholyte crossover to anode"),
    ("Aluminum Air Primary Battery Discharge","2020s","Energy","material.limits","Al-air mechanically rechargeable primary cell discharge capacity at 400 Wh/kg fell below DOE target from aluminum hydroxide passivation"),
    # Agri-tech
    ("Vertical Farm LED Spectrum Energy Cost","2020s","Earth & Resources","energy.density","Red-blue LED vertical farm electricity cost at $0.10/kWh lettuce production fell above field-grown wholesale price breakeven at $2/head"),
    ("Precision Fermentation Casein Milk Protein","2020s","Manufacturing","manufacturing.precision","Trichoderma reesei casein protein titer at 20g/L fell below dairy processing functional performance equivalency for yogurt coagulation"),
    ("RNA Pesticide Spray Sprayable RNAi","2020s","Manufacturing","manufacturing.precision","Topical dsRNA sprayable RNAi Colorado beetle mortality at 70% fell below 90% organophosphate reference standard for commercial adoption"),
    ("Soil Microbiome Transplant Crop Disease","2020s","Earth & Resources","regulation.trust","EPA microbial consortium soil transplant registration required novel organism environmental risk data not available for commercial permit"),
    ("CRISPR Edited Crop Non-Transgenic EU","2020s","Manufacturing","regulation.trust","EU GMO Directive 2001/18/EC applied to SDN-1 CRISPR-edited wheat despite no foreign DNA precluding deregulated cultivation in EU"),
    ("Blockchain Traceability Food Supply Chain","2020s","Computing & AI","regulation.trust","GS1 EPCIS food traceability standard blockchain implementation required carrier data sharing agreement not adopted by 60% of shippers"),
    ("Phenotyping High Throughput Plant Growth","2020s","Computing & AI","sensing.observability","Hyperspectral field phenotyping NDVI disease stress detection at 1cm resolution fell below canopy-level differentiation for breeding selection"),
    ("Autonomous Greenhouse Climate AI Control","2020s","Computing & AI","autonomy.control","Greenhouse climate control reinforcement learning energy-yield tradeoff convergence fell 15% below expert Dutch grower benchmark in winter"),
    ("Satellite Crop Water Stress CWSI ET","2020s","Earth & Resources","sensing.observability","Landsat-derived crop water stress index CWSI at field scale fell outside ±0.1 FAO-56 ET model calibration for drip irrigation scheduling"),
    ("Precision Livestock Estrus Detection AI","2020s","Computing & AI","sensing.observability","Neck-collar accelerometer estrus event detection sensitivity at 85% fell below reproduction management software 95% detection threshold"),
    # Oceanic and polar
    ("Autonomous Underwater Glider Ice Survey","2020s","Earth & Resources","autonomy.control","Seaglider under-ice navigation at 1km below sea ice fell below acoustic navigation positioning accuracy from ice keel multipath error"),
    ("Ocean Wave Energy Converter Mooring","2020s","Energy","material.limits","Point absorber WEC polyester mooring line fatigue life at 10 years fell below DNV-RP-C205 mooring design standard in 50m water depth"),
    ("Arctic Oil Spill Response Cold Water","2020s","Earth & Resources","regulation.trust","NEBA net environmental benefit analysis for Arctic spill response chemical dispersant application lacked cold-water efficacy data for EPA FOSC"),
    ("Icebreaker Propulsion Azipod Ice Load","2020s","Transport","material.limits","ABB Azipod podded propulsor shaft ice load torque at 200 kNm in ridged multiyear ice fell above DNV GL ICE-1B structural limit"),
    ("Deep Sea Mining Nodule Collector Sediment","2020s","Earth & Resources","regulation.trust","ISA Mining Code exploitation regulation for PMN nodule collector plume monitoring standard lacked binding threshold adoption by 2024"),
    ("Hydrothermal Vent Bioprospecting Extremophile","2020s","Earth & Resources","regulation.trust","UNCLOS CBD Nagoya Protocol framework for deep-sea hydrothermal vent microbe bioprospecting benefit-sharing ABS mechanism not ratified"),
    ("Tsunami Early Warning Buoy DART Sensor","2020s","Earth & Resources","sensing.observability","NOAA DART II BPR pressure sensor tsunami detection at 1cm sea floor fell below 15 min warning time for Cascadia subduction zone"),
    ("Mesophotic Coral Ecosystem Survey ROV","2020s","Earth & Resources","sensing.observability","ROV visual survey mesophotic coral 60-150m fell outside NOAA CREMP photoquadrat resolution for species ID at low illumination depth"),
    ("Abyssal Plain Biodiversity Census eDNA","2020s","Earth & Resources","sensing.observability","Abyssal eDNA metabarcoding species detection at 1 individual/1000m3 fell below morphological trawl species richness comparison"),
    ("Kelp Forest Restoration Drone Seeding","2020s","Earth & Resources","autonomy.control","ROV kelp seedling transplantation at 100 plants/hour fell below manual diver productivity threshold from GPS acoustic positioning error"),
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
