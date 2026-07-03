#!/usr/bin/env python3
"""Programmatic generator: create large numbers of unique entries via templates."""
import argparse, json, pathlib, hashlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Template parameters
BLOCKERS = [
    ("manufacturing.precision", "fabrication tolerance"),
    ("material.limits", "material performance limit"),
    ("regulation.trust", "regulatory framework gap"),
    ("sensing.observability", "sensor resolution limit"),
    ("autonomy.control", "autonomous control failure"),
    ("compute.cost", "compute cost ceiling"),
    ("energy.density", "energy density wall"),
    ("forecasting.uncertainty", "prediction uncertainty"),
    ("extraction.cost", "extraction cost barrier"),
    ("interface.efficiency", "interface efficiency loss"),
]

FIELDS = ["Computing & AI", "Energy", "Aerospace", "Manufacturing", "Transport", 
          "Earth & Resources", "Materials & Chem"]

# Highly specific programs by domain - each tuple: (name, era, field, blocker_key, why_stalled)
ENTRIES = [
    # Hydrogen economy
    ("Alkaline Electrolyzer Stack Degradation 50MW","2020s","Energy","manufacturing.precision","Nickel mesh cathode coating delamination after 40000h at 80°C caused Faradaic efficiency drop below 80% at industrial scale"),
    ("PEM Electrolyzer Membrane Pinhole Detection","2020s","Energy","sensing.observability","In-situ Nafion pinhole formation detection lacked sensitivity below 10 μm diameter causing undetected cell crossover"),
    ("Solid Oxide Electrolyzer Hydrogen Production","2020s","Energy","manufacturing.precision","YSZ electrolyte thin film deposition uniformity at 10μm thickness on corrugated metal interconnect fell below 99% dense layer"),
    ("Anion Exchange Membrane Electrolyzer Stability","2020s","Energy","material.limits","AEM hydroxide conductivity and alkaline chemical stability at >80°C operation fell below target after 2000h"),
    ("Hydrogen Pipeline Embrittlement Grade Steel","2020s","Energy","material.limits","API 5L X70 steel hydrogen embrittlement susceptibility at 100 bar H2 pressure required pipeline wall thickness increase exceeding cost target"),
    ("Liquid Organic Hydrogen Carrier LOHC Dehydrogenation","2020s","Energy","manufacturing.precision","Dibenzyltoluene LOHC dehydrogenation catalyst platinum loading degradation at 300°C fell below 95% conversion after 500h"),
    ("Ammonia Cracker Ruthenium Catalyst Scale","2020s","Energy","manufacturing.precision","Ru/CNT catalyst ammonia decomposition activity at 450°C fell below 99.5% conversion needed for PEM fuel cell feed purity"),
    ("Hydrogen Compressor Diaphragm Fatigue","2020s","Energy","manufacturing.precision","High-pressure diaphragm compressor stainless steel membrane fatigue life at 1000 bar H2 fell below 10^8 cycle design target"),
    ("Type IV Composite Cylinder Hydrogen Storage","2020s","Energy","manufacturing.precision","CFRP overwrap thickness variability on HDPE liner caused burst pressure scatter exceeding ISO 11119-3 proof factor"),
    ("Hydrogen Metal Seal Fitting Permeation","2020s","Energy","material.limits","Stainless-steel Swagelok-type fitting hydrogen permeation rate at 350 bar exceeded SAE J2600 station protocol leak threshold"),
    # Battery specific
    ("Lithium Metal Anode Dendrite Suppression","2020s","Energy","material.limits","Lithium metal anode solid-electrolyte interphase stability over 500 cycles caused short-circuit risk in 5% of cells"),
    ("Silicon Anode Volume Expansion Binder","2020s","Energy","manufacturing.precision","Si-C composite anode 300% volume expansion caused electrode delamination from current collector after 100 cycles"),
    ("Lithium Sulfur Battery Shuttle Suppression","2020s","Energy","material.limits","Polysulfide shuttle through Celgard separator caused capacity fade of 0.5%/cycle exceeding EV range target degradation budget"),
    ("Sodium Ion Battery Layered Oxide Cathode","2020s","Energy","material.limits","O3-type NaNi0.5Mn0.5O2 capacity retention at 80% depth of discharge fell below 80% after 500 cycles from Jahn-Teller distortion"),
    ("Dual Ion Battery Graphite Anion Intercalation","2020s","Energy","manufacturing.precision","AlCl4 anion intercalation graphite cathode exfoliation at 100 mA/cm2 caused 30% capacity loss after 300 cycles"),
    ("Zinc Ion Battery Manganese Dissolution","2020s","Energy","material.limits","MnO2 cathode dissolution in mild zinc sulfate electrolyte caused Mn^2+ crossover poisoning zinc anode at 500 cycles"),
    ("Potassium Ion Battery Electrolyte Compatibility","2020s","Energy","material.limits","KFSI-based electrolyte graphite intercalation caused co-intercalation solvation sheath expansion and irreversible capacity loss"),
    ("All Solid State Battery Interfacial Resistance","2020s","Energy","manufacturing.precision","Li6PS5Cl argyrodite sulfide electrolyte-cathode interfacial impedance rose 10x after 50 charge-discharge cycles at 1C"),
    ("Lead Carbon Asymmetric Supercapacitor","2020s","Energy","manufacturing.precision","Lead-acid carbon additive electrode surface area uniformity at production scale fell below 100 m2/g needed for capacitive benefit"),
    ("Redox Flow Battery Vanadium Crossover","2020s","Energy","material.limits","Nafion 117 vanadium ion crossover at 50mM concentration per day caused electrolyte imbalance exceeding 5% capacity per week"),
    # Solar specific
    ("Perovskite Tandem Silicon Solar 30pct","2020s","Energy","manufacturing.precision","Perovskite/silicon tandem two-terminal cell current matching at 1.68/1.12 eV bandgap caused 3% mismatch loss at AM1.5G"),
    ("Kesterite CZTS Thin Film Earth-Abundant","2020s","Energy","material.limits","Cu2ZnSnS4 absorber layer open circuit voltage deficit from SnZn antisite disorder reached 400mV below Shockley-Queisser limit"),
    ("Organic Photovoltaic Non-Fullerene Acceptor","2020s","Energy","material.limits","PM6:Y6 blend morphology thermal stability at 85°C caused PCE drop from 15% to <10% within 200h under ISOS-L-1"),
    ("Concentrator Photovoltaic Multi-Junction III-V","2020s","Energy","manufacturing.precision","InGaP/GaAs/Ge 3J cell lattice mismatch threading dislocation density at 1000x concentration fell below 40% efficiency goal"),
    ("Bifacial Solar Panel Albedo Ground Reflection","2020s","Energy","sensing.observability","Rear irradiance non-uniformity sensing across bifacial module at 30% albedo caused soiling-corrected yield model error of 8%"),
    ("Tandem Perovskite All-Perovskite 1.8/1.2eV","2020s","Energy","material.limits","1.2eV narrow-bandgap Sn-Pb perovskite Sn^2+ oxidation to Sn^4+ caused carrier recombination limiting PCE to 20%"),
    ("Quantum Dot Infrared Solar Cell Colloidal","2020s","Energy","manufacturing.precision","PbS quantum dot film multi-layer deposition ligand exchange uniformity fell below 95% passivation required for infrared PCE"),
    ("Dye Sensitized Solar Cell Ionic Liquid Electrolyte","2020s","Energy","material.limits","Co(bpy)3 redox mediator in quasi-solid DSSC caused Nernst potential shift limiting photovoltage at 0.8V below N719 target"),
    ("Thermophotovoltaic GaSb Cell High Temperature","2020s","Energy","manufacturing.precision","GaSb TPV cell antireflection coating adhesion at 1500K emitter radiative heat cycling fell below 25% conversion efficiency"),
    ("Silicon Heterojunction Solar Cell Contact","2020s","Energy","manufacturing.precision","ITO/a-Si:H(p) hole contact resistivity in HJT cell at large-area screen print exceeded 0.5 Ω·cm2 series resistance target"),
    # Aerospace propulsion
    ("Rotating Detonation Engine Combustion Stability","2020s","Aerospace","manufacturing.precision","RDE detonation wave mode locking at continuous rotation required fuel-oxidizer injector uniformity below current fabrication spec"),
    ("Aerospike Nozzle Altitude Compensating","2020s","Aerospace","manufacturing.precision","Linear aerospike base pressure recirculation cooling at sea-level Mach 0 fell below TF30 turbine endurance spec at Isp target"),
    ("Liquid Oxygen Methane Engine Coking","2020s","Aerospace","material.limits","LOX/CH4 engine regenerative cooling channel coking deposition at 600K wall temperature exceeded allowable pressure drop margin"),
    ("High Power Electric Propulsion Hall Thruster MW","2020s","Aerospace","manufacturing.precision","MW-class Hall thruster cathode electron emitter barium tungstate depletion rate fell below 10000h mission life requirement"),
    ("Gridded Ion Engine Xenon Aperture Grid Erosion","2020s","Aerospace","manufacturing.precision","Molybdenum accel grid sputter erosion from charge-exchange ions caused grid aperture enlargement beyond Isp decay limit"),
    ("Solar Electric Propulsion SEP Power Management","2020s","Aerospace","manufacturing.precision","25kW Hall thruster power processing unit (PPU) switching frequency caused EMI exceeding spacecraft bus MIL-STD-461F limit"),
    ("Scramjet Isolator Shock Train Stability","2020s","Aerospace","autonomy.control","Scramjet unstart detection and recovery at Mach 7 via forebody inlet variable ramp required control bandwidth not achievable"),
    ("Turbofan Ceramic Heat Exchanger Intercooling","2020s","Aerospace","manufacturing.precision","SiC/SiC ceramic heat exchanger pressure drop and structural integrity at 1200°C LP compressor bleed fell below cycle efficiency target"),
    ("Hybrid Rocket Motor LOX HTPB Scale","2020s","Aerospace","manufacturing.precision","LOX/HTPB hybrid oxidizer injector regression rate uniformity at 90mm port diameter fell below specific impulse target at scale"),
    ("Nuclear Thermal Rocket Fuel Element Coating","2020s","Aerospace","material.limits","Tungsten-coated graphite composite NTR fuel element hydrogen corrosion rate at 2800K fell below 10-hour full-thrust mission life"),
    # Advanced sensors
    ("Single Photon Avalanche Diode Array 3D Imaging","2020s","Computing & AI","manufacturing.precision","SPAD array fill factor at 10μm pitch fell below 25% required for automotive LiDAR SNR at 150m range in daylight"),
    ("Graphene Hall Sensor Magnetic Field","2020s","Computing & AI","manufacturing.precision","CVD graphene Hall bar mobility at wafer-scale uniformity fell below 10000 cm2/V·s required for fT sensitivity at room temperature"),
    ("Photoacoustic Spectroscopy Trace Gas Sub-ppb","2020s","Computing & AI","manufacturing.precision","Resonant photoacoustic cell acoustic noise floor at 1 Pa/√Hz fell above sub-ppb methane detection limit in ambient pressure"),
    ("Quantum Cascade Laser Spectroscopy Field Deploy","2020s","Computing & AI","manufacturing.precision","QCL mid-IR spectrometer thermo-electric cooler power in field-deployable unit fell below operating temperature at 50°C ambient"),
    ("MEMS Microphone Array Beamforming","2020s","Computing & AI","manufacturing.precision","MEMS microphone array phase matching tolerance across 64 elements caused beamforming null depth below -30dB sidelobe spec"),
    ("Fiber Optic Gyroscope Tactical Grade","2020s","Computing & AI","manufacturing.precision","Sagnac coil reciprocity error from fiber birefringence in tactical FOG caused bias instability above 0.01°/h specification"),
    ("Terahertz Camera Room Temperature Imaging","2020s","Computing & AI","manufacturing.precision","Room-temperature THz microbolometer NEP at 300GHz fell above 10 pW/√Hz required for 1m standoff concealed object imaging"),
    ("Implantable Neural Recording 1024ch","2020s","Computing & AI","manufacturing.precision","1024-channel Utah array ASIC power density caused brain temperature rise above 1°C IEEE P11073 neural implant safety limit"),
    ("LIDAR Snow Fog Penetration Automotive","2020s","Computing & AI","sensing.observability","905nm time-of-flight LiDAR false return rate from snow backscatter exceeded 0.1% causing phantom obstacle detection in AEB"),
    ("Broadband Acoustic Phased Array Ultrasound","2020s","Computing & AI","manufacturing.precision","2D matrix ultrasound transducer element yield at 128x128 grid with <2% dead element rate fell below acceptable imaging standard"),
    # Climate sensors  
    ("Tropospheric Ozone Satellite Limb Sounder","2020s","Earth & Resources","sensing.observability","Limb radiance measurement sensitivity for 0.1 ppb tropospheric ozone change fell below GCOS Essential Climate Variable threshold"),
    ("Arctic Sea Level Tide Gauge GPS Combo","2020s","Earth & Resources","sensing.observability","Isostatic rebound correction from GPS-leveled tide gauge fell below 0.1mm/year precision needed for ice mass balance closure"),
    ("Glacier Mass Balance Gravimetry GRACE-FO","2020s","Earth & Resources","sensing.observability","GRACE-FO accelerometer noise floor caused gravity recovery uncertainty exceeding 5mm water equivalent for small mountain glaciers"),
    ("Atmospheric River Recon Drone Fleet","2020s","Earth & Resources","autonomy.control","Uncrewed aircraft atmospheric river cross-section profiling in 30m/s jet core wind fell outside endurance and control authority"),
    ("Deep Soil Carbon Coring Robotic System","2020s","Earth & Resources","manufacturing.precision","Robotic 3m soil carbon coring device sample integrity during wet clay extraction fell below USDA SOC analytical standard"),
    ("Subduction Zone Seafloor GPS Network","2020s","Earth & Resources","manufacturing.precision","Seafloor geodetic transponder absolute position drift at 200m depth exceeded 1mm/year coupling required for plate locking model"),
    ("Volcanic SO2 Emission Satellite TROPOMI","2020s","Earth & Resources","sensing.observability","TROPOMI SO2 small emission source detection at <500 tonne/day fell below EPA VOCS mass flux monitoring threshold"),
    ("Urban Heat Island Hyperlocal Mapping","2020s","Earth & Resources","sensing.observability","Thermal IR drone survey at 0.1m GSD fell below 0.5°C surface temperature resolution for cool roof policy verification"),
    ("Antarctic Ozone Hole Lidar Vertical Profile","2020s","Earth & Resources","sensing.observability","Differential absorption lidar ozone profile vertical resolution at 1km fell below WMO NDACC standard for 18-22km polar vortex"),
    ("Ionospheric Radio Scintillation GPS Array","2020s","Computing & AI","sensing.observability","GPS scintillation index S4 spatial correlation scale fell below 5km required for precise point positioning degradation forecasting"),
    # Materials science specific
    ("High Entropy Oxide Thin Film Dielectric","2020s","Materials & Chem","manufacturing.precision","5-component HEO amorphous film leakage current at 1V fell above 10^-8 A/cm2 required for DRAM high-k dielectric replacement"),
    ("MXene Ti3C2Tx Electromagnetic Shielding","2020s","Materials & Chem","manufacturing.precision","Ti3C2 MXene film oxidation in air humidity caused shielding effectiveness drop from 80 to 30 dB within 30 days"),
    ("Metal Organic Framework MOF Textile Filter","2020s","Materials & Chem","manufacturing.precision","UiO-66-NH2 MOF crystal growth on polyester fiber showed non-uniform coverage causing chemical warfare agent breakthrough"),
    ("Boron Nitride Nanotube Composite Aerospace","2020s","Materials & Chem","manufacturing.precision","BNNT alignment and dispersion in PEEK matrix at 10 vol% loading fell below 30% tensile strength improvement threshold"),
    ("Zintl Phase Thermoelectric Yb14MnSb11","2020s","Materials & Chem","manufacturing.precision","Yb14MnSb11 hot-press sintering grain boundary segregation at 1200°C caused electrical resistivity variance above ZT optimization"),
    ("Perovskite Oxide Proton Conductor Fuel Cell","2020s","Materials & Chem","material.limits","BaZr0.8Y0.2O3-δ proton conductivity at intermediate temperature 300-600°C fell below 10 mS/cm required for PCFC commercial interest"),
    ("Covalent Triazine Framework Gas Separation","2020s","Materials & Chem","manufacturing.precision","CTF membrane CO2/N2 selectivity at industrially relevant flue gas humidity of 80% fell 50% from water competitive adsorption"),
    ("Antiperovskite Solid Electrolyte Li3OCl","2020s","Materials & Chem","material.limits","Li3OCl antiperovskite ionic conductivity at room temperature fell below 0.1 mS/cm target due to grain boundary resistance"),
    ("High Entropy Carbide Thermal Barrier Coating","2020s","Materials & Chem","manufacturing.precision","(TiZrHfNbTa)C UHTC thermal spray coating porosity at 10% exceeded NASA TBC maximum for hypersonic sharp leading edge"),
    ("Electrocaloric Polymer Refrigerant Film","2020s","Materials & Chem","material.limits","P(VDF-TrFE-CFE) terpolymer electrocaloric strength at 50 MV/m electric field fell below 10K temperature change for solid-state cooling"),
    # Specific computing
    ("Compute-in-Memory SRAM AI Edge Chip","2020s","Computing & AI","manufacturing.precision","6T SRAM cell variation at 3nm node caused compute-in-memory multiply-accumulate output variance exceeding 8-bit precision"),
    ("Probabilistic Computing Ising Machine Optimizer","2020s","Computing & AI","manufacturing.precision","Oscillator-based Ising machine CMOS ring oscillator injection locking uniformity across 1000-spin array fell below annealing spec"),
    ("Carbon Nanotube FPGA Air-Gapped Logic","2020s","Computing & AI","manufacturing.precision","CNT-based FPGA logic cell density at 10^10 cm^-2 metallic tube contamination caused stuck-at fault rate above 1% per cell"),
    ("Optical Neural Network Matrix Multiply","2020s","Computing & AI","manufacturing.precision","Mach-Zehnder interferometer mesh phase error accumulation at 64x64 matrix scale caused output fidelity below 8-bit equivalent"),
    ("Memristor Crossbar Array Weight Update","2020s","Computing & AI","manufacturing.precision","HfO2 RRAM multi-level cell programming precision at 4 bits per cell fell below gradient update accuracy for ResNet-50 inference"),
    ("Stochastic Magnetic Tunnel Junction p-bit","2020s","Computing & AI","manufacturing.precision","p-bit thermal fluctuation rate at room temperature required sub-1ns free layer switching not achieved with current MgO barrier"),
    ("Ternary Logic CMOS Compute Architecture","2020s","Computing & AI","manufacturing.precision","Ternary-valued CMOS cell with NMOS/PMOS level shifter fell below 3-valued noise margin in 5nm node drive current variability"),
    ("Approximate Computing Fixed-Point Error Bound","2020s","Computing & AI","autonomy.control","Approximate adder error probability bound in neural network inference fell outside provable safety envelope for safety-critical AI"),
    ("Spiking Neural Network Neuromorphic Training","2020s","Computing & AI","compute.cost","Surrogate gradient backpropagation through time for 10-layer SNN training convergence required 100x compute vs ANN equivalent"),
    ("Reversible Computing Landauer Limit Chip","2020s","Computing & AI","manufacturing.precision","Reversible gate quantum dot cellular automata switching energy fell above Landauer limit kT ln2 due to non-adiabatic operation"),
    # Drug discovery
    ("AI Drug Design Target Docking Score","2020s","Computing & AI","compute.cost","Generative molecular docking scoring function calibration against FEP required 10^5 GPU-hours per target above CADD budget"),
    ("Cryo-EM Single Particle Resolution 1.5A","2020s","Computing & AI","compute.cost","CTF correction and particle picking for 500kDa protein at 1.5Å resolution required 10^6 particle images exceeding storage pipeline"),
    ("Mass Spectrometry Proteomics Deep Coverage","2020s","Computing & AI","compute.cost","DIA-MS spectral library matching for single-cell proteome coverage at 5000 proteins required 3h GPU compute per sample"),
    ("DNA Encoded Library DEL Hit Identification","2020s","Computing & AI","compute.cost","100M compound DEL selection count data ML model training for off-target deconvolution exceeded cloud compute budget per cycle"),
    ("Fragment Based Drug Discovery X-Ray Screen","2020s","Manufacturing","manufacturing.precision","Synchrotron beamline crystal soaking automation for 1000-fragment screen at 0.3mM fell below 50% crystal hit rate threshold"),
    ("PROTAC Targeted Protein Degradation Ternary","2020s","Manufacturing","manufacturing.precision","PROTAC ternary complex cooperativity between E3 ligase and target POI required linker conformational sampling not predictable by MD"),
    ("Antibody Drug Conjugate Site-Specific Conjugation","2020s","Manufacturing","manufacturing.precision","ADC DAR uniformity via THIOMAB site-specific conjugation fell below DAR 2.0 ±0.2 specification for clinical batch release"),
    ("Covalent Warhead Library Reactive Fragment","2020s","Manufacturing","manufacturing.precision","Chloroacetamide covalent fragment reactivity half-life in plasma fell below 2h required for target engagement in cell assay"),
    ("Affimer Binding Protein Phage Display Select","2020s","Manufacturing","manufacturing.precision","Affimer library phage display panning against membrane receptor in detergent fell below nanomolar Kd selection frequency"),
    ("Bispecific T-Cell Engager Manufacturability","2020s","Manufacturing","manufacturing.precision","Bispecific IgG knobs-into-holes chain mispairing during CHO co-expression fell below 90% homodimer-free purity target"),
    # Infrastructure sensors
    ("Bridge Corrosion Acoustic Emission Detect","2020s","Manufacturing","sensing.observability","AE sensor array discriminated stress corrosion cracking from traffic noise at SNR below 3dB in live-load bridge steel"),
    ("Pipeline Wall Thickness UT In-Line Inspect","2020s","Earth & Resources","sensing.observability","Ultrasonic in-line inspection tool wall thickness measurement at <5mm resolution in 30-inch diameter gas pipeline geofencing data"),
    ("Smart Concrete Embedded Sensor Long-Term","2020s","Manufacturing","manufacturing.precision","Embedded MEMS strain sensor ASIC drift under concrete alkaline environment exceeded 100μstrain calibration accuracy after 5 years"),
    ("Pothole Detection Road Surface AI Camera","2020s","Computing & AI","sensing.observability","Road surface anomaly classification from dashcam at 60km/h in rain fell below 90% F1 score required for maintenance trigger"),
    ("Airport Runway FOD Detection Radar","2020s","Computing & AI","sensing.observability","Millimeter wave radar foreign object debris detection at 5cm^2 RCS fell below FAA AC 150/5220-24 reliability standard in crosswind"),
    ("Tunnel Structural Health Sensor Array MEMS","2020s","Manufacturing","sensing.observability","Wireless MEMS inclinometer drift in road tunnel at 95% humidity caused settlement alarm false positive above 1/month threshold"),
    ("Dam Safety Piezometer Automated Reading","2020s","Earth & Resources","sensing.observability","Vibrating wire piezometer temperature correction accuracy in concrete dam seepage zone fell below 0.1m head dam safety threshold"),
    ("Water Main Break Acoustic Leak Correlator","2020s","Manufacturing","sensing.observability","Ground microphone leak correlation in polyethylene pipe at 200m fell below 0.5m location accuracy required for NRW reduction"),
    ("Power Transformer DGA Online Monitor","2020s","Computing & AI","sensing.observability","Online DGA photoacoustic H2 sensor detection limit fell above 5 ppm threshold for IEC 60599 incipient fault classification"),
    ("Railway Track Geometry Measurement Vehicle","2020s","Transport","sensing.observability","Inertial track geometry measurement at 200km/h alignment accuracy fell below EN 13848-2 wavelength band B isolation specification"),
    # Clean tech specific
    ("Electrochemical Ammonia Synthesis Faradaic","2020s","Manufacturing","manufacturing.precision","N2 reduction reaction electrochemical cell Faradaic efficiency at ambient pressure fell below 10% due to HER competition"),
    ("CO2 Methanation Power-to-Gas Sabatier","2020s","Manufacturing","manufacturing.precision","Structured catalyst Ni/Al2O3 Sabatier reactor CO2 conversion at 95% target required outlet temperature control below ±5°C"),
    ("Biological Methane Oxidation Landfill Cover","2020s","Earth & Resources","manufacturing.precision","Compost biocover methane oxidation efficiency at >500 g CH4/m2/day landfill emission fell below 90% LFG capture equivalency"),
    ("Algae Bioreactor Lipid Productivity Scale","2020s","Manufacturing","manufacturing.precision","Nannochloropsis flat-panel PBR lipid productivity at 1g/L/day fell below economic breakeven at 5000L outdoor module scale"),
    ("Bioelectrochemical CO2 Reduction Acetate","2020s","Manufacturing","manufacturing.precision","MES cathode Sporomusa ovata acetate production rate at -0.8V vs SHE fell below 1g/L/day required for economic carbon capture"),
    ("Electrodialysis Brine Concentration Desalination","2020s","Manufacturing","manufacturing.precision","EDR stack current efficiency at 95% target fell below spec due to co-ion transport at high NaCl concentration above 150g/L"),
    ("Photobioreactor Hydrogen Production Chlamydomonas","2020s","Energy","manufacturing.precision","Chlamydomonas reinhardtii sulfur-deprivation H2 yield at 200mL/L/h fell below 10-fold requirement for competitive solar H2 cost"),
    ("Constructed Phytoremediation Endophyte","2020s","Earth & Resources","manufacturing.precision","Poplar endophyte TCE degradation rate in saturated zone fell below 10 mg/kg/day needed for 5-year remediation target"),
    ("Vermicompost Bioreactor Scale Municipal Organic","2020s","Manufacturing","manufacturing.precision","Eisenia fetida red worm throughput at >2 kg organic waste/kg worm/week fell below SITA MSW diversion cost equivalency"),
    ("Geothermal Heat Pump COP Sub-Zero Ground","2020s","Energy","manufacturing.precision","Horizontal ground loop glycol heat transfer coefficient at -15°C soil temperature caused COP below 2.5 in Nordic winter"),
    # Medical AI
    ("Sepsis Early Warning AI ICU","2020s","Computing & AI","autonomy.control","SOFA-based sepsis prediction AI alert rate fell below 80% sensitivity at 4h advance warning without exceeding 30% alarm fatigue"),
    ("Radiology AI Chest X-Ray Pneumonia","2020s","Computing & AI","sensing.observability","CNN chest X-ray pneumonia detection AUC fell below 0.90 for portable AP views in ICU at image quality below diagnostic standard"),
    ("Surgical AI Video Landmark Tracking","2020s","Computing & AI","autonomy.control","Intraoperative instrument tracking AI failed to maintain 95% visibility in smoke-obscured laparoscopic field at 30fps"),
    ("Drug Dosing AI Pharmacokinetics Pediatric","2020s","Computing & AI","autonomy.control","Population PK model Bayesian dose adaptation for pediatric sepsis vancomycin fell outside 10-40 mg/L AUC/MIC target in 20%"),
    ("Clinical NLP ICD-10 Coding Accuracy","2020s","Computing & AI","autonomy.control","NLP ICD-10-CM code assignment from clinical notes fell below 90% F1 on rare diagnosis codes outside training distribution"),
    ("Diabetic Retinopathy AI Screening Rural","2020s","Computing & AI","sensing.observability","Non-mydriatic fundus photo grading AI for referable DR fell below 90% sensitivity in cataract-affected images in rural India"),
    ("AI ECG Atrial Fibrillation Smartwatch","2020s","Computing & AI","sensing.observability","Smartwatch PPG-to-ECG AI AF detection fell below 98% specificity from motion artifact at wrist site during exercise"),
    ("Cancer Pathology AI Ki-67 Quantification","2020s","Computing & AI","sensing.observability","Whole slide Ki-67 nuclear positivity counting AI fell below 5% interobserver variability equivalent on HER2-equivocal cases"),
    ("Predictive Hospital Deterioration Track","2020s","Computing & AI","autonomy.control","In-hospital vital sign deterioration prediction model alert specificity fell below 80% causing workflow disruption per Joint Commission"),
    ("AI Assisted Dermatology Melanoma Detection","2020s","Computing & AI","sensing.observability","Dermoscopy CNN melanoma sensitivity fell below dermatologist benchmark on acral lentiginous melanoma in pigmented skin"),
    # EV & mobility
    ("EV Fast Charge 800V Architecture Thermal","2020s","Transport","manufacturing.precision","800V SiC inverter gate driver isolation thermal resistance in EV high-power charging caused IGBT junction temperature overshoot"),
    ("Battery Electric Truck Axle Weight Distribution","2020s","Transport","regulation.trust","Federal Bridge Gross Weight Formula waiver for BEV truck exceeding 80,000 lb due to battery pack weight required FHWA rulemaking"),
    ("EV Charging Station OCPP Interoperability","2020s","Transport","regulation.trust","OCPP 2.0.1 smart charging implementation variance between EVSE vendors caused CPO ISO 15118-2 PnC interoperability failure"),
    ("Urban EV Delivery Last-Mile Fleet Charging","2020s","Transport","manufacturing.precision","Urban delivery EV depot overnight charging load peak caused transformer kVA overload requiring utility upgrade exceeding fleet ROI"),
    ("E-Bike Torque Sensor Assist Calibration","2020s","Transport","manufacturing.precision","Strain gauge bottom bracket torque sensor calibration drift at 10% humidity variation caused assist level classification error"),
    ("EV Battery Thermal Propagation Detection","2020s","Computing & AI","sensing.observability","In-pack gas sensor detection of thermal runaway precursor gases fell below 60s advance warning required for active safety response"),
    ("Second Life EV Battery Grid Stationary","2020s","Energy","sensing.observability","State of health estimation for second-life Li-ion pack from heterogeneous EV model fleet fell below ±5% SOH accuracy for grid bidding"),
    ("Wireless EV Charging 200kW Dynamic","2020s","Energy","manufacturing.precision","200kW dynamic wireless charging coil alignment accuracy at 100mm air gap fell below 85% efficiency at highway vehicle speed"),
    ("EV Battery Passport Digital Twin Material","2020s","Computing & AI","regulation.trust","EU Battery Regulation 2023/1542 digital passport data traceability for cobalt supply chain required GBA standard not finalized"),
    ("Battery Recycling Hydromet Black Mass Recovery","2020s","Manufacturing","manufacturing.precision","Lithium carbonate recovery from NMC811 black mass leach liquor solvent extraction fell below 90% at 5000t/year pilot scale"),
]

