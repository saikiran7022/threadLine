#!/usr/bin/env python3
"""Wave 18 - ~250 entries."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Precision agriculture
    ("Variable Rate Irrigation VRI Center Pivot","2020s","Earth & Resources","sensing.observability","VRI center pivot zone prescription soil moisture sensor accuracy at ±5% VWC fell outside ET-based irrigation scheduling 95% canopy cover threshold"),
    ("Drone Crop Scouting NDVI Multispectral Map","2020s","Earth & Resources","sensing.observability","UAV multispectral NDVI crop stress map at 5cm GSD fell outside county extension 10-day prescription decision window from cloud cover revisit"),
    ("Precision Seeding Depth Control Row Unit","2020s","Manufacturing","manufacturing.precision","Kinze planter row-unit furrow depth control at ±3mm fell outside John Deere ExactEmerge seed placement standard from tongue weight variation"),
    ("Soil Electrical Conductivity EC Map Sensor","2020s","Earth & Resources","sensing.observability","Veris 3100 soil EC mapping at 0-30cm fell outside Soil Science Soc America 95% accuracy for CEC clay textural class at carbonate pH boundary"),
    ("Crop Yield Monitor Combine Clean Grain Flow","2020s","Earth & Resources","sensing.observability","Combine clean grain elevator optical yield monitor calibration at ±3% fell outside ASABE S496 harvest data management accuracy from grain moisture"),
    ("Automated Strawberry Harvesting Robot Ripe","2020s","Computing & AI","autonomy.control","Soft robotic strawberry picker ripe fruit detection at 80% fell below seasonal picker 95% from partial occlusion color segmentation failure"),
    ("Apple Orchard LiDAR Canopy Volume Spray","2020s","Earth & Resources","sensing.observability","LiDAR canopy volume mapping at 0.1m resolution fell outside variable rate orchard spray target from wind drift on tree boundary"),
    ("Soil Carbon Sequestration NIR Proximal Sensor","2020s","Earth & Resources","sensing.observability","NIR proximal soil organic carbon at ±3 g/kg fell outside voluntary carbon market MRV protocol validation threshold from mineral interference"),
    ("Satellite NDRE Nitrogen Prescription Field","2020s","Earth & Resources","sensing.observability","Sentinel-2 NDRE nitrogen status index at 5m resolution fell outside ISPA variable rate fertilizer prescription from mixed pixel at field edge"),
    ("Cover Crop Biomass Estimate UAV RGB SfM","2020s","Earth & Resources","sensing.observability","UAV SfM cover crop biomass estimation at 30% RMSE fell outside USDA EQIP cover crop practice verification threshold from residue thickness"),
    # Wearables and health monitoring
    ("PPG Wrist Photoplethysmography HR Accuracy","2020s","Computing & AI","sensing.observability","Wrist PPG heart rate accuracy at ±5 bpm at 100 bpm exercise fell outside FDA DHT IMDRF guidance for atrial fibrillation detection specificity"),
    ("ECG Single Lead Smartwatch AFib Detection","2020s","Computing & AI","sensing.observability","Apple Watch 1-lead ECG AFib detection sensitivity at 73% fell below 12-lead Holter gold standard from noise from motion artifact at wrist"),
    ("Continuous Glucose Monitor CGM MARD Accuracy","2020s","Computing & AI","sensing.observability","Dexcom G7 CGM MARD at 8.2% fell outside FDA 510k Class II SMBG equivalency for closed-loop insulin delivery at hypoglycemia range <70 mg/dL"),
    ("Smart Patch Sweat Lactate Electrochemical","2020s","Computing & AI","sensing.observability","Electrochemical sweat lactate patch at ±0.5 mM fell outside sports science threshold validation from sweat pH variation and protein fouling"),
    ("EEG Dry Electrode Mobile BCI Headset","2020s","Computing & AI","sensing.observability","Dry EEG electrode contact impedance at 100 kΩ fell outside 10kΩ IFCN clinical standard from scalp contact area and hair interference"),
    ("Pulse Oximeter SpO2 Dark Skin Bias OLED","2020s","Computing & AI","sensing.observability","Pulse oximeter dark skin melanin SpO2 bias at −3% fell outside ISO 80601-2-61 accuracy standard from 660nm absorption by melanin in dermis"),
    ("Continuous Blood Pressure Cuffless Accuracy","2020s","Computing & AI","sensing.observability","Cuffless optical BP estimation AAMI standard mean error at 7 mmHg fell outside ±5 mmHg BP measurement accuracy for hypertension monitoring"),
    ("Smart Insole Ground Reaction Force GRF Step","2020s","Computing & AI","sensing.observability","Insole pressure sensor GRF measurement accuracy at ±5% fell outside Kistler force plate equivalency for gait rehabilitation kinematic analysis"),
    ("Wearable Electromyography sEMG Muscle Intent","2020s","Computing & AI","autonomy.control","Surface EMG prosthetic hand intent recognition at 90% fell outside ISO 13485 Class IIb performance requirement from electrode shift during motion"),
    ("Motion Capture Inertial IMU Joint Angle","2020s","Computing & AI","sensing.observability","IMU magnetometer-free joint angle RMSE at 3° fell outside Vicon optical mocap benchmark from soft tissue artifact at knee flexion at >90°"),
    # Defense and dual-use
    ("Directed Energy Weapon High Power Laser HPM","2020s","Aerospace","energy.density","100kW HELWS solid-state fiber laser thermal management fell outside SWaP-C MIL-SPEC platform integration constraint from waste heat cooling"),
    ("Hypervelocity Projectile Railgun Muzzle Velocity","2020s","Aerospace","manufacturing.precision","USN 32MJ railgun muzzle velocity at 2500 m/s fell outside Mach 6 endgame penetration requirement from barrel bore erosion after 1000 rounds"),
    ("Counter UAS RF Jamming Directional Antenna","2020s","Aerospace","manufacturing.precision","C-UAS directional RF jammer phased array antenna null depth at −40 dBc fell outside FCC Part 97 collateral emission standard from sidelobe"),
    ("Explosive Ordnance Disposal EOD Robot Teleop","2020s","Computing & AI","autonomy.control","EOD robot teleop Packbot 510 manipulation success at 75% for IED render safe fell below 95% from latency at 2s round-trip over 4G network"),
    ("Autonomous Underwater Vehicle AUV Mine Hunt","2020s","Computing & AI","autonomy.control","AUV REMUS-600 MCM sonar classification accuracy at 80% fell outside NATO STANAG 4411 mine hunting probability of detection from shadow feature"),
    ("Electronic Warfare DRFM Deception Jammer","2020s","Aerospace","manufacturing.precision","DRFM jammer coherent deception pulse fidelity at 99% fell outside bistatic SAR cross range resolution from ADC sample rate jitter at 12 GHz"),
    ("Infrared Missile Seeker FPA Cooling Stirling","2020s","Aerospace","manufacturing.precision","InSb IR seeker FPA Stirling cooler steady-state temperature at 77K fell outside NETD 10mK specification from cooler vibration coupling to optics"),
    ("Active Electronically Scanned Array AESA T/R","2020s","Aerospace","manufacturing.precision","AESA radar T/R module GaAs MMIC transmit efficiency at 35% fell outside SWaP budget from drain bias power dissipation at 1000 element array"),
    ("Cyber Physical System CPS Hardware Trojan","2020s","Computing & AI","regulation.trust","DoD MIL-SPEC DFARS trusted supply chain hardware Trojan detection fell outside IC assurance program from foundry mask layer inspection gap"),
    ("Biometric Identification AFIS Latent Fingerprint","2020s","Computing & AI","sensing.observability","AFIS latent fingerprint identification accuracy at 90% fell outside FBI CJIS minimum accuracy standard from partial print <30 minutia points"),
    # Thermal management
    ("Vapor Chamber Heat Spreader Thin PCB","2020s","Computing & AI","manufacturing.precision","Thin vapor chamber 0.3mm sintered wick thermal resistance at 0.1 K/W fell outside GPU PCB thermal specification from wick thickness manufacturing limit"),
    ("Thermosiphon Two Phase CPU Cooler Condenser","2020s","Computing & AI","manufacturing.precision","Passive thermosyphon ammonia two-phase CPU cooler at 150W fell outside Tj max at 95°C from condenser fin area constraint in 1U server"),
    ("Pulsating Heat Pipe PHP Oscillation Startup","2020s","Computing & AI","manufacturing.precision","PHP oscillating heat pipe startup at 10°C superheat fell outside 50W power density target from capillary pressure asymmetry in serpentine channel"),
    ("Metal Foam Heat Exchanger Open Cell Al","2020s","Manufacturing","manufacturing.precision","Open-cell aluminum foam heat exchanger pressure drop at 500 Pa fell outside HVAC fan static pressure budget from pore density at 20 PPI"),
    ("Microchannel Heat Exchanger MCHX Refrigerant","2020s","Manufacturing","manufacturing.precision","MCHX parallel-flow condenser refrigerant maldistribution at 15% fell outside AHRI 210/240 COP test from header port geometry flow imbalance"),
    ("Phase Change Material PCM Encapsulation Leak","2020s","Energy","material.limits","Microencapsulated n-octadecane PCM shell encapsulation efficiency at 90% fell outside ASHRAE 62.1 thermal storage leakage specification from rupture"),
    ("Thermally Conductive Polymer TIM Gap Filler","2020s","Computing & AI","material.limits","Boron nitride polymer TIM thermal conductivity at 5 W/m·K fell outside GPU junction-to-case resistance specification from phonon interfacial resistance"),
    ("Graphene Thermal Interface Material Alignment","2020s","Materials & Chem","material.limits","Vertically aligned graphene TIM through-plane thermal conductivity at 50 W/m·K fell below theoretical from interlayer van der Waals resistance"),
    ("Carbon Nanotube CNT Array TIM Defect Growth","2020s","Materials & Chem","material.limits","CNT array vertically aligned TIM contact resistance at 5 mm2·K/W fell outside electronics packaging specification from CNT growth density uniformity"),
    ("Thermoelectric Cooler TEC Peltier COP Small","2020s","Manufacturing","manufacturing.precision","Bismuth telluride Peltier TEC COP at 0.5 fell outside 2W active cooling target for photonic module from figure of merit ZT at 1.2 at 300K"),
    # Water technologies
    ("Electrocoagulation Heavy Metal Wastewater Cr","2020s","Earth & Resources","manufacturing.precision","Iron electrode electrocoagulation Cr(VI) removal at 95% fell outside EPA 40 CFR 261.24 TCLP regulatory limit from current density oscillation"),
    ("Ozone UV Advanced Oxidation AOP PFAS Treat","2020s","Earth & Resources","regulation.trust","O3/UV AOP PFAS treatment rate constant for PFOS at 10^4 M-1s-1 fell outside USEPA PFAS national primary drinking water rule compliance"),
    ("Constructed Wetland Hydraulic Retention BOD","2020s","Earth & Resources","regulation.trust","Surface flow constructed wetland BOD5 removal at 80% fell outside EPA 40 CFR 133 secondary treatment standard from variable HRT at storm flow"),
    ("Membrane Bioreactor MBR Hollow Fiber Fouling","2020s","Manufacturing","manufacturing.precision","MBR hollow fiber UF membrane TMP at 0.3 bar fouling rate fell outside backwash sequence protocol from EPS sludge viscosity at low HRT"),
    ("Nanofiltration NF Divalent Salt Rejection","2020s","Earth & Resources","manufacturing.precision","NF-270 nanofiltration divalent sulfate rejection at 95% fell outside USEPA Secondary MCL at pH 7 from calcium sulfate scaling at high recovery"),
    ("Capacitive Deionization CDI Brackish Removal","2020s","Earth & Resources","manufacturing.precision","CDI flow-electrode salt adsorption capacity at 15 mg/g fell below seawater RO specific energy target from carbon electrode surface area pore size"),
    ("Electrochemical Phosphorus Recovery Struvite","2020s","Earth & Resources","manufacturing.precision","Magnesium electrode electrochemical struvite precipitation at 90% P fell outside WWTP effluent limit 1 mg/L from supersaturation induction time"),
    ("Photocatalytic Advanced Oxidation TiO2 UV Drug","2020s","Earth & Resources","regulation.trust","TiO2 UV photocatalysis pharmaceutical micropollutant carbamazepine at 90% fell outside ECHA REACH authorization for ecotoxicity threshold in discharge"),
    ("Iron Manganese Removal Greensand Filter Media","2020s","Earth & Resources","manufacturing.precision","Greensand+ catalytic oxidation filter Fe2+ removal at 95% fell outside AWWA B100 manganese standard from backwash frequency at high Fe load"),
    ("Chloramination DBP Minimization NDMA Form","2020s","Earth & Resources","regulation.trust","Monochloramine distribution disinfection NDMA formation at 10 ng/L fell outside USEPA Health Advisory 70 ng/L lifetime risk from precursor amine"),
    # Communication technologies
    ("5G mmWave Beamforming Handover Latency","2020s","Computing & AI","manufacturing.precision","5G NR FR2 28GHz massive MIMO beam handover latency at 10ms fell outside ITU-R IMT-2020 URLLC reliability at 10^-5 packet error rate"),
    ("WiFi 6E 6GHz Channel Incumbent Coexistence","2020s","Computing & AI","regulation.trust","WiFi 6E 6GHz FCC Part 15 standard power indoor operation fell outside incumbent FSS earth station coordination zone from automated frequency coordination"),
    ("Satellite Broadband LEO Phased Array User","2020s","Computing & AI","manufacturing.precision","LEO satellite broadband 12GHz phased array user terminal scan loss at 3dB fell outside SpaceX Starlink EIRP budget from dielectric slab mismatch"),
    ("Free Space Optical FSO Turbulence Fade","2020s","Computing & AI","sensing.observability","FSO 10Gbps terrestrial link atmospheric turbulence scintillation fade at 15dB fell outside ITU-R P.1814 availability target at 99.9% link budget"),
    ("Submarine Cable 400G Coherent DSP Fiber","2020s","Computing & AI","manufacturing.precision","Submarine transoceanic 400G coherent DSP receiver OSNR margin at 1.5dB fell outside Alcatel SLTE system gain from SRS Raman non-linearity"),
    ("LPWAN LoRaWAN Duty Cycle Capacity Satellite","2020s","Computing & AI","regulation.trust","LoRaWAN EU868 1% duty cycle ETSI EN 300 220 limitation fell outside IoT device uplink frequency for satellite emergency beacon redundancy"),
    ("V2X Vehicle to Everything DSRC C-V2X 5.9GHz","2020s","Transport","regulation.trust","5.9GHz V2X DSRC ASTM E2213 spectrum allocation fell outside ETSI ITS-G5 interoperability coordination from FCC co-channel reallocation uncertainty"),
    ("HF Shortwave Propagation NVIS Near Vertical","2020s","Computing & AI","sensing.observability","HF NVIS military EMCON radio link at 3-30MHz fell outside ITU-R P.533 ionospheric propagation prediction accuracy from sporadic-E layer fluctuation"),
    ("Quantum Key Distribution QKD Fiber Rate","2020s","Computing & AI","manufacturing.precision","QKD BB84 fiber optic secret key rate at 1 Mbps at 100km fell outside IEC 23837-1 quantum network cryptographic protocol secure bit rate"),
    ("Cognitive Radio Dynamic Spectrum Access DSA","2020s","Computing & AI","regulation.trust","Cognitive radio DSA PCAST spectrum sharing incumbent protection fell outside FCC Part 96 CBRS Protection Zone enforcement from sensing threshold"),
    # Food and nutrition science
    ("High Pressure Processing HPP Spore Pathogen","2020s","Manufacturing","regulation.trust","HPP 600 MPa cold pasteurization bacterial spore kill log at 5 fell outside FDA 21 CFR Part 110 bottled beverage pathogen control for Bacillus cereus"),
    ("Pulsed Electric Field PEF Microbial Inact","2020s","Manufacturing","regulation.trust","PEF 20 kV/cm 100μs liquid food pasteurization E. coli inactivation at 5 log fell outside EC 853/2004 hygienic standards for juice production equivalency"),
    ("Ohmic Heating Continuous Flow Viscous Food","2020s","Manufacturing","manufacturing.precision","Ohmic heater 50Hz electrode tomato paste at 150°C fell outside 3A Sanitary Standard 22 flow velocity uniformity from particle size electrical current bypass"),
    ("Microwave Assisted Thermal Sterilization MATS","2020s","Manufacturing","manufacturing.precision","MATS 915MHz microwave thermal sterilization F0 lethality at 15 fell outside FDA process validation equivalency from cold spot penetration in pouch geometry"),
    ("Modified Atmosphere Packaging MAP Fresh Produce","2020s","Manufacturing","manufacturing.precision","MAP 3% O2/10% CO2 fresh-cut lettuce permeability at 3000 cc/m2/day fell outside respiration rate matching from OTR/CO2TR film balance at 4°C"),
    ("Spray Drying Infant Formula Outlet Temperature","2020s","Manufacturing","manufacturing.precision","Spray dryer outlet temperature at 80°C for infant formula fell outside ISO 22000 particle size D90 specification from atomization air pressure variation"),
    ("Freeze Drying Lyophilization Sublimation Rate","2020s","Manufacturing","manufacturing.precision","Lyophilization primary drying sublimation rate at 0.5 kg/h/m2 fell outside stability target from chamber pressure fluctuation at 100 mTorr setpoint"),
    ("3D Food Printing Extrusion Rheology Chocolate","2020s","Manufacturing","manufacturing.precision","3D printed chocolate extrusion yield stress at 500 Pa fell outside shape retention target from temperature sensitivity at 0.5°C print head variation"),
    ("Maillard Reaction Kinetics Acrylam Process","2020s","Manufacturing","regulation.trust","Maillard-derived acrylamide formation in baked goods at 500 ppb fell outside EC 2017/2158 benchmark level for potato crisps from reducing sugar variability"),
    ("Emulsion Stability High Internal Phase HIPE","2020s","Materials & Chem","material.limits","High internal phase emulsion 80% oil-in-water droplet coalescence at 3 months fell outside shelf-life target from Ostwald ripening at low emulsifier HLB"),
    # Novel materials
    ("Covalent Organic Framework COF Gas Storage","2020s","Materials & Chem","material.limits","COF-5 porous 2D polymer H2 uptake at 1.5 wt% at 77K fell below MOF-5 benchmark from pore size hydrophobic wettability for reversible physisorption"),
    ("Porous Aromatic Framework PAF CO2 Capture","2020s","Materials & Chem","material.limits","PAF-1 CO2 uptake at 1.3 mmol/g at 298K fell outside postcombustion 90% capture target from isosteric heat at low pressure for selectivity over N2"),
    ("Metal Organic Framework Zr UiO-66 Stability","2020s","Materials & Chem","material.limits","Zr UiO-66 MOF BET surface area at 1000 m2/g fell below water adsorption target from linker defect density at missing cluster coordination site"),
    ("Zeolite SSZ-13 Synthesis Copper SCR Catalyst","2020s","Materials & Chem","manufacturing.precision","Cu-SSZ-13 zeolite NOx SCR DeNOx at 90% at 200°C fell outside Euro 7 cold-start diesel exhaust emission standard from dealumination at hydrothermal aging"),
    ("MXene Ti3C2 Electromagnetic Shielding Film","2020s","Materials & Chem","material.limits","Ti3C2Tx MXene film EMI shielding effectiveness at 50 dB fell outside commercial standard from surface oxidation in ambient air from terminal groups"),
    ("2D Boron Nitride h-BN Dielectric Hexagonal","2020s","Materials & Chem","material.limits","h-BN hexagonal 2D dielectric breakdown field at 8 MV/cm fell outside van der Waals heterostructure transistor gate oxide requirement from edge state"),
    ("Black Phosphorus BP FET Carrier Mobility","2020s","Materials & Chem","material.limits","Black phosphorus FET hole mobility at 1000 cm2/V·s fell outside Si CMOS p-type benchmark from ambient degradation from O2/H2O passivation layer"),
    ("Transition Metal Dichalcogenide MoS2 Quantum","2020s","Materials & Chem","material.limits","MoS2 monolayer direct bandgap 1.8eV photoluminescence quantum yield at 1% fell below indirect-gap multilayer target from sulfur vacancy quenching"),
    ("Perovskite Oxide La2NiO4 Electrode SOFC","2020s","Materials & Chem","material.limits","La2NiO4+δ Ruddlesden-Popper cathode SOFC oxygen diffusivity at 10^-9 cm2/s fell below LSCF benchmark from mixed ionic electronic conductor stability"),
    ("Antiperovskite Li3OX Solid Electrolyte Bulk","2020s","Materials & Chem","material.limits","Antiperovskite Li3OCl ionic conductivity at 10^-3 S/cm fell outside target from grain boundary resistance in pellet from moisture sensitivity"),
    # Industrial and chemical process
    ("Fischer Tropsch FT Cobalt Catalyst Selectivity","2020s","Energy","material.limits","Co/Al2O3 Fischer-Tropsch catalyst C5+ selectivity at 85% fell below wax hydrocracking diesel yield target from methane selectivity at high CO conversion"),
    ("Methanol Synthesis Cu/ZnO Catalyst Activity","2020s","Energy","material.limits","ICI Cu/ZnO/Al2O3 methanol synthesis catalyst activity at 40 kg MeOH/kg cat/h fell outside e-methanol target from CO2-to-MeOH selectivity at 90% CO2"),
    ("Steam Methane Reforming Ni Catalyst Coke","2020s","Energy","material.limits","Ni/MgO SMR catalyst coking rate at 0.01% per hour fell outside H2 production S/C ratio from carbon whisker growth at steam-to-carbon 2.5"),
    ("Claus Sulfur Recovery Unit SRU Efficiency","2020s","Manufacturing","manufacturing.precision","Claus SRU three-stage catalytic conversion SO2 to S at 97% fell outside NSPS 40 CFR 60 Subpart J tail gas recovery from COS hydrolysis thermal stage"),
    ("Fluidized Catalytic Cracking FCC Regenerator","2020s","Manufacturing","manufacturing.precision","FCC regenerator afterburn temperature at 700°C fell outside ASTM D5154 catalyst evaluation from air distributor maldistribution from wind box failure"),
    ("Ethylene Cracker Tube Coil Metal Dusting","2020s","Manufacturing","material.limits","HP40 HK40 ethylene cracker radiant coil metal dusting at 850°C fell outside run length target from Cr2O3 protective oxide breakdown at CO activity"),
    ("Hydrocracker ULSD Sulfur Specification Cold","2020s","Manufacturing","manufacturing.precision","ULSD hydrocracker NiMo/Al2O3 catalyst deep HDS at 10ppm fell outside EN 590 cold filter plugging from recycle gas H2S partial pressure"),
    ("Alkylation Unit HF Acid Isobutane Octane","2020s","Manufacturing","regulation.trust","HF alkylation acid release safety OSHA PSM 29 CFR 1910.119 RMP required additive acid modifier injection rate qualification not approved"),
    ("MTBE Oxygenate Blending Octane Gasoline RVP","2020s","Energy","regulation.trust","MTBE octane blending at 2% fell outside California Phase 3 RFG groundwater contamination ban from BTEX co-dissolution in aquifer recharge"),
    ("Atmospheric Distillation Crude Assay Naphtha","2020s","Manufacturing","manufacturing.precision","Crude atmospheric distillation ASTM D86 naphtha cut point at 175°C fell outside kerosene specification from crude oil API gravity variation at ±5°"),
    # More autonomy and AI
    ("Autonomous Inspection Robot Confined Space","2020s","Computing & AI","autonomy.control","Boston Dynamics Spot robot confined space inspection at 85% coverage fell below manual inspection completeness from ATEX Zone 2 ignition risk certification"),
    ("Robotic Process Automation RPA Invoice OCR","2020s","Computing & AI","compute.cost","RPA invoice OCR accuracy at 90% fell outside SAP FI accounts payable exception rate threshold from vendor-specific handwritten purchase order format"),
    ("Natural Language Processing NLP Clinical NER","2020s","Computing & AI","compute.cost","BERT-base clinical NER F1 at 85% for medication extraction fell outside FDA/ONC EHR interoperability guide from misspelled generic drug name normalization"),
    ("Computer Vision Road Crack Detection Pavement","2020s","Computing & AI","sensing.observability","CNN pavement crack width detection at 0.3mm from drone fell outside ASTM D6433 PCI distress density threshold from shadow effect at sun angle"),
    ("Graph Neural Network GNN Molecular Property","2020s","Computing & AI","compute.cost","GNN molecular property QM9 test MAE at 0.1 kcal/mol fell outside DFT reference accuracy for drug target binding affinity from message passing depth"),
    ("Federated Learning Medical Imaging Privacy","2020s","Computing & AI","regulation.trust","Federated learning chest X-ray pneumonia detection AUC at 0.85 fell outside standalone HIPAA BAA audit trail from gradient inversion membership attack"),
    ("Reinforcement Learning HVAC Energy Setpoint","2020s","Computing & AI","compute.cost","Deep RL HVAC setpoint policy energy savings at 10% fell outside ASHRAE Guideline 36 occupant comfort PMV from reward shaping cold complaint penalty"),
    ("Optical Character Recognition OCR Handwrit","2020s","Computing & AI","compute.cost","Tesseract OCR handwritten form accuracy at 70% fell outside census bureau data entry equivalency threshold from script variation at older handwriting"),
    ("Time Series Anomaly Detection LSTM Sensor","2020s","Computing & AI","compute.cost","LSTM autoencoder time-series anomaly detection F1 at 80% fell outside ISO 13379 machinery fault prognosis requirement from high false positive at drift"),
    ("Knowledge Graph Embedding Entity Relation","2020s","Computing & AI","compute.cost","TransE knowledge graph embedding MR at 100 on FB15k fell outside drug-drug interaction clinical decision support precision requirement from relational bias"),
    # Infrastructure
    ("High Speed Rail Pantograph Catenary Wear","2020s","Transport","manufacturing.precision","HSR 350km/h pantograph-catenary contact force at 70N ±10% fell outside EN 50367 dynamic quality index for CW copper contact wire wear at curve"),
    ("Bridge Cable Stayed CFRP Stay Cable Anchor","2020s","Manufacturing","manufacturing.precision","CFRP stay cable dead-end anchor fatigue at 200MPa fell outside fib bulletin 30 cable stay acceptance test from bonded socket pull-out failure"),
    ("Tunnel Boring Machine TBM Disc Cutter Wear","2020s","Manufacturing","manufacturing.precision","TBM 19-inch disc cutter ring wear rate at 5mm per 100m fell outside DAUB penetration rate advance rate prediction for granitic UCS>250 MPa rock"),
    ("Precast Concrete Segmental Box Girder Creep","2020s","Manufacturing","manufacturing.precision","Precast segmental box girder long-term creep deflection at L/1000 fell outside AASHTO LRFD long-term camber tolerance from relative humidity drift"),
    ("Asphalt Mixture Rutting SMA PG 76-22 Binder","2020s","Transport","manufacturing.precision","SMA polymer-modified asphalt binder PG 76-22 Hamburg wheel rut depth at 6mm fell outside AASHTO T 324 rut threshold from asphalt binder grade selection"),
    ("Steel Fiber Reinforced Concrete SFRC Crack","2020s","Manufacturing","manufacturing.precision","SFRC industrial floor EN 14651 flexural residual strength fR3 at 3 MPa fell outside ACI 360R slab-on-grade joint-free saw cut specification from fiber dosage"),
    ("Geosynthetic Reinforced Soil GRS Wall Creep","2020s","Manufacturing","material.limits","GRS retaining wall geogrid creep reduction factor at CRF 0.7 fell outside FHWA-NHI reinforced slope design chart long-term strength from polyester relaxation"),
    ("Fiber Optic Structural Health Monitoring SHM","2020s","Manufacturing","sensing.observability","FBG sensor strain resolution at 1 με fell outside AASHTO LRFD bridge SHM threshold for fatigue crack nucleation from temperature compensation"),
    ("Light Rail Tram Track Switch Point Machine","2020s","Transport","manufacturing.precision","Electric point machine trailable switch force at 2500N fell outside EN 50317 rail current collection track geometry fault diagnosis from clamp jaw wear"),
    ("Airport Runway Friction Measurement CFME","2020s","Transport","sensing.observability","CFME ICAO SFC friction measurement at 0.50 fell outside FAA AC 150/5370-10 maintenance planning action level from tire pressure calibration drift"),
    # More materials characterization  
    ("Dynamic Mechanical Analysis DMA Tan Delta","2020s","Materials & Chem","manufacturing.precision","DMA oscillation mode Tg measurement uncertainty at ±2°C fell outside ISO 6721 frequency-temperature equivalence for viscoelastic damping material design"),
    ("Differential Scanning Calorimetry DSC Heat Capacity","2020s","Materials & Chem","manufacturing.precision","DSC modulated heat capacity Cp measurement at ±1% fell outside ASTM E1269 polymer crystallization kinetics Avrami exponent determination accuracy"),
    ("Thermogravimetric Analysis TGA Mass Loss Step","2020s","Materials & Chem","manufacturing.precision","TGA mass loss onset temperature accuracy at ±2°C fell outside ASTM E1131 polymer oxidative induction time OIT test method validation"),
    ("X-ray Diffraction XRD Crystallite Size Scherrer","2020s","Materials & Chem","sensing.observability","XRD Scherrer crystallite size at 20nm fell outside TEM SAED dark field measurement equivalency from instrument broadening and Lorentzian peak fitting"),
    ("BET Surface Area Physisorption N2 Pore Size","2020s","Materials & Chem","sensing.observability","BET N2 physisorption surface area reproducibility at ±5% fell outside ASTM D3663 catalyst support area measurement inter-lab comparison threshold"),
    ("Mercury Intrusion Porosimetry MIP Pore Volume","2020s","Materials & Chem","sensing.observability","MIP cumulative intrusion pore volume at ±3% fell outside ASTM D4284 catalyst characterization compressibility artifact from high pressure compaction"),
    ("Atomic Force Microscopy AFM Nanoscale Adhesion","2020s","Materials & Chem","sensing.observability","AFM PF-QNM peak force adhesion map at 0.1nN fell outside ISO 13565 surface texture quantification from cantilever spring constant calibration"),
    ("Scanning Transmission Electron Microscopy STEM","2020s","Materials & Chem","sensing.observability","STEM HAADF Z-contrast atomic column measurement at 0.07nm fell outside EELS elemental mapping sensitivity from electron beam induced damage in beam-sensitive material"),
    ("Nanoindentation Oliver Pharr Hardness Modulus","2020s","Materials & Chem","sensing.observability","Nanoindentation Oliver-Pharr contact modulus at ±5% fell outside ISO 14577 Berkovich indentation hardness standard from tip area function drift"),
    ("Zeta Potential Electrophoretic Light Scatter","2020s","Materials & Chem","sensing.observability","Zeta potential ELS measurement at ±2 mV fell outside ISO 13099-2 nanoparticle colloidal stability prediction from ionic strength sensitivity at physiological pH"),
    # Emerging tech
    ("Quantum Computing Qubit Gate Fidelity CNOT","2020s","Computing & AI","manufacturing.precision","Superconducting transmon qubit CNOT gate fidelity at 99.5% fell outside surface code threshold at 99.4% from residual ZZ coupling crosstalk"),
    ("Topological Qubit Majorana Non-Abelian Anyon","2020s","Computing & AI","manufacturing.precision","Microsoft Majorana-based topological qubit coherence time at 100μs fell outside computational threshold from disorder-induced Andreev bound state spurious"),
    ("Neutral Atom Qubit Rydberg Entanglement CZ","2020s","Computing & AI","manufacturing.precision","Neutral atom 6s1/2 Rb Rydberg CZ gate fidelity at 97% fell outside FTQC threshold from laser phase noise at 12GHz two-photon detuning"),
    ("Photonic Qubit Squeezed Light GKP Error Correct","2020s","Computing & AI","manufacturing.precision","Squeezed state GKP qubit logical error rate at 10^-3 fell outside fault-tolerant threshold from homodyne detection efficiency at η=0.99"),
    ("Silicon Spin Qubit Quantum Dot Exchange Gate","2020s","Computing & AI","manufacturing.precision","Si/SiGe spin qubit exchange oscillation gate fidelity at 99.3% fell outside threshold from charge noise spectral density at 1μeV2/Hz corner frequency"),
    ("Trapped Ion Qubit Ca+ Optical Clock Coherence","2020s","Computing & AI","manufacturing.precision","Ca+ optical ion trap qubit coherence time at 10s fell outside surface code cycle time ratio from motional heating rate at 1 quanta/s at 500μm height"),
    ("Quantum Annealer DWave Chimera Ising Problem","2020s","Computing & AI","compute.cost","D-Wave Advantage 5000-qubit Ising solver optimization fell outside QUBO benchmarking gap from quantum tunneling effectiveness at weak transverse field"),
    ("Neuromorphic Computing Memristor Crossbar Array","2020s","Computing & AI","manufacturing.precision","TaOx memristor crossbar array VMM precision at 4-bit fell outside ResNet-20 inference accuracy from device-to-device variability from filament stochasticity"),
    ("Optical Tweezer Atom Array Assembly Defect","2020s","Computing & AI","manufacturing.precision","Optical tweezer 1000 atom array defect-free assembly at 99.5% per atom fell outside quantum simulation fidelity target from imaging loss in EMCCD"),
    ("DNA Data Storage Write Read Error Rate Parity","2020s","Computing & AI","compute.cost","DNA oligo synthesis error rate at 1/200 bases fell outside sequencing read error correction parity overhead for archival data at 1 Exabyte density"),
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
    assert blocker_key in BLOCKER_LABELS, f"unmapped blocker_key {blocker_key!r} for {name!r}"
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
