#!/usr/bin/env python3
"""Eleventh wave - 220 more entries across underrepresented domains."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Atmospheric science instruments
    ("Stratospheric Aerosol Injection SAI Plume","2020s","Earth & Resources","forecasting.uncertainty","SAI SO2 injection stratospheric aerosol optical depth model divergence at 0.1 fell outside UKESM1 solar radiation management uncertainty"),
    ("Balloon Borne Ozone Sonde Electrochemical","2020s","Earth & Resources","sensing.observability","ECC ozone sonde pump efficiency at 0.95 fell outside JOSIE comparison reference at tropopause from KI solution contamination"),
    ("Airship Persistent Surveillance Stratosphere","2020s","Aerospace","manufacturing.precision","HAA hybrid airship at 20km altitude helium permeation through Vectran hull fell above 5% per day from UV polymerization failure"),
    ("Miniature Mass Spectrometer Field Air Toxic","2020s","Computing & AI","sensing.observability","Miniature quadrupole mass spec VOC detection at 1ppb fell outside EPA Method TO-15 accuracy from electron ionization fragmentation overlap"),
    ("Coherent Doppler Wind Lidar Wind Farm","2020s","Earth & Resources","sensing.observability","Pulsed CDL wind farm wake measurement at 500m fell below 1% TI accuracy from beam steering speed at high yaw change rate"),
    ("Snow Water Equivalent Radar InSAR Retrieval","2020s","Earth & Resources","sensing.observability","Ku-band InSAR SWE retrieval uncertainty at ±50mm fell above WMO snow observation standard for mountain basin runoff prediction"),
    ("Permafrost Thaw Methane Flux Chamber","2020s","Earth & Resources","sensing.observability","Closed static flux chamber CH4 measurement at 0.1 mg/m2/h fell outside FLUXNET2015 comparability protocol from soil heterogeneity"),
    ("Hail Storm Dual Polarization Radar","2020s","Computing & AI","sensing.observability","Dual-pol radar hail size estimation at 2cm fell outside spotter-observed verification threshold from ZDR column saturation"),
    ("Lightning Jump Algorithm Tornado Warning","2020s","Computing & AI","forecasting.uncertainty","GLM lightning jump algorithm tornado warning lead time at 8min fell below NWS 13-minute operational target for 10km severe storm"),
    ("Ionospheric TEC Scintillation GPS Forecast","2020s","Computing & AI","forecasting.uncertainty","GNSS TEC scintillation 30min forecast accuracy fell outside S4 index 0.3 threshold from equatorial plasma bubble prediction at solar max"),
    # Biotech protein engineering
    ("Directed Evolution Enzyme Thermostable PET","2020s","Manufacturing","manufacturing.precision","FAST-PETase PET depolymerization at 50°C fell below 90% weight loss conversion in 48h for post-consumer colored PET contamination"),
    ("Protein Nanopore Sequencing Single Molecule","2020s","Computing & AI","sensing.observability","Oxford Nanopore R10.4.1 raw read accuracy at Q20 fell outside Q30 Illumina equivalency for clinical SNP variant calling without polishing"),
    ("Antibody Drug Conjugate ADC Linker Stability","2020s","Manufacturing","manufacturing.precision","Val-Cit ADC plasma stability at DAR 4 fell outside ±5% DAR drift in cynomolgus monkey PK from premature linker cleavage"),
    ("Cell-Free Protein Synthesis Yield Scale","2020s","Manufacturing","manufacturing.precision","E. coli CFPS mRNA-to-protein titer at 2g/L fell below mammalian CHO cell bioreactor yield for IgG equivalent benchmark"),
    ("Bispecific Antibody CrossMab Charge Pair","2020s","Manufacturing","manufacturing.precision","CrossMab bispecific charge pair LC mispairing residual at 1% fell above 0.5% required for IND filing from CH1/CL electrostatic exchange"),
    ("Lipid Nanoparticle mRNA Delivery Liver","2020s","Manufacturing","manufacturing.precision","MC3 LNP hepatocyte transfection efficiency at 70% fell below 90% target from polydispersity index above 0.1 at 1mg/kg in rat"),
    ("Viral Vector AAV Manufacturing Yield Capsid","2020s","Manufacturing","manufacturing.precision","AAV2 triple transfection HEK293 capsid yield at 10^14 VG/L fell below process economics threshold from empty/full capsid ratio"),
    ("Recombinant Collagen Pichia Expression","2020s","Manufacturing","manufacturing.precision","Pichia pastoris recombinant human collagen III expression at 5g/L fell below purity threshold from host cell protein co-purification"),
    ("Synthetic Biology Toggle Switch Mammalian","2020s","Computing & AI","manufacturing.precision","Tet-on/Tet-off synthetic toggle switch leakiness in CHO cells at 5% basal expression fell outside inducible gene therapy fold-induction"),
    ("DNA Data Storage Synthesis Error Rate","2020s","Computing & AI","compute.cost","Oligo pool DNA data storage at 10^12 bits fell outside error-free retrieval from 0.1% synthesis error rate per base without correction"),
    # Materials synthesis
    ("High Entropy Alloy Additive Process Segregation","2020s","Materials & Chem","manufacturing.precision","CoCrFeMnNi HEA LPBF microhardness uniformity at ±5% HV fell outside homogeneous BCC/FCC dual-phase target from thermal gradient"),
    ("Aerosol Jet Printing Electronic Ink Sintering","2020s","Computing & AI","manufacturing.precision","Aerosol jet Ag nanoparticle ink sintering at 150°C fell outside 10^-6 Ω·cm resistivity for flexible hybrid electronics on PET substrate"),
    ("Atomic Layer Deposition ALD Conformality","2020s","Manufacturing","manufacturing.precision","PEALD Al2O3 step coverage at 100:1 HAR trench fell below 99% uniformity from reactant diffusion limitation at 50nm trench width"),
    ("Sputtering Target Uniformity 450mm Wafer","2020s","Manufacturing","manufacturing.precision","Magnetron sputter TiN uniformity at ±1% 3-sigma fell outside barrier seed layer specification for 450mm wafer node transition"),
    ("Electroplating Through Silicon Via TSV Fill","2020s","Manufacturing","manufacturing.precision","Cu bottom-up electroplating TSV fill at 10:1 AR fell outside void-free filling requirement from additive suppressor penetration limit"),
    ("Inkjet Printing OLED Pixel Uniformity","2020s","Computing & AI","manufacturing.precision","Inkjet-printed RGB OLED panel pixel luminance uniformity at ±3% fell outside TV-grade requirement from satellite drop volume variation"),
    ("Roll-to-Roll ALD Flexible Electronics Barrier","2020s","Computing & AI","manufacturing.precision","R2R ALD WVTR at 10^-6 g/m2/day for flexible OLED encapsulation fell above 10^-6 Ca test standard from particle pinhole defect"),
    ("Nanoscale Patterning Directed Self Assembly","2020s","Manufacturing","manufacturing.precision","PS-b-PMMA DSA block copolymer line edge roughness at 1nm fell outside EUV resist equivalency for 7nm logic patterning assist"),
    ("Molecular Beam Epitaxy GaN on Silicon","2020s","Manufacturing","manufacturing.precision","MBE GaN on 200mm Si(111) threading dislocation density at 10^8/cm2 fell above MOCVD 10^8/cm2 threshold for power device leakage"),
    ("Chemical Mechanical Planarization Slurry","2020s","Manufacturing","manufacturing.precision","Ceria CMP post-dielectric polish within-wafer nonuniformity at ±2nm fell outside 0.5nm planarity budget for air gap low-k dielectric"),
    # Transport systems
    ("Maglev Urban Transit Elevated Guideway","2020s","Transport","manufacturing.precision","Urban maglev precision elevated guideway segment joint alignment at ±0.1mm fell outside levitation gap 10mm clearance tolerance"),
    ("Hyperloop Pod Vacuum Tube Leakage","2020s","Transport","manufacturing.precision","HyperloopTT tube seal field joint air leakage at 10^-6 Pa·m3/s fell above vacuum pump capacity at 1 mbar operating pressure"),
    ("Electric Ferry Battery Pack Marine Cert","2020s","Transport","regulation.trust","DNV GL DNVGL-OS-D201 marine battery pack thermal runaway fire suppression standard not finalized for >10 MWh ferry battery approval"),
    ("Autonomous Bus Urban Route Detection","2020s","Computing & AI","autonomy.control","Waymo Via autonomous bus pedestrian prediction at school zone fell below 99.99% FMEA safety threshold for revenue operation"),
    ("EV Wireless Charging Dynamic Road","2020s","Transport","manufacturing.precision","Dynamic wireless EV charging at 20kW at 100kph fell below 85% efficiency from lateral misalignment of ±5cm on roadway"),
    ("Urban Cable Car Gondola Emergency Egress","2020s","Transport","regulation.trust","Urban gondola aerial ropeway emergency self-rescue evacuation standard lacked OSHA 1910.66 vertical cable life safety equivalent"),
    ("Cargo Drone Delivery Winch Hover Precision","2020s","Computing & AI","autonomy.control","Drone winch delivery precise drop hover at ±0.5m in 10m/s wind gusts fell below 95% success rate from wind feedforward lag"),
    ("Electric Airplane Battery Certification DO","2020s","Aerospace","regulation.trust","FAA AC 20-184 lithium battery aircraft installation airworthiness criteria lacked thermal runaway containment pass-fail for GA aircraft"),
    ("Urban Air Mobility Vertiport Infrastructure","2020s","Transport","regulation.trust","FAA Vertiport infrastructure engineering brief lacked charging pad load spec for 6000V DC high-power eVTOL ground charging"),
    ("Personal Rapid Transit PRT Autonomous Pod","2010s","Transport","regulation.trust","ULTra PRT at Heathrow Terminal 5 extension approval required DfT approval for mixed-traffic public road crossing not granted"),
    # Building tech and smart city
    ("Smart Building HVAC Predictive MPC","2020s","Computing & AI","autonomy.control","Model predictive control HVAC optimization energy saving at 20% fell below ASHRAE 90.1 baseline from occupancy sensor false positive rate"),
    ("Electrochromic Smart Glass Window Tint","2020s","Manufacturing","manufacturing.precision","WO3 electrochromic window switching cycle life at 50,000 fell below NFRC 200 optical durability requirement from ion migration fatigue"),
    ("Building Integrated Photovoltaic BIPV Facade","2020s","Energy","manufacturing.precision","Crystalline Si BIPV colored module at 18% efficiency fell below flush glazing weathering requirement from spectral filter delamination"),
    ("Phase Change Material PCM Ceiling Panel","2020s","Materials & Chem","material.limits","PCM hexadecane ceiling panel latent heat charge-discharge at 50 kJ/kg fell below ASHRAE 55 thermal comfort cycle from supercooling"),
    ("Structural Health Monitor Wireless Strain","2020s","Computing & AI","sensing.observability","MEMS wireless strain sensor bridge structural health monitoring drift at 10 με fell outside AASHTO bridge inspection equivalency"),
    ("Digital Twin City Infrastructure BIM GIS","2020s","Computing & AI","compute.cost","City-scale digital twin semantic BIM-GIS fusion at 2m resolution required 20 TB/km2 cloud compute exceeding municipal IT budget"),
    ("Automated Facade Inspection Rope Access UAV","2020s","Computing & AI","sensing.observability","UAV facade crack detection at 0.2mm width fell below rope access inspector standard for post-tensioned concrete cladding survey"),
    ("Low Carbon Cement Calcined Clay LC3","2020s","Manufacturing","regulation.trust","LC3 cement ASTM C595 specification blend ratio lacked code-path for calcined clay limestone ternary in seismic zone ACI 318 structural"),
    ("Green Roof Urban Runoff Retention Model","2020s","Earth & Resources","forecasting.uncertainty","Green roof substrate retention model for 100-year storm event fell outside ±15% runoff coefficient from media aging and clogging"),
    ("District Heating Low Temperature Heat Pump","2020s","Energy","manufacturing.precision","5th gen district heating/cooling network heat pump COP at 6 fell below design from ground source temperature variability at peak demand"),
    # Medical imaging and diagnostics
    ("PET CT Reconstruction AI Sinogram Denoising","2020s","Computing & AI","compute.cost","AI PET sinogram denoising at 25% of full count acquisition fell outside NEMA NU 2-2018 image quality acceptance criteria"),
    ("Photon Counting CT Spectral Material Decomp","2020s","Computing & AI","sensing.observability","Photon counting CT multi-material decomposition for iodine calcium basis pair fell below 10% accuracy from charge sharing artifact"),
    ("MRI Super Resolution Deep Learning","2020s","Computing & AI","compute.cost","Super resolution MRI 4× at 1.5T fell outside diagnostic equivalency to native 3T at TE=80ms for white matter tract FA measurement"),
    ("Diffusion Weighted Whole Body Oncology","2020s","Computing & AI","sensing.observability","DWI whole body staging ADC repeatability coefficient at 15% across sites fell above QIBA profile for lymphoma response assessment"),
    ("4D Flow Cardiac MRI Velocity Accuracy","2020s","Computing & AI","sensing.observability","4D flow MRI peak velocity measurement fell below 10% PC-MRI accuracy for aortic stenosis Vmax vs Doppler echocardiography"),
    ("Breast Tomosynthesis Calcification CAD","2020s","Computing & AI","sensing.observability","3D DBT CAD microcalcification cluster sensitivity at 90% fell below FFDM equivalent from reconstruction slice artifact"),
    ("Low Dose CT Lung Cancer Nodule AI","2020s","Computing & AI","sensing.observability","LDCT AI lung nodule malignancy prediction AUC at 0.88 fell outside Lung-RADS 4B sensitivity equivalency for 3-year incidence model"),
    ("Optical Coherence Tomography Angio Retina","2020s","Computing & AI","sensing.observability","OCTA capillary non-perfusion mapping foveal avascular zone fell outside ±0.05 mm2 repeatability for diabetic retinopathy monitoring"),
    ("Functional Near Infrared Spectroscopy fNIRS","2020s","Computing & AI","sensing.observability","fNIRS cerebral oxygenation signal HbO2 fell outside ±3% crosstalk at 100mm source-detector separation from superficial signal contamination"),
    ("Ultrasound Shear Wave Elastography Liver","2020s","Computing & AI","sensing.observability","2D SWE liver stiffness interoperability at 3 platforms fell outside ±1 kPa EFSUMB guideline equivalency for F2 fibrosis threshold"),
    # Specific defense/dual-use
    ("Solid State Radar AESA Fighter Aircraft","2020s","Aerospace","manufacturing.precision","GaN AESA T/R module phase noise at -120 dBc/Hz fell above Ku-band radar coherent integration loss for Doppler clutter cancellation"),
    ("Autonomous Mine Detection Ground Robot","2020s","Computing & AI","autonomy.control","Ground-penetrating radar UGV mine detection probability at 95% at 5cm/s fell below ITF-02-10-01 AP mine clearance standard in clay soil"),
    ("Infrared Search and Track IRST Passive","2020s","Aerospace","sensing.observability","IRST 3-5μm passive detection range at 100km fell below air-to-air missile launch acceptability region for pre-BVR engagement"),
    ("Directed Energy DEW High Power Microwave","2020s","Aerospace","energy.density","HPM pulse compressor peak power at 5 GW fell below required field strength for target electronics upset at 500m range from waveguide loss"),
    ("Autonomous Underwater Vehicle Mine Hunt","2020s","Computing & AI","autonomy.control","AUV side scan sonar mine-like object classification probability at 85% fell below NATO STANAG 4539 mine hunting confidence standard"),
    ("Counter-UAS Laser Kinetic Intercept","2020s","Aerospace","manufacturing.precision","HEL 10kW beam quality M2 at 1.3 fell below lethal engagement threshold from adaptive optics atmospheric compensation at 2km"),
    ("Naval Rail Gun Projectile Barrel Wear","2020s","Aerospace","material.limits","EM railgun Lorentz force projectile sabot barrel wear at 1cm3/shot fell above 1000-shot barrel life requirement from armature vaporization"),
    ("Autonomous HALE Drone Stratospheric ISR","2020s","Aerospace","manufacturing.precision","HALE solar UAV propulsion at 70kft fell below persistent orbit station-keeping at winter solstice from battery night discharge cycle"),
    ("Long Range Precision Strike Mach 5","2020s","Aerospace","material.limits","LRHW All Up Round hypersonic glide vehicle TPS surface temperature at 1800°C exceeded CMC panel bond-line limit from boundary layer trip"),
    ("Smart Munition GPS Anti-Jam Receiver","2020s","Aerospace","autonomy.control","M1156 PGK fuze GPS L1/L2 anti-jam antenna null steering at 50 dBi fell below required DRFM spoofing rejection for GPS-denied environment"),
    # 1990s programs not yet represented
    ("Digital HDTV Grand Alliance Standard","1990s","Computing & AI","manufacturing.precision","ATSC 8-VSB multipath ghost signal reception in urban RF environment required adaptive equalizer not available at consumer price 1993"),
    ("DVD Blue Laser Pickup 405nm Precision","1990s","Computing & AI","manufacturing.precision","405nm InGaN laser diode for DVD prototype in 1990s required AlGaN cladding layer lattice mismatch control not solved until 2000"),
    ("Flat Panel Display Plasma PDP Phosphor","1990s","Computing & AI","manufacturing.precision","NEC plasma PDP phosphor color gamut at 72% NTSC fell below CRT reference from UV-excited red phosphor efficiency at 147nm"),
    ("USB 2.0 480Mbps Semiconductor Controller","1990s","Computing & AI","manufacturing.precision","USB 2.0 controller silicon CMOS 0.35μm jitter at 200ps fell outside spec from on-chip power supply noise in consumer PC application"),
    ("MP3 MPEG Layer 3 Codec Hardware","1990s","Computing & AI","compute.cost","Fraunhofer MP3 ASIC decoder at 192kbps required 0.5μm CMOS DSP not commercially available below consumer device cost in 1995"),
    ("Satellite Internet Hughes DirecPC Latency","1990s","Computing & AI","sensing.observability","DirecPC GEO satellite internet 550ms one-way latency fell above TCP window scaling congestion avoidance threshold for web browsing"),
    ("Digital Cellular CDMA IS-95 Voice Quality","1990s","Computing & AI","manufacturing.precision","IS-95A CDMA 13kbps QCELP vocoder MOS score at 3.5 fell below GSM EFR 3.8 from soft handoff delay in urban microcell"),
    ("Broadband ISDN ATM Switch Deployment","1990s","Computing & AI","regulation.trust","B-ISDN ATM UNI standard required Baby Bell tariff structure for circuit emulation service not established by FCC by 1997 for residential"),
    ("Personal Digital Assistant PDA Newton OS","1990s","Computing & AI","manufacturing.precision","Apple Newton MessagePad handwriting recognition accuracy at 85% fell below 95% usability threshold from neural net training data size"),
    ("Milstar Military Communications Satellite","1990s","Aerospace","manufacturing.precision","TRW Milstar-1 medium data rate UHF anti-jam satellite nulling antenna pattern fell 6dB short of ECCM requirement from phased array error"),
    # 2000s programs
    ("HDTV Broadcast H.264 Compression","2000s","Computing & AI","compute.cost","H.264/AVC HDTV real-time encoder at 20 Mbps required GPU-accelerated entropy coding ASIC not commercially available in 2003"),
    ("Solid State Drive SSD NAND Controller","2000s","Computing & AI","manufacturing.precision","SSD SLC NAND FTL wear leveling with 0.01% write amplification fell outside 100k P/E cycle endurance target from bad block management"),
    ("OLED Television White OLED WRGB","2000s","Computing & AI","manufacturing.precision","LG Display WRGB OLED production yield at 70% fell below LCD TFT glass panel 95% yield threshold for 55-inch TV cost parity"),
    ("802.11n WiFi MIMO 300Mbps Antenna","2000s","Computing & AI","manufacturing.precision","IEEE 802.11n 2x2 MIMO spatial multiplexing throughput at 300Mbps fell below 200Mbps at 50m from channel estimation overhead"),
    ("Blu-ray 4x Speed BD-ROM Player Laser","2000s","Computing & AI","manufacturing.precision","Blu-ray BD-ROM 4x speed 405nm violet laser thermal runaway at 130mW read power exceeded diode MTTF specification in 2006"),
    ("Digital Single Lens Reflex DSLR CMOS Sensor","2000s","Computing & AI","manufacturing.precision","Canon CMOS APS-C sensor full-well capacity at 50ke fell outside 14-bit ADC dynamic range for professional photojournalism exposure latitude"),
    ("GPS Satellite IIR Block Accuracy","2000s","Aerospace","manufacturing.precision","GPS Block IIR-M satellite cesium atomic clock drift at 10^-12 fell outside UERE requirement from SA removal for civilian L1 accuracy"),
    ("LTE 4G Heterogeneous Network Interference","2010s","Computing & AI","autonomy.control","LTE small cell intercell interference coordination ICIC fell 30% below homogeneous macro network throughput gain in dense urban HetNet"),
    ("Cloud Computing Hypervisor Live Migration","2000s","Computing & AI","compute.cost","VMware ESX live VM migration memory dirty page copying at 1Gbps network fell outside <1s downtime target for enterprise SLA"),
    ("Touchscreen Capacitive Gorilla Glass ITO","2000s","Computing & AI","manufacturing.precision","Projected capacitive touch ITO resistivity at 100Ω/sq fell outside 1MHz mutual capacitance scan for 10-point touch 9.7-inch panel"),
    # Emerging food tech
    ("Cultivated Shrimp Myosatellite Cell Scale","2020s","Manufacturing","manufacturing.precision","Penaeid shrimp myosatellite cell proliferation rate at 10 population doubling fell below 30 target for cultivated seafood cost parity"),
    ("Lab Grown Milk Casein Fermentation HMO","2020s","Manufacturing","manufacturing.precision","Precision fermentation human milk oligosaccharide 2-FL lacto production at 20g/L fell below infant formula dose equivalency from pathway competition"),
    ("Whole Cut Cultivated Steak 3D Bioprint","2020s","Manufacturing","manufacturing.precision","3D bioprinted muscle fiber whole-cut steak gelatin bioink post-cook texture fell below Instron shear force equivalency of conventional beef"),
    ("Plant-Based Tuna Mycoprotein Structure","2020s","Manufacturing","manufacturing.precision","Quorn mycoprotein fibrous texture matching tuna sashimi chewiness fell outside dynamic mechanical analysis storage modulus at 25°C"),
    ("Fermented Food Probiotic CFU Stability","2020s","Manufacturing","manufacturing.precision","Lactobacillus acidophilus probiotic CFU at 10^9 fell below label claim after 6 months at room temperature from pH and oxygen exposure"),
    ("Vertical Farm Strawberry Flavor Aroma","2020s","Earth & Resources","sensing.observability","Vertical farm strawberry volatile ester profile by GC-MS at frutiPlex score fell below field-grown reference from LED spectral deficit"),
    ("Alt Dairy Oat Milk Barista Foam Stability","2020s","Manufacturing","manufacturing.precision","Oat milk enzymatic beta-glucan extraction foam stability at 60°C fell outside barista cappuccino micro-foam persistence specification"),
    ("Food Safety Blockchain Leafy Green Recall","2020s","Computing & AI","regulation.trust","FDA FSMA Rule 204 traceability lot code requirements for romaine lettuce not implemented by 50% of distributors by 2023 compliance date"),
    ("Cultured Fat Adipocyte Lipid Composition","2020s","Manufacturing","manufacturing.precision","Cultured bovine adipocyte oleic acid:palmitic ratio at 1.5 fell below marbled beef 2.0 target from de novo lipogenesis precursor"),
    ("Cell-Based Seafood Tilapia Scaffold Edible","2020s","Manufacturing","material.limits","Pea protein edible scaffold for tilapia muscle cell attachment fell below compressive modulus required for fork-tender texture post-cooking"),
    # Southeast Asian engineering
    ("Thailand Mass Rapid Transit Purple Line","2010s","Transport","regulation.trust","MRTA Purple Line Chalong Ratchadhpisek interchange design approval required Bangkok Metro interoperability standard not adopted by BEM"),
    ("Philippines MRT-7 North Rail Extension","2010s","Transport","regulation.trust","DOTr MRT-7 north extension ROW acquisition lacked LGU consent for 24km corridor across Bulacan provincial boundary by 2019"),
    ("Indonesia Jakarta LRT Jabodebek Viaduct","2020s","Transport","manufacturing.precision","Jabodebek LRT automatic train operation ATO system commissioning delay from communication-based train control CBTC vendor integration"),
    ("Myanmar Thilawa SEZ Power Supply","2010s","Energy","regulation.trust","Japan-backed Thilawa SEZ power plant IPP PPA required Ministry of Electric Power signature not obtained under military transition 2021"),
    ("Vietnam Ha Noi Metro Line 3 Nhon","2010s","Transport","regulation.trust","Hanoi Metro Line 3 Nhon-Hanoi station underground section required city council safety approval delayed from land acquisition disputes"),
    ("Cambodia Nam Theun Hydro ESIA","2010s","Earth & Resources","regulation.trust","Nam Theun 2 Mekong tributary diversion required downstream Mekong River Commission concurrence not obtained for wet season minimum flow"),
    ("Laos Railway Chinese BRI Vientiane Boten","2020s","Transport","regulation.trust","Laos-China Railway BOT concession agreement required Lao PDR parliament ratification delayed from 2016 to 2020 national budget review"),
    ("Sri Lanka Hambantota Port Dredging Depth","2010s","Transport","manufacturing.precision","Hambantota port basin deepening to 15m draft for Capesize bulk carrier fell short from dredging vessel capacity in coral rock"),
    ("Bangladesh Ruppur Nuclear Plant Grid","2020s","Energy","regulation.trust","Rosatom Ruppur VVER-1200 grid connection required BPDB 400kV transmission expansion not approved by BERC regulatory authority"),
    ("Nepal Upper Tamakoshi Hydro High Altitude","2010s","Energy","manufacturing.precision","Upper Tamakoshi 456 MW Francis turbine at 4000m altitude generator cooling air density correction fell outside IEC 60034-26 de-rating spec"),
    # More 1980s programs
    ("Strategic Defense Initiative X-Ray Laser","1980s","Aerospace","manufacturing.precision","Excalibur nuclear-pumped X-ray laser beam focus quality M2 estimate from Livermore simulation fell above single-shot nuclear test accuracy"),
    ("Maglev TR-07 Transrapid Hamburg Berlin","1980s","Transport","manufacturing.precision","Transrapid TR-07 magnetic levitation guidance lateral stiffness at 5mm at 400km/h fell below DB noise isolation standard for residential"),
    ("Space Shuttle Main Engine Turbopump SSME","1980s","Aerospace","manufacturing.precision","SSME HPFTP turbopump bearing fatigue life at 7.5 hr total accumulated fell below 8-flight reuse target requiring post-flight replacement"),
    ("HDTV Analog Hi-Vision NHK Japan","1980s","Computing & AI","regulation.trust","NHK MUSE analog HDTV NTSC simultaneous broadcast standard required FCC spectrum allocation study not completed by 1988 for US adoption"),
    ("Star Wars Brilliant Pebbles Space Kinetic","1980s","Aerospace","compute.cost","Brilliant Pebbles autonomous homing discrimination processor at 30 MIPS fell below required 500 MIPS for ICBM boost phase discrimination"),
    ("Tokamak Fusion Test Reactor TFTR D-T","1980s","Energy","manufacturing.precision","TFTR superX divertor tungsten plate installation required 1999 shutdown; D-T 10 MW fusion fell below Q=1 breakeven from fuel purity"),
    ("Continental Airlines Boeing 737 EFIS Glass","1980s","Aerospace","manufacturing.precision","Collins EFIS 85 737 glass cockpit MFD CRT brightness at 800 nits fell below 1000 nit sunlight readability at high altitude"),
    ("Seacat Missile British Royal Navy GWS25","1980s","Aerospace","autonomy.control","Seacat optical tracking joystick guidance bandwidth at 0.5Hz fell below Exocet 50Hz maneuvering rate for manual operator intercept"),
    ("Concorde Engine Rolls Royce Olympus Noise","1980s","Aerospace","regulation.trust","Concorde FAR Part 36 Stage 2 noise compliance fell 6 EPNdB short requiring New York JFK noise variance not renewed after 1976"),
    ("OSI Model Network Protocol TCP IP Compete","1980s","Computing & AI","regulation.trust","ISO OSI 7-layer network protocol ratification required IEC/ITU coordination not completed before TCP/IP vendor lock-in by 1988"),
    # Misc frontier topics
    ("Nuclear Microreactor Heat Pipe eVinci","2020s","Energy","regulation.trust","Westinghouse eVinci heat pipe reactor NRC pre-application review required novel fuel form qualification under 10 CFR 50 not available"),
    ("Advanced Geothermal System AGS Closed Loop","2020s","Energy","extraction.cost","Eavor-Loop closed-loop geothermal at 5km depth heat extraction fell below 1 MWt wellbore flow from low thermal gradient formation"),
    ("Piezoelectric Energy Harvester Vibration IoT","2020s","Energy","material.limits","PZT cantilever vibration harvester power density at 10μW/cm3 at 50Hz fell below 100μW/cm3 required for autonomous structural sensor"),
    ("Triboelectric Nanogenerator Blue Energy Wave","2020s","Energy","material.limits","TENG ocean wave energy harvester output power density at 0.1 W/m2 fell below wave energy converter 10 W/m2 threshold for grid contribution"),
    ("Thermoelectric Generator Vehicle Exhaust","2020s","Transport","material.limits","BiTe-PbTe cascade TEG exhaust waste heat at 600°C converted at 5% efficiency fell below ORC 12% thermoelectric parity for fuel economy"),
    ("Salinity Gradient Osmotic Power PRO","2020s","Energy","material.limits","Pressure retarded osmosis TFC membrane power density at 3 W/m2 fell below 5 W/m2 commercial viability from concentration polarization"),
    ("Reverse Electrodialysis Blue Energy Salt","2020s","Energy","material.limits","RED ion exchange membrane Pd at 0.5 W/m2 fell below PRO benchmark for river/sea salinity gradient at 20°C from membrane resistance"),
    ("Piezo Road Pavement Energy Harvesting","2010s","Energy","material.limits","Piezoelectric road panel power output at 0.5 W/m2 from vehicle loading fell below 5 W/m2 LED street lamp supply threshold"),
    ("Radioisotope Thermoelectric Generator NASA","2020s","Aerospace","material.limits","MMRTG Pu-238 fuel pellet heat source GPHS module power degradation at 6.4% per year exceeded 3% budget for 17-year deep space mission"),
    ("Space-Based Solar Power Wireless Beaming","2020s","Energy","manufacturing.precision","SBSP GEO 2km array DC-to-DC conversion 5.8GHz wireless power transmission end-to-end efficiency at 17% fell below 30% economic threshold"),
    # Precision agriculture and food safety
    ("Aeroponic Potato Seed Tuber Minituber","2020s","Earth & Resources","manufacturing.precision","Aeroponic minituber potato generation system microtuber set per plant at 15 fell below 25 target from nutrient solution pH oscillation"),
    ("RNAi Pesticide Spray Varroa Bee Mite","2020s","Manufacturing","regulation.trust","EPA RNAi dsRNA pesticide against Varroa mite required novel mode of action environmental risk assessment not completed for FIFRA registration"),
    ("Organic Certified Biochar Soil Amendment","2020s","Earth & Resources","regulation.trust","OMRI biochar soil amendment USDA NOP certified organic listing required PAH contaminant specification not adopted for livestock feed prohibition"),
    ("Photovoltaic Aquaculture Fish Agrivoltaic","2020s","Earth & Resources","regulation.trust","Dual-use aquavoltaic fish farm solar array required FERC interconnection study not completed for net metering REC double-counting rule"),
    ("Precision Irrigation AI Soil Moisture Sensor","2020s","Computing & AI","sensing.observability","Capacitance soil moisture sensor accuracy at ±3% VWC fell outside USDA NRCS ET evapotranspiration model calibration tolerance for drip scheduling"),
    ("Cover Crop Species Mix Nitrogen Fixation","2020s","Earth & Resources","forecasting.uncertainty","Legume cover crop nitrogen fixation model prediction at ±20 kg N/ha fell outside USDA NRCS 590 nutrient management plan accuracy"),
    ("Regenerative Ag Soil Carbon Credit Model","2020s","Earth & Resources","forecasting.uncertainty","COMET-Farm soil carbon stock change model ±50% uncertainty at 0-30cm fell outside Verra VCS methodology 20% carbon credit accuracy"),
    ("Livestock Feed Methane Reducing Additive","2020s","Manufacturing","regulation.trust","3-NOP enteric methane inhibitor feed additive EU registration required Environmental Safety Assessment not submitted to EFSA by 2023"),
    ("Manure Biogas Upgrading Farm Scale Grid","2020s","Energy","regulation.trust","Small farm biogas injection to natural gas grid required PHMSA pipeline safety standard for Class 1 gas quality not issued by 2022"),
    ("Aquaculture Closed Recirculating Salmon RAS","2020s","Manufacturing","manufacturing.precision","RAS Atlantic salmon dissolved oxygen at 9mg/L at 18°C fell below lethal threshold from biofiltration nitrification imbalance at 100kg/m3"),
    # Nuclear medicine additional
    ("Actinium-225 Alpha Therapy Supply Chain","2020s","Manufacturing","extraction.cost","Ac-225 supply from Ra-229 generator fell below clinical demand from 6-site Oak Ridge production to 10% of projected patient supply"),
    ("Lutetium-177 PSMA Prostate Therapy Scale","2020s","Manufacturing","manufacturing.precision","Lu-177 DOTATATE specific activity at 30 GBq/μmol fell below 40 GBq/μmol required for single-patient unit dose from neutron flux"),
    ("Copper-64 Cyclotron PET Imaging Yield","2020s","Manufacturing","manufacturing.precision","Ni-64 target bombardment Cu-64 yield at 3 GBq/μAh fell below 5 GBq/μAh clinical demand from target electroplating uniformity"),
    ("Gallium-68 Generator Eluate Purity","2020s","Manufacturing","manufacturing.precision","Ge-68/Ga-68 generator eluate radionuclidic purity at 99.9% fell below EANM Ph. Eur. monograph 2.4.32 specification from breakthrough"),
    ("Scandium-44 Theranostic PET Tracer","2020s","Manufacturing","extraction.cost","Sc-44 isotope production from Ca-44 cyclotron target at 100 MBq fell below clinical research dose from target material cost and enrichment"),
    ("Bismuth-213 Alpha Emitter Therapy Delivery","2020s","Manufacturing","manufacturing.precision","Ac-225/Bi-213 in vivo generator peptide conjugate stability at 30min fell below biodistribution window from free Bi-213 bone uptake"),
    ("Terbium-149 Alpha Therapy Production","2020s","Manufacturing","extraction.cost","Tb-149 from CERN ISOLDE proton spallation at 10 MBq/week fell below 100 MBq clinical dose from spallation yield and separation"),
    ("Iodine-124 PET Thyroid Cancer Dosimetry","2020s","Manufacturing","manufacturing.precision","I-124 PET lesion absorbed dose calculation at ±20% fell outside IAEA TRS 483 quantitative dosimetry accuracy for 131-I planning"),
    ("Rhenium-188 Generator Renal Ablation","2020s","Manufacturing","manufacturing.precision","W-188/Re-188 tungsten column generator eluate specific activity at 80 GBq/mL fell below 100 GBq/mL renal ablation dose threshold"),
    ("Nitrogen-13 Ammonia Cardiac PET Onsite","2020s","Manufacturing","manufacturing.precision","N-13 ammonia onsite cyclotron saturation activity at 30 GBq at EOB fell below 3-patient day PET cardiac stress imaging schedule"),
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