from _id_utils import slugify as name_to_key, unique_id, cross_field_unlocks, existing_title_set, normalize_title, atomic_write_json

FIELD_TO_BLOCKER_TO_UNLOCKS = {
    "Energy": ["Energy", "Transport", "Aerospace"],
    "Computing & AI": ["Computing & AI", "Manufacturing"],
    "Manufacturing": ["Manufacturing", "Computing & AI"],
    "Aerospace": ["Aerospace", "Energy", "Manufacturing"],
    "Transport": ["Transport", "Computing & AI"],
    "Earth & Resources": ["Earth & Resources", "Energy"],
    "Materials & Chem": ["Materials & Chem", "Manufacturing"],
}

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
    "energy.density":           ["Energy", "Transport", "Aerospace"],
    "compute.cost":             ["Computing & AI", "Manufacturing"],
    "material.limits":          ["Materials & Chem", "Manufacturing", "Aerospace"],
    "extraction.cost":          ["Earth & Resources", "Energy"],
    "interface.efficiency":     ["Energy", "Materials & Chem"],
    "regulation.trust":         ["Manufacturing", "Transport"],
    "manufacturing.precision":  ["Manufacturing", "Computing & AI"],
    "sensing.observability":    ["Computing & AI", "Earth & Resources"],
    "autonomy.control":         ["Computing & AI", "Transport"],
    "forecasting.uncertainty":  ["Earth & Resources", "Computing & AI"],
}

IMPACT_BASE = {
    "energy.density": 65, "compute.cost": 50, "material.limits": 60,
    "extraction.cost": 40, "interface.efficiency": 50, "regulation.trust": 45,
    "manufacturing.precision": 55, "sensing.observability": 45,
    "autonomy.control": 55, "forecasting.uncertainty": 35,
}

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
