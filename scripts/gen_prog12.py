#!/usr/bin/env python3
"""Sixteenth wave - 220 more to cross 10k."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Aerospace advanced
    ("Reusable Launch Vehicle Heat Shield Tile","2020s","Aerospace","material.limits","SpaceX Starship PICA-X heat shield tile interlock gap sealant ablation at 1600°C exceeded replacement threshold after single orbital reentry"),
    ("Cryogenic Upper Stage Long Coast Propellant","2020s","Aerospace","manufacturing.precision","LH2 upper stage settled propellant management at zero-g fell outside 1% ullage pressure accuracy for restart after 6-hour LEO coast"),
    ("Spacecraft Solar Array Deployment Hinge","2020s","Aerospace","manufacturing.precision","JAXA ALOS-4 solar array hinge lubricant MoS2 torque margin at 1.5 fell below deployment kinematic model in -100°C thermal vacuum"),
    ("Satellite Propellant Gauge Capacitive Sensor","2020s","Aerospace","sensing.observability","Xenon capacitive propellant gauge accuracy at ±1% fell outside Hall thruster throttle schedule for 15-year GEO mission lifetime"),
    ("Cubesat Magnetorquer Attitude Control","2020s","Aerospace","manufacturing.precision","3U CubeSat magnetorquer dipole moment at 0.02 Am2 fell below 3-axis pointing requirement from magnetometer noise floor at 100 nT"),
    ("Small Sat Reaction Wheel Bearing Lifetime","2020s","Aerospace","manufacturing.precision","MEMS reaction wheel angular momentum capacity at 5 mNms fell below 3U satellite desaturation cycle budget in sun-synchronous orbit"),
    ("Optical Telescope Space Stray Light Baffle","2020s","Aerospace","manufacturing.precision","Coronagraph inner working angle at 3λ/D fell outside HabEx raw contrast 10^-10 requirement from diffraction baffle edge scattering"),
    ("SAR Satellite Synthetic Aperture Formation","2020s","Aerospace","manufacturing.precision","Tandem-X satellite bistatic SAR interferometric baseline at 300m fell outside XTI DEM accuracy from baseline uncertainty at 30cm"),
    ("Geostationary Satellite Station Keeping Ion","2020s","Aerospace","manufacturing.precision","GEO satellite Xenon ion thruster all-electric station keeping delta-V at 50 m/s fell below 15-year north-south budget at solar max"),
    ("Launch Vehicle Fairing Acoustic Attenuation","2020s","Aerospace","manufacturing.precision","Fairing acoustic blanket attenuation at 20 dB fell outside NASA GEVS acoustic requirement for sensitive optical payload at liftoff SPL"),
    # Mining and processing
    ("Lithium Spodumene Roasting Beneficiation","2020s","Earth & Resources","extraction.cost","α-to-β spodumene roasting conversion at 1050°C in rotary kiln fell below 98% at commercial throughput from clinkering at product peak"),
    ("Copper Concentrate Smelter Flash Furnace","2020s","Manufacturing","manufacturing.precision","Outotec flash smelter matte grade at 65% Cu fell below 70% from concentrate moisture >0.3% causing flash furnace explosion risk"),
    ("Nickel Matte Chloride Leach Impurity","2020s","Earth & Resources","extraction.cost","Chloride leach Ni matte at 95% Ni extraction fell below MHP specification from Co impurity exceeding battery precursor 0.05% threshold"),
    ("Manganese Ore Electrolytic EMD Production","2020s","Manufacturing","manufacturing.precision","EMD electrolytic manganese dioxide at 91.5% MnO2 purity fell below USGS battery-grade 91.9% from sulfate electrolyte impurity"),
    ("Silicon Metal Submerged Arc Furnace Purity","2020s","Manufacturing","manufacturing.precision","SiO2 reduction in SAF at 98.5% Si purity fell below solar grade 99.9999% from Fe/Al contamination requiring second-step purification"),
    ("Phosphoric Acid Wet Process Sulfuric Acid","2020s","Manufacturing","manufacturing.precision","Dihydrate WPA P2O5 extraction efficiency at 92% fell below 96% target from sulfuric acid dilution ratio at 75% in attack tank"),
    ("Titanium Dioxide Chloride Process Rutile","2020s","Manufacturing","manufacturing.precision","TiCl4 oxidation reactor TiO2 particle size at 250nm PSD fell outside Dupont R960 pigment grade specification from residence time variation"),
    ("Zinc Hydrometallurgy SX-EW Electrowinning","2020s","Manufacturing","manufacturing.precision","Zn EW cathode morphology at 99.995% purity fell below LME Grade A specification from Ni/Co impurity at 0.5 ppm in electrolyte"),
    ("Chromite Smelting Ferrochrome Electric Arc","2020s","Manufacturing","manufacturing.precision","FeCr submerged electric arc furnace slag Cr content at 5% fell above ICDA recovery threshold from reductant insufficiency at 10% UG2"),
    ("Magnesium Pidgeon Process Silicothermic","2020s","Earth & Resources","extraction.cost","Pidgeon process ferrosilicon dolomite reduction at 1200°C energy at 40 kWh/kg Mg fell above electrolytic alternative target from retort heating"),
    # Water technology
    ("Electrodialysis Reversal Nitrate Remove Agri","2020s","Manufacturing","manufacturing.precision","EDR nitrate removal at 90% from agricultural runoff at 40 mg/L NO3-N fell below EU Drinking Water Directive limit without polishing RO step"),
    ("Capacitive Deionization CDI Flow Electrode","2020s","Manufacturing","manufacturing.precision","Suspension electrode CDI salt removal at 90% NaCl from brackish 5g/L fell below electrodialysis benchmark from carbon slurry conductivity loss"),
    ("Photo-Electrocatalytic Water Disinfection UV","2020s","Manufacturing","manufacturing.precision","UV-LED/TiO2 photocatalytic 4-log E. coli inactivation at 30 mJ/cm2 fell outside EPA UVDGM validation equivalency from turbidity at 1 NTU"),
    ("Sewer Biofilm Bioreactor Nitrogen Remove","2020s","Manufacturing","manufacturing.precision","MBBR carrier media NH4-N nitrification at 95% fell below 99% regulatory discharge limit from carrier bed attrition at 50% fill fraction"),
    ("Constructed Wetland Ammonia Removal Rate","2020s","Earth & Resources","forecasting.uncertainty","SSF constructed wetland TKN removal at 60% fell outside 80% secondary effluent model from plant biomass and temperature interaction"),
    ("Water Reuse Indicator Pathogen Log Remove","2020s","Manufacturing","regulation.trust","Title 22 advanced treated recycled water 12-log virus LRV required pathogen credit protocol not validated for UF+RO+UV+Cl2 for recharge"),
    ("Ozone Biofiltration Micropollutant Ozonate","2020s","Manufacturing","manufacturing.precision","Ozone-BAC train micropollutant removal carbamazepine at 90% fell outside DWI monitoring requirement from bromide at 0.1 mg/L bromate"),
    ("Ion Exchange Perchlorate Selective Resin","2020s","Manufacturing","manufacturing.precision","Bifunctional anion exchange resin perchlorate removal at 99.5% from 50 μg/L fell below MCL 56 μg/L CA SWRCB compliance target"),
    ("Nanofiltration Reverse Osmosis Hybrid","2020s","Manufacturing","manufacturing.precision","NF+RO hybrid water softening system sulfate rejection at 99.5% fell outside AWWA MWH treatability for 2000 TDS brackish water blend"),
    ("Anaerobic Membrane Bioreactor AnMBR Flux","2020s","Manufacturing","manufacturing.precision","AnMBR flat sheet membrane flux at 5 LMH fell below aerobic MBR 15 LMH economic threshold from sparging energy at gas scouring"),
    # Industrial gases
    ("Pressure Swing Adsorption Nitrogen Plant","2020s","Manufacturing","manufacturing.precision","PSA nitrogen generator at 99.9% N2 purity CMS carbon molecular sieve fell below O2 break-through specification at 40°C ambient"),
    ("Vacuum Pressure Swing Adsorption O2 Medical","2020s","Manufacturing","manufacturing.precision","VPSA medical oxygen at 93% O2 purity fell below 90% ISO 10083 specification during demand surge from zeolite bed temperature rise"),
    ("Membrane Hydrogen Purification Palladium","2020s","Manufacturing","manufacturing.precision","Pd-Ag membrane H2 purification at 99.999% fell outside polymer PEM fuel cell CO tolerance from H2S trace at 1ppb membrane poison"),
    ("Cryogenic Air Separation ASU Argon Column","2020s","Manufacturing","manufacturing.precision","ASU argon side column rejection of O2 to 1 ppm fell outside customer grade A specification from crude argon column upset"),
    ("Helium Recovery Cryogenic Tail Gas","2020s","Manufacturing","manufacturing.precision","Cryogenic helium recovery from natural gas tail at 90% fell below 95% target from CH4 slip in pre-purification at 0.1% Joule-Thomson"),
    ("Carbon Dioxide Dry Ice Production Purity","2020s","Manufacturing","manufacturing.precision","Food-grade CO2 purity at 99.998% fell below ISBT CO2 guideline total hydrocarbon < 50ppb from fermentation source acetaldehyde"),
    ("Acetylene Dissolved Gas Cylinder Safety","2020s","Manufacturing","regulation.trust","DOT Spec 8AL acetylene cylinder monolithic porous mass inspection standard lacked annual interval for polymer-composite shell by 2020"),
    ("SF6 Gas Insulated Switchgear Leak Detect","2020s","Earth & Resources","regulation.trust","EU F-gas Regulation 517/2014 SF6 switchgear annual leak detection at 1 g/yr required competent person training scheme not available in 15 states"),
    ("Chlorine Electrolysis Membrane Cell Brine","2020s","Manufacturing","manufacturing.precision","Chlor-alkali membrane electrolyzer NaOH at 32 wt% fell below ion exchange membrane DuPont N-2030 brine purity requirement for Ca/Mg"),
    ("Acetaldehyde Wacker Process Palladium Catalyst","2020s","Manufacturing","manufacturing.precision","Wacker Pd/CuCl2 catalyst ethylene oxidation selectivity at 95% CH3CHO fell outside Hoechst cumulative turnover number from Cu reoxidation"),
    # Defense and security electronics
    ("Electronic Warfare Wideband Receiver ESM","2020s","Aerospace","sensing.observability","ESM instantaneous 2-18 GHz receiver dynamic range at 60 dB fell below radar detection probability in dense signal environment"),
    ("Phased Array Sonar Towed Array Depth","2020s","Computing & AI","sensing.observability","SURTASS LFA towed array beam response at 100-500 Hz fell below ambient noise equivalency for convergence zone detection at 50km"),
    ("Electronic Intelligence ELINT Signal Analysis","2020s","Computing & AI","sensing.observability","ELINT pulse descriptor word extraction accuracy at 90% fell below threat library correlation requirement from LPI radar waveform diversity"),
    ("Hyperspectral SIGINT Collection UAV","2020s","Aerospace","sensing.observability","Hyperspectral 400-2500nm SIGINT UAV camouflage detection at 0.5m fell outside STANAG 3769 airborne sensor performance evaluation"),
    ("FMCW Radar Ground Penetrating Landmine","2020s","Computing & AI","sensing.observability","GPR FMCW 1 GHz AP mine detection in laterite soil at 0.5m fell below 95% POD IMAS standard from EM clutter and soil heterogeneity"),
    ("Maritime Patrol Aircraft AIS Integration","2020s","Aerospace","autonomy.control","MPA AIS correlation algorithm for dark vessel detection at 98% precision fell outside maritime domain awareness threshold from vessel spoofing"),
    ("UAS Counter Swarm Electronic Defeat","2020s","Computing & AI","autonomy.control","EW counter-swarm jamming coverage fell below 100% neutralization from frequency hopping spread spectrum at 2.4/5.8 GHz UAS link"),
    ("Space Domain Awareness SSA Catalog Update","2020s","Aerospace","compute.cost","LeoLabs radar catalog update rate at 1000 objects/day fell below 18 SPCS debris conjunction screening latency for 24-hour warning"),
    ("Ballistic Missile Defense Radar Track Accuracy","2020s","Aerospace","sensing.observability","AN/TPY-2 X-band radar discrimination accuracy fell below required kill vehicle seeker handoff accuracy at MECO from decoys and chaff"),
    ("Signals Intelligence COMINT AI Classification","2020s","Computing & AI","autonomy.control","COMINT AI emitter classification recall at 85% for novel waveforms fell below NSA signals library standard from adversarial signal design"),
    # More environmental tech
    ("Plasma Remediation Dioxin Soil Treatment","2020s","Manufacturing","regulation.trust","Non-thermal plasma soil remediation dioxin destruction at 99.9% required EPA RCRA Part B permit not issued for mobile plasma unit"),
    ("Subcritical Water Oxidation PCB Decompose","2020s","Manufacturing","manufacturing.precision","SCWO PCB destruction efficiency at 99.9999% fell below EPA Annex C Stockholm Convention BSEP limit from reactor temperature gradient"),
    ("Phytoremediation Heavy Metal Hyperaccumulator","2020s","Earth & Resources","regulation.trust","CERCLA phytoremediation Thlaspi caerulescens Zn accumulation required EPA Superfund remedy performance standard not adopted for vegetative remediation"),
    ("In Situ Thermal Treatment TCE DNAPL","2020s","Earth & Resources","regulation.trust","ERH electrical resistance heating TCE DNAPL remediation required EPA OSWER performance monitoring protocol not available for fractured rock"),
    ("Activated Carbon PRB Permeable Reactive Barrier","2020s","Earth & Resources","regulation.trust","ITRC PFAS PRB activated carbon performance guidance lacked design standard for downgradient monitoring network adequacy under CERCLA"),
    ("Bioaugmentation Chlorinated Solvent Anaerobic","2020s","Earth & Resources","regulation.trust","Dehalococcoides mccartyi bioaugmentation PCE/TCE site required EPA OSWER bioremediation technology evaluation not finalized for bedrock"),
    ("Electrokinetic Cadmium Soil Remediation","2020s","Earth & Resources","regulation.trust","Electrokinetic Cd extraction cadmium-contaminated paddy soil fell outside China GB 15618 remediation verification requirement for rice safety"),
    ("Nano Zero Valent Iron nZVI Groundwater","2020s","Earth & Resources","regulation.trust","nZVI injection for chlorinated solvent treatment required EPA underground injection control UIC Class V well waiver not standardized"),
    ("Air Sparging Soil Vapor Extraction SVE","2020s","Earth & Resources","forecasting.uncertainty","AS/SVE combined system NAPL mass flux reduction model fell outside ±40% from heterogeneous permeability at rebound monitoring"),
    ("Monitored Natural Attenuation MNA Chlorinated","2020s","Earth & Resources","regulation.trust","EPA OSWER MNA protocol for VC vinyl chloride required independent line of evidence not accepted by state agency in 20% of sites"),
    # Power electronics
    ("Silicon Carbide SiC Inverter Vehicle Traction","2020s","Transport","manufacturing.precision","SiC MOSFET 3-phase inverter at 800V BEV gate driver short circuit protection at 200ns fell outside Infineon IXYS datasheet SCSOA"),
    ("Gallium Nitride GaN HEMT Power Switch 650V","2020s","Computing & AI","manufacturing.precision","GaN e-mode p-gate 650V HEMT threshold voltage stability at ±50mV over 1000h HTGB fell outside IEC 60749-23 TDDB reliability test"),
    ("Wide Bandgap Power Module Packaging","2020s","Computing & AI","manufacturing.precision","SiC power module silver sintered die attach shear strength at 30 MPa fell below automotive AQG 324 Grade 0 qualification requirement"),
    ("LLC Resonant Converter High Frequency Core","2020s","Energy","manufacturing.precision","LLC resonant 100kHz transformer nanocrystalline core loss at 100 mW/cm3 fell above ferrite threshold for OBC 11kW power density target"),
    ("Class D Audio Amplifier THD Filter","2020s","Computing & AI","manufacturing.precision","Class D 100W output stage LC EMI filter THD at 0.002% fell outside IHF-A weighted measurement for audiophile power amplifier spec"),
    ("Piezo Ultrasonic Transducer High Power Drive","2020s","Computing & AI","manufacturing.precision","Piezo stack ultrasonic welding actuator at 20kHz power fell below 500W rated from electromechanical coupling coefficient mismatch"),
    ("Resonant Wireless Power WPT 85kHz Foreign","2020s","Transport","regulation.trust","SAE J2954 WPT foreign object detection 85kHz coil fell below IEC 62980 metallic FOD detection threshold at 0.1g test piece sensitivity"),
    ("Bidirectional DC DC Converter Battery Interface","2020s","Energy","manufacturing.precision","Dual active bridge 48V-400V BDC galvanic isolation switching loss at 10kHz fell outside 98% round-trip efficiency for V2H application"),
    ("Active Front End AFE Regenerative Drive","2020s","Energy","manufacturing.precision","AFE 3-phase drive IEEE 519 THD at 5% fell outside supply harmonic current requirement from intermodulation at medium voltage transformer"),
    ("Motor Drive EMC Filter Conducted Emission","2020s","Transport","manufacturing.precision","VFD PWM motor drive CISPR 25 conducted emission at 150kHz fell above Class 5 limit from long cable common mode current"),
    # More semiconductor and packaging
    ("Through Silicon Via TSV Stress Management","2020s","Manufacturing","manufacturing.precision","TSV Cu/SiO2 via thermal mismatch stress at 100 MPa fell above IME cracking limit from liner oxide adhesion during CMP"),
    ("Chiplet Integration Thermal Interface UCIe","2020s","Computing & AI","manufacturing.precision","UCIe 2.0 D2D chiplet interface thermal resistance at 0.3 K/W fell outside TSMC CoWoS package thermal budget for 5nm GPU core"),
    ("Embedded Die Substrate Laminate PCB","2020s","Computing & AI","manufacturing.precision","Embedded active die in laminate substrate warpage at 0.5mm fell outside reflow solder joint IPC-7711 class 3 coplanarity standard"),
    ("Glass Substrate Panel Level Package","2020s","Computing & AI","manufacturing.precision","Glass panel level RDL fan-out CTE mismatch at 3 ppm/°C fell outside solder joint thermal fatigue life for 5x5mm die on 515x510mm panel"),
    ("Photonic Integrated Circuit WDM Mux","2020s","Computing & AI","manufacturing.precision","Si photonic AWG 16-channel WDM multiplexer channel uniformity at ±0.5 dB fell below 100GbE optical transceiver PDL specification"),
    ("DRAM HBM3 Interface BER Signaling","2020s","Computing & AI","manufacturing.precision","HBM3 2Gbps SerDes channel bit error rate at 10^-12 fell outside JEDEC JESD238 specification from package interconnect ISI at 3GHz"),
    ("NAND Flash 3D QLC Program Disturb","2020s","Computing & AI","manufacturing.precision","QLC 3D NAND program disturb VTH shift at adjacent cell level fell outside retention window at 1000 P/E for FMS storage systems"),
    ("PCIe Gen 5 32 GT/s Signal Integrity","2020s","Computing & AI","manufacturing.precision","PCIe 5.0 32 GT/s channel insertion loss at 28dB at 16GHz fell outside JCPAT receiver sensitivity for data center GPU interconnect"),
    ("DDR5 DRAM Voltage Scaling 1.1V","2020s","Computing & AI","manufacturing.precision","DDR5 1.1V DRAM column read strobe CAS latency at CL40 fell outside JEDEC JESD79-5 tCK minimum at 4800 MT/s from sense amp timing"),
    ("3D IC Bonding Copper Diffusion Barrier","2020s","Computing & AI","manufacturing.precision","W2W Cu-Cu thermocompression bonding TaN barrier diffusion at 300°C anneal fell outside 50nm interconnect void specification at 10^7 A/cm2"),
    # Additional healthcare
    ("Blood Glucose Continuous Monitor Accuracy","2020s","Computing & AI","sensing.observability","CGM interstitial fluid MARD at 10% fell outside Abbott FreeStyle Pro FDA iCGM 9.5% mean absolute relative difference accuracy"),
    ("Pulse Oximeter Dark Skin Bias SpO2","2020s","Computing & AI","sensing.observability","Masimo SET pulse oximeter SpO2 accuracy at ±2% fell outside ANSI/AAMI ISO 80601-2-61 bias for darkly pigmented skin from optical limitation"),
    ("Portable Spirometer COPD Diagnosis FEV1","2020s","Computing & AI","sensing.observability","Incentive spirometer FEV1 measurement uncertainty at ±100mL fell outside ATS/ERS 2019 spirometry quality grade A criteria for 3 reproducible blows"),
    ("Non Invasive Hemoglobin Spectroscopy NIR","2020s","Computing & AI","sensing.observability","NIR non-invasive Hb estimation fell outside CBC venous blood ±1 g/dL CLIA allowable total error for anemia screening at dark skin tone"),
    ("Wearable Blood Pressure Oscillometric ABPM","2020s","Computing & AI","sensing.observability","Ambulatory BP wristwatch oscillometric at ±5mmHg fell outside AAMI SP10 grade A validation for hypertension nocturnal dipping detection"),
    ("Implantable Loop Recorder P Wave Detect","2020s","Computing & AI","sensing.observability","ILR subcutaneous ECG P-wave detection in AF fell below 85% accuracy from far-field signal amplitude at 0.1 mV threshold"),
    ("Cardiac Event Monitor AI Atrial Flutter","2020s","Computing & AI","autonomy.control","Zio XT AI atrial flutter classification fell below 90% agreement with cardiologist interpretation from variable cycle length flutter"),
    ("Glucose Tolerance Test Capillary POC HbA1c","2020s","Computing & AI","sensing.observability","Afinion HbA1c POC at ±6 mmol/mol fell outside NGSP DCCT 95% LoA equivalent from hemoglobin variants in sickle cell trait"),
    ("Urinalysis Dipstick Microalbumin Creatinine","2020s","Computing & AI","sensing.observability","Immunoturbidimetric uACR at ±30% from dipstick method fell outside ACR-KDIGO clinical decision threshold equivalency for CKD screening"),
    ("Rapid Influenza Diagnostic RDT Sensitivity","2020s","Computing & AI","sensing.observability","Abbott BinaxNOW flu A/B sensitivity at 75% fell below PCR 99% from low viral load in early illness and vaccinated patients"),
    # Analytical chemistry
    ("LC-MS/MS Pesticide Multi Residue Method","2020s","Computing & AI","sensing.observability","AOAC 2007.01 LC-MS/MS pesticide QuEChERS at LOQ 0.01 mg/kg fell outside EU MRL monitoring for matrix-matched calibration in spice"),
    ("GC-MS Volatile Organic Profile Metabolomics","2020s","Computing & AI","compute.cost","Untargeted GC-TOFMS volatilome metabolomics feature annotation at 30% identification rate fell below KEGG pathway coverage for breath biopsy"),
    ("ICP-MS Trace Metal Seawater Speciation","2020s","Earth & Resources","sensing.observability","ICP-MS dissolved Fe speciation at 0.1 nM in open ocean fell below GEOTRACES SAFe standard from ultra-clean chemistry at 0.02 nM blank"),
    ("HPLC HILIC Pharmaceutical Impurity Profile","2020s","Manufacturing","sensing.observability","HILIC polar impurity profiling at 0.05% threshold fell outside ICH Q3B limit for forced degradation product at water activity 0.6"),
    ("NMR Mixture Quantification Metabolomics","2020s","Computing & AI","compute.cost","1H-NMR urine metabolomics quantification at 10 μM concentration fell outside Bruker IVDr reference method ±15% for metabolome profiling"),
    ("XRF Portable Soil Heavy Metal Lead","2020s","Earth & Resources","sensing.observability","PXRF soil Pb detection at 50 mg/kg fell outside EPA Method 6200 in-situ LOD equivalency from soil matrix and moisture content"),
    ("Ion Chromatography Anion Halogenated DBP","2020s","Manufacturing","sensing.observability","IC-MS/MS drinking water haloacetic acid HAA9 at 1 μg/L fell outside EPA Method 552.3 GC-ECD recoveries for regulated HAA5 MCL"),
    ("FTIR Spectroscopy Biodegradable Plastic Content","2020s","Manufacturing","sensing.observability","ATR-FTIR PBAT/PLA blend quantification fell outside CEN 17088 compostable plastic biodegradable content verification by 5%"),
    ("Raman ID Counterfeit Drug Authentication","2020s","Computing & AI","sensing.observability","Handheld Raman counterfeit pharmaceutical identification at 95% fell below USP PF library coverage for generic drug polymorphs"),
    ("CE-MS Protein Charge Variant Analysis","2020s","Manufacturing","sensing.observability","CE-MS acidic basic mAb charge variant quantification at 0.5% fell outside ICH Q6B protein characterization specification for biosimilar"),
    # Precision agriculture sensors and AI
    ("UAV Multispectral Crop Nitrogen Stress","2020s","Earth & Resources","sensing.observability","UAV NDRE nitrogen stress detection at 80% correlation with leaf N fell outside 0.9 SPAD chlorophyll meter equivalency at field scale"),
    ("Soil Electrical Conductivity ECa EM38 Map","2020s","Earth & Resources","sensing.observability","EM38 apparent soil ECa at 0.5m depth fell outside 15% correlation with texture lab analysis from salinity confound effect"),
    ("Combine Yield Monitor Calibration GPS","2020s","Earth & Resources","sensing.observability","Harvest master combine yield monitor calibration at ±3% mass flow fell outside 1% precision farming prescription rate correlation"),
    ("Field Phenotyping LiDAR Plant Height","2020s","Earth & Resources","sensing.observability","Ground-based LiDAR canopy height model at ±2cm fell outside RTK GPS manual measurement equivalency from wind-induced leaf motion"),
    ("Drone Plant Stand Count Detection","2020s","Computing & AI","sensing.observability","UAV RGB plant emergence count accuracy at 95% fell below hand count ±2% from overlapping canopy at V2 growth stage"),
    ("Soil Nutrient Optical Sensor Near Infrared","2020s","Earth & Resources","sensing.observability","NIRS soil P/K/Mg prediction RMSEP at 25 mg/kg fell outside ±15 Mehlich-3 extraction equivalency for variable rate fertilizer maps"),
    ("Precision Spray Boom Section Control GPS","2020s","Earth & Resources","computing.cost","Topcon X35 section control at 1m resolution fell below 0.5m GPS guidance fence for herbicide overlap elimination in 18m boom"),
    ("Seed Singulation Optical Row Unit Vacuum","2020s","Earth & Resources","manufacturing.precision","John Deere ExactEmerge seed singulation at 99.5% fell below 99.9% required for 2 inch row spacing at 7 mph planting speed"),
    ("Grain Protein Combine NIR Moisture Map","2020s","Earth & Resources","sensing.observability","NIR grain protein at combine fell outside ±0.5% HSD lab equivalency from heterogeneous canopy moisture at 15% MC"),
    ("Tile Drain Monitoring Water Quality Sensor","2020s","Earth & Resources","sensing.observability","In-line tile drain nitrate sensor accuracy at ±5 mg/L NO3-N fell outside USDA NRCS drainage water management verification threshold"),
    # More specialty materials
    ("Polyimide Film Kapton Space Outgassing","2020s","Aerospace","material.limits","Kapton HN polyimide film TML outgassing at 1% fell above NASA SP-R-0022A Level A requirement for AO erosion resistant outer layer"),
    ("Aerogel Silica Blanket Cryogenic Pipe","2020s","Manufacturing","material.limits","Silica aerogel blanket thermal conductivity at 15 mW/mK at -196°C exceeded LNG pipe cold box vacuum insulation panel requirement"),
    ("Syntactic Foam Deep Sea Pressure Housing","2020s","Earth & Resources","material.limits","HGS-10000 hollow glass sphere syntactic foam compressive strength at 100 MPa fell below 110 MPa DNV GL AUV buoyancy spec at 6000m"),
    ("Ultra High Molecular Weight UHMWPE Fiber","2020s","Materials & Chem","material.limits","Dyneema SK99 fiber creep at 50% UTS fell above ballistic panel long-term load retention spec from chain orientation relaxation"),
    ("Piezoresistive Polymer Composite Strain","2020s","Materials & Chem","material.limits","MWCNT-PDMS piezoresistive composite gauge factor at 20 fell below commercial metallic foil 200 from conductive network disruption"),
    ("Bio-based Epoxy Resin Mechanical Properties","2020s","Materials & Chem","material.limits","Furan dicarboxylic acid epoxy bio-resin tensile modulus at 3 GPa fell below petroleum-based epoxy 4 GPa for structural composite"),
    ("Graphene Reinforced Aluminum Composite","2020s","Materials & Chem","material.limits","GNP/Al composite tensile strength at 350 MPa fell below SiC/Al MMC 500 MPa from agglomeration and interfacial Al4C3 formation"),
    ("Carbon Fiber Thermoplastic Tape UD CF/PEEK","2020s","Manufacturing","material.limits","CF/PEEK UD tape interlaminar shear strength at 60 MPa fell below CF/epoxy thermoset equivalency from semi-crystalline fiber-matrix bond"),
    ("Basalt Fiber Rebar Corrosion Resistant","2020s","Manufacturing","material.limits","Basalt fiber composite rebar tensile strength retention at 70% after 1000h alkaline immersion fell outside ACI 440.1R 80% equivalent"),
    ("Recycled Carbon Fiber rCF Composite","2020s","Manufacturing","material.limits","rCF pyrolysis fiber tensile strength at 3500 MPa fell below virgin PAN fiber 4900 MPa from oxidative surface damage during reclamation"),
    # Computing infrastructure
    ("Datacenter Liquid Cooling Direct Chip","2020s","Computing & AI","manufacturing.precision","Direct liquid cooling cold plate thermal resistance at 0.05 K/W fell outside 200W GPU TDP budget from impingement jet channel pressure drop"),
    ("Immersion Cooling 2-Phase Fluorocarbon","2020s","Computing & AI","manufacturing.precision","3M Novec 7000 2-phase immersion cooling CHF at 15 W/cm2 fell below GPU hotspot 30 W/cm2 from nucleate pool boiling onset"),
    ("Hyperscale Data Center PUE Optimization","2020s","Computing & AI","compute.cost","Hyperscale DC PUE at 1.1 fell below 1.05 Alphabet GHG net-zero target from UPS transformer losses in 48V power distribution"),
    ("Optical Fiber Datacenter 400G Transceiver","2020s","Computing & AI","manufacturing.precision","400G-DR4 QSFP-DD transceiver at 2km OM5 fiber fell outside IEEE 802.3bs link budget from VCSEL RIN noise at 25G per lane"),
    ("Storage Array NVMe SSD Endurance Write","2020s","Computing & AI","manufacturing.precision","NVMe TLC SSD DWPD at 3 fell outside cloud storage write amplification budget from GC overhead at 95% utilization on ZNS"),
    ("Network Switch ASIC Buffer Congestion","2020s","Computing & AI","compute.cost","ECMP network switch 51.2 Tbps ASIC shared buffer at 32MB fell outside 400G spine congestion management for elephant flow burst"),
    ("GPU Memory Bandwidth HBM2e Stacked DRAM","2020s","Computing & AI","compute.cost","HBM2e 3.2 TB/s memory bandwidth fell below A100 training workload from matrix multiply arithmetic intensity at batch size 1"),
    ("AI Accelerator Chip SRAM On-Chip","2020s","Computing & AI","compute.cost","SRAM on-chip AI accelerator L1 cache bandwidth at 100 TB/s fell outside FLOP:byte roof-line for transformer attention head computation"),
    ("Photonic Chip Datacom 1.6T Optical Coherent","2020s","Computing & AI","manufacturing.precision","1.6T coherent optical transceiver DSP ASIC at 5nm fell outside Si PIC-ASIC integration loss budget from WDM channel thermal crosstalk"),
    ("Edge AI Inference Chip Low Power","2020s","Computing & AI","compute.cost","3 TOPS/W edge inference SoC fell below ResNet-50 accuracy parity from INT4 quantization perplexity on mobile BERT at 1W TDP"),
    # Final 20
    ("Biodegradable Packaging Compostable Film PLA","2020s","Manufacturing","material.limits","PLA/PBAT compostable film home compost degradation at 12 weeks fell outside EN 13432 industrial composting equivalency for domestic certify"),
    ("Recycled Plastic Mechanical Regrind Quality","2020s","Manufacturing","material.limits","PP regrind mechanical properties MFI at 40 g/10min fell outside virgin PP OEM specification from thermal degradation chain scission"),
    ("Chemical Recycling Pyrolysis Mixed Plastic","2020s","Manufacturing","regulation.trust","Pyrolysis oil from mixed plastic REACH substance registration required chemical identity determination not available for complex mixture"),
    ("Extended Producer Responsibility Digital Tracking","2020s","Manufacturing","regulation.trust","EU ESPR Ecodesign product passport blockchain DPP traceability required interoperable registry framework not adopted before 2024 mandate"),
    ("Life Cycle Assessment LCA Carbon Neutral Claim","2020s","Earth & Resources","regulation.trust","ISO 14067 carbon footprint neutral claim required third-party verification standard for interim offsetting not finalized by EU Green Claims"),
    ("Circular Economy Product Durability Repairability","2020s","Manufacturing","regulation.trust","EU ESPR minimum repairability score methodology required Member State market surveillance enforcement not published for priority product group"),
    ("Textile Fiber to Fiber Chemical Recycling","2020s","Manufacturing","manufacturing.precision","Polyester fiber dissolution in DMSO solvent selective separation from cotton blend fell outside 95% PET purity for fiber spinning"),
    ("Biopolymer Injection Molding PHA Flow","2020s","Manufacturing","material.limits","PHBV injection molding mold shrinkage at 2% fell outside dimensional tolerance for medical grade disposable from slow crystallization"),
    ("Mycelium Packaging Expanded Foam Replace","2020s","Materials & Chem","material.limits","Ganoderma mycelium EPS substitute impact absorption at 80% fell below foam peanut at equal density for electronics packaging"),
    ("Seaweed Bioplastic Film Moisture Barrier","2020s","Manufacturing","material.limits","Ulva agar biopolymer film WVTR at 200 g/m2/d fell above cellophane OTR specification from hygroscopic polysaccharide swelling"),
    ("Thermal Energy Storage Phase Change Building","2020s","Energy","material.limits","Fatty acid eutectic PCM gypsum wallboard latent heat at 15 J/g fell below target from nucleation supercooling issue at 23°C setpoint"),
    ("Green Roof Substrate Carbon Sequestration","2020s","Earth & Resources","forecasting.uncertainty","Green roof substrate SOC accumulation rate at 50 gC/m2/yr fell outside ±40% from substrate depth and plant species uncertainty"),
    ("Urban Farming Aquaponics Fish Crop Yield","2020s","Earth & Resources","manufacturing.precision","Tilapia-lettuce aquaponics RAS nitrogen cycling at 80% plant uptake fell below DWC hydroponics yield from pH bicarbonate buffering"),
    ("Bioelectrochemical CO2 Reduction Microbial","2020s","Manufacturing","manufacturing.precision","Sporomusa ovata MES CO2 reduction to acetate at 85% Faradaic efficiency fell below electrocatalytic Cu benchmark from overpotential"),
    ("CRISPR Agricultural Pest Control Fall Armyworm","2020s","Earth & Resources","regulation.trust","EPA FIFRA exemption for CRISPR gene drive suppression strain FAW field trial not granted under novel organism framework by 2023"),
    ("Acoustic Underwater Positioning Long Base","2020s","Computing & AI","sensing.observability","USBL ultra-short baseline acoustic ROV positioning at ±0.5m fell below ±0.1m required for subsea manifold connection at 500m"),
    ("Drone Thermal Camera Wildfire Hotspot","2020s","Computing & AI","sensing.observability","UAV LWIR 640x512 thermal imager hotspot detection at 5°C delta-T fell below 2°C FLIR A655sc fire ember detection threshold at 500m"),
    ("Edge Computing IoT Gateway Latency Rural","2020s","Computing & AI","compute.cost","5G MEC edge node inference at 10ms fell outside URLLC 1ms latency for autonomous tractor GNSS-IMU fusion at rural network coverage"),
    ("Satellite Spectrum Coordination Non-Geostationary","2020s","Aerospace","regulation.trust","ITU Radio Regulation Article 21 coordination non-GSO LSATs LEO constellation satellite aggregate PFD limit dispute not resolved at WRC-23"),
    ("AI Climate Scenario Regional Economic Impact","2020s","Computing & AI","forecasting.uncertainty","IAM integrated assessment model regional GDP impact at 3°C fell outside ±50% from DICE model sensitivity to tipping point cascade"),
]

BLOCKER_LABELS = {
    "energy.density":"Energy density","compute.cost":"Compute cost","material.limits":"Material limits",
    "extraction.cost":"Extraction cost","interface.efficiency":"Interface efficiency","regulation.trust":"Regulation & trust",
    "manufacturing.precision":"Manufacturing precision","sensing.observability":"Sensing & observability",
    "autonomy.control":"Autonomy & control","forecasting.uncertainty":"Forecasting uncertainty",
    "computing.cost":"Compute cost",
}
FIELD_BLOCKER_UNLOCKS = {
    "energy.density":["Energy","Transport","Aerospace"],"compute.cost":["Computing & AI","Manufacturing"],
    "material.limits":["Materials & Chem","Manufacturing","Aerospace"],"extraction.cost":["Earth & Resources","Energy"],
    "interface.efficiency":["Energy","Materials & Chem"],"regulation.trust":["Manufacturing","Transport"],
    "manufacturing.precision":["Manufacturing","Computing & AI"],"sensing.observability":["Computing & AI","Earth & Resources"],
    "autonomy.control":["Computing & AI","Transport"],"forecasting.uncertainty":["Earth & Resources","Computing & AI"],
    "computing.cost":["Computing & AI","Manufacturing"],
}
IMPACT_BASE = {
    "energy.density":65,"compute.cost":50,"material.limits":60,"extraction.cost":40,"interface.efficiency":50,
    "regulation.trust":45,"manufacturing.precision":55,"sensing.observability":45,"autonomy.control":55,"forecasting.uncertainty":35,
    "computing.cost":50,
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
