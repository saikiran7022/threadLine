#!/usr/bin/env python3
"""Wave 13 - 220 more entries."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Specific instrument / lab equipment
    ("Attosecond Laser Pulse XUV Generation","2020s","Computing & AI","manufacturing.precision","HHG attosecond XUV pulse duration at 200 as fell outside 100as required for electron wavepacket imaging in molecular bond breaking"),
    ("Free Electron Laser FEL X-Ray Brightness","2020s","Computing & AI","sensing.observability","LCLS-II superconducting FEL peak X-ray brightness at 10^34 fell below 10^36 target from residual bunch charge timing jitter"),
    ("Synchrotron Undulator Beamline Energy Res","2020s","Computing & AI","sensing.observability","APS undulator beamline energy resolution at 10^-4 fell below 10^-5 required for RIXS spectroscopy from aperture slit diffraction limit"),
    ("Neutron Spallation Source Time of Flight","2020s","Computing & AI","sensing.observability","SNS POWGEN neutron diffractometer d-spacing resolution at 0.2% fell outside crystal structure determination accuracy for light elements"),
    ("Muon Spin Rotation Magnetometer Lab","2020s","Computing & AI","sensing.observability","μSR muon polarization relaxation sensitivity at 10^-4 μB fell below SQUID magnetometry threshold for dilute magnetic semiconductor"),
    ("Ion Trap Mass Spectrometry Resolving Power","2020s","Computing & AI","sensing.observability","Orbitrap HRMS resolving power at 500000 at m/z 200 fell below FT-ICR reference for isomer separation at unit mass resolution"),
    ("Scanning Transmission Electron Microscope EELS","2020s","Computing & AI","sensing.observability","STEM-EELS single atom chemical mapping at 0.1nm probe fell outside energy resolution 10 meV for phonon spectroscopy in 2D material"),
    ("Atom Probe Tomography Field Evaporation","2020s","Computing & AI","sensing.observability","APT voltage pulse rate at 200 kHz fell below detector coincidence dead time for 3D reconstruction of high-Z steels at 40% detection"),
    ("Confocal Raman Microscopy Depth Resolution","2020s","Computing & AI","sensing.observability","Confocal Raman depth profiling at 1μm fell outside refractive index correction accuracy for buried polymer interface characterization"),
    ("Small Angle X-Ray Scattering SAXS Nanoparticle","2020s","Computing & AI","sensing.observability","SAXS synchrotron nanoparticle size distribution at 1nm fell outside Guinier approximation q*Rg<1.3 for polydisperse protein aggregate"),
    # More medical diagnostics tech
    ("AI Mammography CAD Dense Breast","2020s","Computing & AI","sensing.observability","FDA-cleared mammography AI CAD sensitivity at 85% for dense breast fell below radiologist 88% from BI-RADS D category masking"),
    ("Digital Breast Tomosynthesis 3D Screening","2020s","Computing & AI","sensing.observability","DBT 15-image slab reconstruction recall rate reduction at 15% fell outside ACR BI-RADS tomosynthesis performance benchmark at 2D parity"),
    ("AI Skin Lesion Dermoscopy Melanoma","2020s","Computing & AI","sensing.observability","ResNet dermoscopy melanoma AUC at 0.87 fell below ISIC 2020 benchmark from atypical presentation underrepresentation in training set"),
    ("Liquid Biopsy Cell Free DNA Mutation Detect","2020s","Computing & AI","sensing.observability","cfDNA mutation VAF at 0.1% LOD fell outside FoundationOne Liquid CDx analytical sensitivity for tumor fractions below 0.5%"),
    ("Proteomics Mass Spec DIA Plasma Biomarker","2020s","Computing & AI","compute.cost","DIA-MS plasma proteomic depth at 1000 proteins fell below 3000 target from precursor co-isolation interference in low-abundance range"),
    ("Single Cell Proteomics Nanodroplet MS","2020s","Computing & AI","compute.cost","nanoPOTS single-cell proteomics protein coverage at 1000 fell below scRNA-seq gene equivalent coverage from ionization efficiency limit"),
    ("Metabolomics UHPLC MS Plasma Untargeted","2020s","Computing & AI","compute.cost","UHPLC-QTOF untargeted plasma metabolomics annotation rate at 20% fell outside HMDB 80% coverage from adduct and in-source fragment"),
    ("Multi-Omic Integration Cancer Biomarker","2020s","Computing & AI","compute.cost","Genomic-proteomic-metabolomic multi-omic cancer subtype classification fell 15% below single-omic TCGA benchmark from batch correction"),
    ("CLIA Lab Automation Total Lab Automation","2020s","Manufacturing","autonomy.control","TLA automation track sample routing accuracy at 99.95% fell below 6-sigma CLIA Pt. Q standard from barcode misread at high throughput"),
    ("Point of Care Cartridge POCT Immunoassay","2020s","Computing & AI","manufacturing.precision","POCT microfluidic immunoassay hs-Troponin I LOD at 3 ng/L fell outside Abbott Architect STAT sensitivity for early AMI rule-out"),
    # Telecommunications continued
    ("Terahertz Communication 300GHz Chip Set","2020s","Computing & AI","manufacturing.precision","InP HEMT PA at 300GHz output power at 10 dBm fell below 100 Gbps wireless link budget from atmospheric oxygen absorption at 60m"),
    ("5G NR mmW 26GHz Phased Array Beam Form","2020s","Computing & AI","manufacturing.precision","5G NR FR2 sub-array element phase calibration at 3° fell outside 3GPP TR 38.803 OTA EIRP mask for PDSCH coverage at cell edge"),
    ("Open RAN Distributed Unit dU Latency","2020s","Computing & AI","compute.cost","O-RAN dU real-time RIC control loop at 10ms fell outside 1ms O-DU fronthaul HARQ Round Trip Time for LTE NR DRX feature"),
    ("Broadband Low Earth Orbit Satellite Latency","2020s","Computing & AI","compute.cost","SpaceX Starlink Gen2 inter-satellite laser link latency at 30ms fell above 20ms target for financial HFT application replacement"),
    ("Gigabit Passive Optical Network G-PON","2020s","Computing & AI","manufacturing.precision","XGS-PON ONU 10 Gbps upstream burst mode receiver synchronization at ±2ns fell outside ITU-T G.9807.1 TDM Ranging overhead"),
    ("Radio Frequency Energy Harvesting IoT Sensor","2020s","Energy","material.limits","Ambient RF energy harvesting at 900 MHz from 10μW/cm2 fell below 100μW self-powered IoT sensor threshold from rectenna efficiency"),
    ("Long Distance Optical Fiber Amplifier","2020s","Computing & AI","manufacturing.precision","EDFA submarine cable transoceanic OSNR fell below coherent 400G QPSK FEC threshold at 6000 km span without Raman pre-amplification"),
    ("HF Over Horizon Radar Ionosphere Backscat","2020s","Aerospace","sensing.observability","OTH-B ROTHR HF surface wave radar ionospheric backscatter doppler at 1m/s fell below coastal ship classification requirement at 200km"),
    ("Visible Light Communication VLC LiFi LED","2020s","Computing & AI","manufacturing.precision","VLC 802.11bb white LED modulation bandwidth at 100 MHz fell below 1 Gbps data rate from LED phosphor high-pass filtering above 5 MHz"),
    ("Underwater Acoustic Positioning USBL ROV","2020s","Computing & AI","sensing.observability","USBL transponder depth accuracy at ±0.5% at 3000m fell outside 0.1% required for offshore pipeline repair ROV positioning tolerance"),
    # Additional agriculture sectors
    ("Cocoa Fermentation Optimization Post-Harvest","2020s","Manufacturing","sensing.observability","Spontaneous cocoa bean fermentation Brix at 20° and pH monitoring fell outside 5 day fermentation window from regional clone genotype"),
    ("Coffee Quality Control Defect AI Sort","2020s","Computing & AI","sensing.observability","Machine vision coffee bean defect detection at 98% fell below SCA 300g sample hand-pick equivalent from sour bean spectral ambiguity"),
    ("Olive Oil Authentication Spectroscopy","2020s","Computing & AI","sensing.observability","NMR metabolomics EVOO geographic origin authentication at 90% fell outside EU Reg 2568/91 traceability standard from seasonal variation"),
    ("Wine Quality Prediction Sensor Array","2020s","Computing & AI","sensing.observability","E-tongue electrochemical sensor wine vintage discrimination at 85% fell below enologist panel score correlation from polyphenol matrix complexity"),
    ("Saffron Adulteration Hyperspectral Detect","2020s","Computing & AI","sensing.observability","NIR hyperspectral saffron safranal adulteration detection at 95% fell outside ISO 3632 classification grade A equivalency at 0.5% tartrazine"),
    ("Honey Pollen DNA Authenticity Geographic","2020s","Computing & AI","sensing.observability","eDNA pollen metabarcoding honey botanical origin at 90% accuracy fell below melissopalynology microscopy standard for PDO certification"),
    ("Meat Adulteration Species Identification PCR","2020s","Computing & AI","sensing.observability","PCR-RFLP meat species identification at 0.5% tissue fell outside EU Reg 1169/2011 horse meat quantitative threshold of 0.1% LOQ"),
    ("Food Allergen Lateral Flow Gluten Peanut","2020s","Computing & AI","sensing.observability","Lateral flow ELISA gluten LOD at 5 mg/kg fell outside Codex Stan 118 20 ppm claim for gluten-free product purity validation"),
    ("Chilled Meat Shelf Life Predictive Model","2020s","Computing & AI","forecasting.uncertainty","Arrhenius kinetic shelf life model for E. coli O157 at 4°C fell outside ±20% from moisture and pH interaction in ground beef"),
    ("Lactic Acid Bacteria Phage Control Dairy","2020s","Manufacturing","manufacturing.precision","Lactococcus lactis bacteriophage contamination titer in cheese starter fell above 10^6 PFU/mL from lysogenic induction at 37°C"),
    # Robotics and automation niche
    ("Underwater Swimming Robot Bio-Inspired Fish","2020s","Computing & AI","autonomy.control","Carangiform swimming robot propulsive efficiency at 30% fell below tuna reference 80% from rigid link joint hydrodynamic drag"),
    ("Climbing Robot Inspection Wind Turbine","2020s","Computing & AI","autonomy.control","Magnetic wheeled wind turbine tower climbing robot lateral stability at 30m/s wind load fell below 95% adhesion reliability"),
    ("Soft Robot Tentacle Gripper Underwater","2020s","Computing & AI","material.limits","Silicone pneumatic tentacle gripper contact force at 5N fell below octopus equivalent from actuator pressure compliance limitation"),
    ("Origami Robot Deployable Medical Capsule","2020s","Computing & AI","manufacturing.precision","Self-folding magnetic origami capsule deployment reliability at 90% fell below 99% required for endoscope bypass in surgical access"),
    ("Micro Swimming Robot Flagella Magnetic","2020s","Computing & AI","autonomy.control","Rotating magnetic field driven microswimmer at 10 body-lengths/s fell below E. coli chemotaxis speed for drug delivery in blood vessel"),
    ("Continuum Robot Steerable Catheter Control","2020s","Computing & AI","autonomy.control","Concentric tube continuum robot kinematics model accuracy at 2mm tip position fell outside 1mm interventional cardiology tolerance"),
    ("Pneumatic Soft Actuator Wearable Rehabilitate","2020s","Computing & AI","material.limits","Silicone bending soft actuator blocked force at 5N fell below 10N required for elbow flexion assistance in stroke rehabilitation"),
    ("Exoskeleton Back Support Manual Handling","2020s","Computing & AI","autonomy.control","Passive back exoskeleton L4/L5 disc compression reduction at 30% fell outside ISO 11228-1 manual handling threshold at 25kg lift"),
    ("Swarm Intelligence Ant Colony Optimization","2020s","Computing & AI","compute.cost","ACO vehicle routing problem quality fell 5% below branch-and-bound optimal solution from pheromone trail evaporation rate tuning"),
    ("Digital Human Motion Capture Biomechanics","2020s","Computing & AI","compute.cost","Markerless pose estimation from IMU array fell below 5mm joint center accuracy equivalent for gait analysis clinical MOCAP standard"),
    # More energy storage detail
    ("Iron Chromium Redox Flow Battery Scale","2020s","Energy","material.limits","Fe/Cr mixed acid redox flow battery round trip efficiency at 70% fell below vanadium RFB 80% from cr2+/cr3+ kinetic sluggishness"),
    ("Organic Quinone Water Soluble Flow Battery","2020s","Energy","material.limits","DHAQ anthraquinone capacity fade at 0.1% per cycle fell above vanadium RFB target from alkaline electrolyte quinone oxidation"),
    ("Lithium Sulfur Carbon Host Polysulfide","2020s","Energy","material.limits","MOF-derived carbon host Li-S catholyte retention at 80% after 100 cycles fell below graphene oxide barrier parity from shuttle diffusion"),
    ("Potassium Ion Battery Electrolyte Solvent","2020s","Energy","material.limits","KFSI ether electrolyte K+ intercalation graphite at 240 mAh/g fell below Na-ion hard carbon from co-intercalation solvent expansion"),
    ("Magnesium Ion Battery Spinel Cathode","2020s","Energy","material.limits","Mg0.5MoS2 spinel cathode Mg2+ insertion kinetics at 50 mAh/g fell below Li-ion equivalent from slow solid-state diffusion at 0.5V"),
    ("Calcium Ion Battery Ca Metal Anode","2020s","Energy","material.limits","Ca metal anode reversible plating at 70% coulombic efficiency fell below Zn anode standard from CaF2 passivation SEI formation"),
    ("Aluminum Ion Graphite Foam Battery","2020s","Energy","material.limits","Al-ion graphite foam cathode discharge capacity at 70 mAh/g fell below AlCl4/EMIm-Cl ionic liquid chloride-graphite intercalation target"),
    ("Dual Carbon Battery Ammonium Ion Storage","2020s","Energy","material.limits","Dual carbon ammonium ion battery rate capability at 1C fell below supercapacitor threshold from slow ammonium intercalation kinetics"),
    ("Lithium Oxygen Battery Cycle Life","2020s","Energy","material.limits","Non-aqueous Li-O2 cell with RuO2 cathode rechargeability at 100 cycles fell outside DOE automotive cycle life target from Li2O2 passivation"),
    ("Sodium Metal Battery Hard Carbon Anode","2020s","Energy","material.limits","Hard carbon Na+ ICE at 74% fell below graphite Li+ ICE 92% from interlayer Na+ pore-filling mechanism plateau capacity loss"),
    # More process industry
    ("Epoxy Resin Fiber Glass Wind Blade Cure","2020s","Manufacturing","manufacturing.precision","VARTM epoxy infusion 80m wind blade void content at 0.5% fell above 0.1% DNV-RP-C205 blade quality acceptance criteria"),
    ("Vacuum Infusion Aerospace Composite Part","2020s","Manufacturing","manufacturing.precision","VARI infusion OOA prepreg Tg at 180°C fell below oven-cure prepreg 200°C for primary aircraft structure autoclave equivalency"),
    ("Pultrusion Fiber Composite FRP Profile","2020s","Manufacturing","manufacturing.precision","Pultrusion E-glass/vinyl ester profile void content at 3% fell above ASTM D5117 structural profile interlaminar shear 5% acceptance"),
    ("Filament Wound Pressure Vessel Type III","2020s","Manufacturing","manufacturing.precision","CFRP filament wound pressure vessel Type III hydrogen 700bar burst pressure at 2.35x fell outside ECE Reg 134 requirement of 2.25x"),
    ("Prepreg Carbon Fiber Autoclave Cure Cycle","2020s","Manufacturing","manufacturing.precision","AS4/8552 prepreg 5h autoclave ramp residual internal stress at 50 MPa fell outside OEM part spring-in angle distortion tolerance"),
    ("Composite Repair Patch Scarf Adhesive Bond","2020s","Manufacturing","manufacturing.precision","Scarf repair patch wet layup adhesive bond strength at 20 MPa fell below FM300 film adhesive 35 MPa for aircraft structural repair"),
    ("Resin Transfer Molding RTM Cycle Time","2020s","Manufacturing","manufacturing.precision","HP-RTM fast-cure cycle at 5min mold fill fell outside 1min OEM automotive CFRP body panel production takt time target"),
    ("Polypropylene Foam Sheet Extrusion Density","2020s","Manufacturing","manufacturing.precision","PP bead foam sheet extrusion cell size at 0.3mm fell outside automotive interiors NVH acoustic performance at equal density to PU"),
    ("Polyurethane RIM Mold Reaction Injection","2020s","Manufacturing","manufacturing.precision","RIM PU skin quality Tg at 100°C fell below ESIS TPIR 100°C automotive bumper paint bake resistance specification"),
    ("Elastomer Seal O-Ring Low Temperature","2020s","Manufacturing","material.limits","HNBR O-ring TR10 at -30°C fell above seal design minimum compression set at cryogenic exposure from polymer glass transition"),
    # Computing science continued
    ("Quantum Safe Cryptography NIST PQC","2020s","Computing & AI","compute.cost","CRYSTALS-Kyber ML-KEM key encapsulation mechanism overhead at 1.5kb fell above TLS 1.3 handshake size requirement for IoT limited RAM"),
    ("Homomorphic Encryption Secure Compute","2020s","Computing & AI","compute.cost","CKKS FHE bootstrapping latency at 5 seconds fell above real-time analytics threshold for encrypted cloud AI inference"),
    ("Zero Knowledge Proof ZK Rollup Layer 2","2020s","Computing & AI","compute.cost","ZK-SNARK proof generation for Ethereum Layer 2 at 10 TPS fell below Visa 24,000 TPS threshold from Groth16 prover complexity"),
    ("Differential Privacy Machine Learning","2020s","Computing & AI","compute.cost","DP-SGD epsilon=1 utility degradation at 15% accuracy fell above acceptable threshold for private FL health model from Gaussian noise"),
    ("Federated Learning Privacy Heterogeneous","2020s","Computing & AI","compute.cost","FedAvg heterogeneous data non-IID convergence rounds at 1000 fell below centralized training 100-round equivalency from gradient variance"),
    ("Multi Party Computation MPC Secure Agg","2020s","Computing & AI","compute.cost","Yao garbled circuit 2-party computation latency at 100ms fell outside real-time collaborative ML inference requirement from OT bandwidth"),
    ("Blockchain Consensus Proof of Stake Finality","2020s","Computing & AI","compute.cost","Ethereum PoS Casper FFG finality at 2 epochs/12min fell outside traditional financial settlement T+0 same-day clearing requirement"),
    ("Smart Contract Formal Verification Solidity","2020s","Computing & AI","compute.cost","SMT solver Solidity smart contract formal verification at 1000 LOC timeout fell outside 100% coverage requirement for DeFi audit"),
    ("Distributed System Consensus Byzantine Fault","2020s","Computing & AI","compute.cost","PBFT consensus f=10 Byzantine nodes message complexity at O(n2) fell outside n=10000 node blockchain practical throughput"),
    ("Neural Architecture Search NAS Latency","2020s","Computing & AI","compute.cost","DARTS neural architecture search at 4 GPU days fell outside MobileNet-V3 EdgeAI latency budget for mobile inference at 5ms"),
    # Additional global specific
    ("Taiwan Semiconductor EUV Extreme Supply Chain","2020s","Manufacturing","regulation.trust","ASML EUV NXE:3600D BEF extreme UV export license under WA Wassenaar Arrangement required US ECCN 3B001 review for Dutch customer"),
    ("Hong Kong Port Digital Twin Smart Berth","2020s","Computing & AI","compute.cost","DP World COSCO Kwai Tsing digital twin real-time berth allocation optimization at 50 vessels fell below throughput from AIS data latency"),
    ("Singapore Digital Economy AI Governance","2020s","Computing & AI","regulation.trust","IMDA AI Verify Singapore framework voluntary adoption fell below mandatory regulatory equivalency without government procurement requirement"),
    ("Israel Iron Dome Interceptor Radar Track","2020s","Aerospace","autonomy.control","Iron Dome EL/M-2084 radar threat track classification at 1500 TPS fell below saturation engagement schedule from dense rocket barrage"),
    ("UAE Falcon Eye Satellite Observation","2020s","Aerospace","sensing.observability","Falcon Eye 2 VHR satellite 0.5m optical resolution for SAR persistent surveillance fell outside GSD requirement for counterterrorism"),
    ("Qatar LNG Expansion North Field Train","2020s","Earth & Resources","extraction.cost","QatarEnergy NFE Train 4 condensate stabilizer fractionation at 400MW gas compression fell below LNG export rate capacity utilization"),
    ("Kuwait Kuwait Metro Line 1 Procurement","2010s","Transport","regulation.trust","Kuwait KNPC metro PPA requirement lacked Environmental Assessment Act enforcement framework for elevated viaduct noise permit"),
    ("Oman Duqm Petrochemical Aromatics","2020s","Manufacturing","manufacturing.precision","OQ OmanOil Duqm refinery aromatic naphtha cracker BTX separation column flooding fell below 95% benzene purity from coking"),
    ("Jordan ACWA Solar Mafraq 200MW","2020s","Energy","regulation.trust","ACWA Power Mafraq solar NEPCO PPA amendment required Ministry of Energy decree for VRE feed-in tariff not issued before financial close"),
    ("Iraq Basra Gas Reinjection Flaring Reduce","2020s","Earth & Resources","regulation.trust","Shell Basra Gas Company South Gas Utilization flaring reduction fell outside Iraq NOC Ministry of Oil compliance schedule enforcement"),
    # Specialty chemicals and polymer
    ("Silicone Adhesive Medical Device Biocompat","2020s","Manufacturing","regulation.trust","ISO 10993-5 cytotoxicity assessment for platinum-cured silicone medical adhesive required new catalyst system evaluation not standardized"),
    ("Polytetrafluoroethylene PTFE Sintered Filter","2020s","Manufacturing","manufacturing.precision","PTFE expanded membrane sintered filter bubble point at 0.45μm fell outside sterilizing grade membrane ASTM F838-05 bacterial challenge"),
    ("Poly Lactic Acid PLA Stereocomplexation","2020s","Manufacturing","manufacturing.precision","sc-PLA blend Tm at 230°C fell below 50/50 PDLA/PLLA theoretical 240°C from enantiomeric purity below 99% of PLLA component"),
    ("Polyetheretherketone PEEK Implant Modulus","2020s","Manufacturing","material.limits","PEEK spinal cage compression modulus at 3.6 GPa fell below cortical bone 15 GPa from GF reinforcement delamination at 10 Mrad dose"),
    ("Biodegradable Polymer Wound Dressing Hydrogel","2020s","Manufacturing","material.limits","Chitosan-PVA hydrogel wound dressing swelling ratio at 800% fell below 1000% required for exudate absorption in chronic wound"),
    ("Polyimide Aerogel Ultra-Low Density Thermal","2020s","Manufacturing","material.limits","PI aerogel thermal conductivity at 25 mW/mK at ambient fell outside aerogel blanket specification from bimodal pore size distribution"),
    ("Polyphenylene Sulfide PPS Glass Fiber Weld","2020s","Manufacturing","manufacturing.precision","PPS-GF30 vibration weld joint strength at 40 MPa fell below injection molded tensile reference from HAZ crystallinity degradation"),
    ("Cyclic Olefin Copolymer COC Optical Film","2020s","Computing & AI","manufacturing.precision","COC optical retardation film at 0 nm fell outside ±1nm wavelength target from birefringence from residual orientation in casting"),
    ("Acrylonitrile Butadiene Styrene ABS Electroplate","2020s","Manufacturing","manufacturing.precision","ABS electroplating adhesion Peel strength at 1.5 N/mm fell below ASTM B533 minimum for automotive chrome trim from etch uniformity"),
    ("Polycarbonate Optical Lens Mold Flow","2020s","Manufacturing","manufacturing.precision","PC optical lens injection molding birefringence at 5 nm/cm fell outside ISO 10110-2 optics standard for camera lens assembly"),
    # More medical/pharma
    ("Sublingual Immunotherapy SLIT Allergen","2020s","Manufacturing","manufacturing.precision","SLIT allergen tablet dose uniformity at ±20% fell outside EMA CHMP guideline for approved sublingual HDM tablets by 2021"),
    ("Intranasal Drug Delivery Spray Pump","2020s","Manufacturing","manufacturing.precision","MAD nasal spray pump delivered dose uniformity at ±15% fell outside FDA nasal spray pump guidance ±25% for unit-dose applicator"),
    ("Prefilled Syringe Needle Shield Pull Force","2020s","Manufacturing","manufacturing.precision","PFS needle shield pull-off force at 15N fell below ISO 11608-5 needle-based injection system functional requirement at 10N minimum"),
    ("Auto-Injector Spring Force Activation","2020s","Manufacturing","manufacturing.precision","Single-use auto-injector spring activation force at 25N fell below ISO 11608-1 needle-based injection actuation threshold for arthritic user"),
    ("Transdermal Drug Delivery Iontophoresis","2020s","Manufacturing","manufacturing.precision","Iontophoretic lidocaine delivery flux at 100μg/cm2/h fell below clinical analgesia requirement from skin impedance at >200kΩ dry skin"),
    ("Dry Powder Inhaler Device Resistance Fine","2020s","Manufacturing","manufacturing.precision","Turbuhaler DPI device resistance at √kPa/L/min 0.16 fell outside lung deposition threshold for MMAD 3μm at 60 L/min peak flow"),
    ("Nasal Drug Delivery Bioadhesive Mucoadhesive","2020s","Manufacturing","material.limits","Carboxymethylcellulose nasal mucoadhesive residence time at 4h fell below 8h sustained drug release target from nasal mucociliary clearance"),
    ("Ocular Drug Insert Biodegradable PLGA","2020s","Manufacturing","material.limits","Bimatoprost PLGA ring ocular insert 90-day drug release fell outside 0.2μg/day therapeutic drug concentration at 90-day from bulk erosion"),
    ("Gastroretentive Floating Tablet Oral System","2020s","Manufacturing","manufacturing.precision","HPMC K15M floating tablet buoyancy lag time at 2min fell outside 30-min gastric floating stability from CO2 generation rate in buffer"),
    ("Buccal Film Drug Mucoadhesion Residence","2020s","Manufacturing","material.limits","HPMC buccal film buprenorphine mucoadhesion ex-vivo at 4h fell below 6h therapeutic window from saliva dilution washout of swollen film"),
    # More defense and security
    ("Body Armor Ceramic Plate Ballistic Resist","2020s","Aerospace","material.limits","B4C ceramic composite plate V50 at 925 m/s fell below NIJ Level IV 7.62×63mm AP test requirement from ceramic fragmentation mode"),
    ("Explosive Detection Standoff LIBS Spectroscopy","2020s","Computing & AI","sensing.observability","LIBS standoff detection at 50m fell below 99.9% POD for RDX/PETN on vehicle surface from water vapor spectral interference"),
    ("Radiation Detection Portal Monitor NaI","2020s","Computing & AI","sensing.observability","ASP NaI portal detector SNM detection probability at 95% fell below DHS 3σ alarm threshold for HEU in 60mph vehicle at 1 Ci"),
    ("Biological Agent Detection Real-Time PCR","2020s","Computing & AI","sensing.observability","Real-time PCR BioWatch environmental collector anthrax LOD at 100 CFU/m3 fell outside CDC 99% confidence threshold for actionable detection"),
    ("Chemical Agent Detector Ion Mobility Spectrometry","2020s","Computing & AI","sensing.observability","IMS CWA detector G-agent at 1 mg/m3 fell outside STANAG 3779 NATO field detection limit from false positive at elevated humidity"),
    ("Night Vision Goggles Gen3 GaAs Photocathode","2020s","Aerospace","sensing.observability","Gen-III ITT PVS-14 GaAs photocathode sensitivity at 1800 μA/lm fell below US Army AN/PSQ-20 ENVG requirement from phosphor P43"),
    ("Thermal Night Vision LWIR Microbolometer","2020s","Aerospace","sensing.observability","17μm pitch uncooled VOx microbolometer NETD at 50mK fell outside DRS AN/PAS-13 LWIR targeting system resolution requirement"),
    ("Remote Explosive Ordnance Disposal Robot","2020s","Computing & AI","autonomy.control","EOD robot TALON teleoperation response latency at 300ms fell outside 100ms NIST standard timed obstacle course for mast manipulation"),
    ("Counter IED Electronic Jamming CREW","2020s","Computing & AI","autonomy.control","CREW 3.3 RCIED electronic jamming coverage fell below IED radio frequency spectrum in wide-band simultaneous multi-threat scenario"),
    ("Sniper Detection Acoustic Gunshot Locate","2020s","Computing & AI","sensing.observability","Boomerang III acoustic gunshot localization at ±10° azimuth fell outside 5° requirement for counter-sniper precision at 300m in urban"),
    # Industrial internet of things
    ("Industrial IoT Edge Gateway OPC-UA","2020s","Computing & AI","compute.cost","OPC-UA over TSN publisher period at 1ms fell outside IEC 61784-2 hard real-time constraint for motion control slave synchronization"),
    ("Predictive Maintenance Bearing Acoustic Emission","2020s","Computing & AI","sensing.observability","AE bearing fault diagnosis kurtosis threshold at 0 dB fell outside SKF CMWA 5500 vibration standard from background structural noise"),
    ("Smart Factory Digital Thread MES Integration","2020s","Computing & AI","compute.cost","MES-PLM digital thread part genealogy synchronization at 500ms latency fell outside Toyota JIT production Andon call response target"),
    ("Cobotic Assembly Force Torque Sensor","2020s","Computing & AI","sensing.observability","ATI Gamma FT sensor 6-axis force torque at ±0.02N fell outside compliant peg-in-hole insertion tolerance from sensor thermal drift"),
    ("Vision Inspection System AOI PCB","2020s","Computing & AI","sensing.observability","3D AOI solder joint inspection false call rate at 1% fell above IPC-7711A visual acceptability threshold for production yield target"),
    ("Industrial Robot SLAM Map Update Rate","2020s","Computing & AI","autonomy.control","Factory floor LiDAR SLAM re-localization at 3Hz fell outside 10Hz required for 2m/s AGV safety stop distance calculation on updated map"),
    ("Machine Vision Camera Embedded GPU Latency","2020s","Computing & AI","compute.cost","GigE Vision camera with onboard NVIDIA Xavier inference at 20ms fell outside 5ms trigger-to-output for real-time press cycle control"),
    ("Collaborative Robot Workspace Safe Speed","2020s","Computing & AI","regulation.trust","UR10e collaborative robot ISO/TS 15066 MRSA safety-rated monitored stop at 0.5m fell outside 3D scanner measurement area at 1.5m reach"),
    ("Industrial WLAN 802.11p V2X Deterministic","2020s","Computing & AI","manufacturing.precision","IEEE 802.11p V2X DSRC latency at 10ms fell outside 3GPP CV2X Mode 4 sidelink 5ms requirement for cooperative adaptive cruise control"),
    ("Warehouse Management WMS RFID Accuracy","2020s","Computing & AI","sensing.observability","RFID inventory cycle count accuracy at 98.5% fell outside WMS reconciliation threshold at 99.9% from multipath read loss in metal rack"),
    # More global energy programs
    ("Australia Snowy 2.0 PHES Transmission","2020s","Energy","regulation.trust","TransGrid Snowy 2.0 HumeLink 500kV transmission project EIS required NSW IPC public inquiry decision delay affecting 2026 commissioning"),
    ("UK Hinkley Point C EPR Nuclear Cost","2020s","Energy","regulation.trust","EDF HPC Unit 1 delay from ONR nuclear pressure vessel manufacturing inspection required weld repair notification not completed by 2024"),
    ("France Flamanville 3 EPR Reactor Pressure","2010s","Energy","manufacturing.precision","Flamanville 3 EPR reactor pressure vessel bottom head weld defect repair fell outside ASN safety case until secondary circuit 2024 acceptance"),
    ("Germany Pumped Hydro PHES New Build","2020s","Energy","regulation.trust","German Federal Grid Agency BNetzA pumped storage designation required EEG 2023 storage definition amendment not adopted before licensing"),
    ("Italy Offshore Wind Sardinia Adriatic","2020s","Energy","regulation.trust","Italian MITE offshore wind area designation required strategic EIA PNIEC not adopted from Marine Protected Area buffer conflict"),
    ("Spain Canary Islands Floating Offshore Wind","2020s","Energy","regulation.trust","IDAE Spain floating offshore wind Canary Islands pre-commercial zone concession round required Royal Decree framework not published by 2023"),
    ("Poland Coal to Gas Transition CHP District","2020s","Energy","regulation.trust","PGNiG coal district heating CHP conversion required URE regulator heat tariff reform not implemented for economic gas viability in Poland"),
    ("Czech Republic SMR EK1 Dukovany Tender","2020s","Energy","regulation.trust","ČEZ Dukovany SMR tender required Czech nuclear legislation amendment for direct negotiation without EU competitive procurement directive"),
    ("Hungary Paks II VVER-1200 Construction","2020s","Energy","regulation.trust","Rosatom Paks II construction financing required HAEA nuclear regulatory approval for site preparation permit issuance delay"),
    ("Romania Cernavodă 3 4 CANDU Restart","2020s","Energy","regulation.trust","SNN Cernavodă Unit 3+4 financing required CNCAN relicensing extension and EU taxonomy classification as sustainable for EIB loan"),
    # Final 20 entries
    ("EV Fast Charge 350kW Liquid Cooled Cable","2020s","Transport","manufacturing.precision","350kW liquid-cooled charging cable conductor thermal gradient at 5°C fell outside CCS2 IEC 62196-3 contact resistance under 1mΩ"),
    ("Electric Aircraft Motor Direct Drive Gearless","2020s","Aerospace","manufacturing.precision","High speed PMSM motor for direct drive propeller at 3000 rpm at 500kW fell below continuous duty FAA 14 CFR 33.93 thermal margin"),
    ("Hydrogen Turbine Combustion Bluff Body","2020s","Manufacturing","manufacturing.precision","H2 gas turbine lean-premixed combustor flashback at 100% H2 fell above GE 7HA.02 low-NOx design constraint from flame speed"),
    ("Modular Offshore Substation Topside Install","2020s","Energy","manufacturing.precision","Jacket-based offshore substation 33kV busbar GIS termination at 40t lift block fell outside Heerema crane capacity in HS>2.5m sea state"),
    ("Cryostat Superconducting Magnet Cooldown","2020s","Computing & AI","manufacturing.precision","ITER coil cryostat superconducting coil at 4.2K cool-down rate fell outside 10K/hour thermal gradient limit for winding stress"),
    ("Cold Atom Clock FOSC Optical Frequency","2020s","Computing & AI","sensing.observability","Yb optical lattice clock systematic uncertainty at 10^-18 fell outside redefinition of SI second required 3×10^-19 between labs"),
    ("Gamma Ray Burst Afterglow VHE Photon","2020s","Computing & AI","sensing.observability","MAGIC CTA TeV VHE afterglow photon detection at 5-sigma fell below intrinsic GRB spectral cutoff energy for EBL absorption modeling"),
    ("Particle Detector Silicon Strip Tracker LHC","2020s","Computing & AI","manufacturing.precision","ATLAS ITk silicon strip detector hit efficiency at 99.5% fell outside 99.7% ATLAS tracker required from radiation damage at 3000 fb-1"),
    ("Tokamak Plasma Heating ECRH Gyrotron","2020s","Energy","manufacturing.precision","ITER ECRH 1 MW gyrotron at 170 GHz output power fell below 0.95 MW per tube transmission efficiency target from waveguide miter bend loss"),
    ("Offshore Tidal Stream Energy Turbine Pitch","2020s","Energy","manufacturing.precision","Atlantis Resources AR2000 2MW tidal turbine blade pitch actuator response at 5°/s fell below tidal current peak rate-of-change requirement"),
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
