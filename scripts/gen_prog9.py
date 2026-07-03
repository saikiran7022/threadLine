#!/usr/bin/env python3
"""Thirteenth wave."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Life sciences clinical trials
    ("CRISPR In Vivo Liver Gene Edit LNP","2020s","Manufacturing","regulation.trust","FDA REMS requirement for CRISPR in vivo liver editing with LNP required long-term genotoxicity study not available at IND submission"),
    ("Antisense Oligonucleotide CNS Intrathecal","2020s","Manufacturing","manufacturing.precision","GalNAc-conjugated ASO intrathecal CSF distribution uniformity at 30% fell below therapeutic CNS target tissue from diffusion barrier"),
    ("RNA Aptamer Targeted Cancer Therapy","2020s","Manufacturing","manufacturing.precision","RNA aptamer PSMA targeted drug delivery serum half-life at 30min fell below 8h therapeutic window from nuclease degradation"),
    ("Peptide Nucleic Acid Gene Silencing","2020s","Manufacturing","material.limits","PNA antisense cellular uptake without delivery vector fell below 1% therapeutic gene knockdown from poor endosomal escape"),
    ("Lipid Nanoparticle Spleen Targeting Immune","2020s","Manufacturing","manufacturing.precision","Ionizable LNP selective spleen lymphocyte delivery at 70% organ specificity fell below 90% for ex vivo CAR-T cell engineering"),
    ("Adeno Associated Virus Capsid Engineering","2020s","Manufacturing","manufacturing.precision","AAV capsid directed evolution liver de-targeting fell below 10-fold reduction from pre-existing NAb seroprevalence 50% patient exclusion"),
    ("mRNA Circular RNA Vaccine Stability","2020s","Manufacturing","material.limits","Circular RNA vaccine RNA arc stability at 4°C 6-month fell below linear mRNA shelf life parity from self-cleavage byproduct accumulation"),
    ("CRISPR Base Editor C-to-T Precision","2020s","Computing & AI","manufacturing.precision","CBE4max base editor on-target C-to-T efficiency at 50% with off-target edits at 0.1% fell outside CBER accepted off-target threshold"),
    ("Prime Editing pegRNA Efficiency Muscle","2020s","Manufacturing","manufacturing.precision","PE3 prime editor Duchenne muscular dystrophy exon skipping efficiency at 10% fell below exon skip AAV standard from RT-PBS mismatch"),
    ("Synthetic mRNA Therapeutic Codon Optimize","2020s","Manufacturing","manufacturing.precision","5-methoxyuridine mRNA codon-optimized UTR protein expression per cell at 10pg fell below CHO bioreactor 100pg/cell/day equivalency"),
    # More computing hardware
    ("ReRAM Storage Class Memory Endurance","2020s","Computing & AI","manufacturing.precision","HfOx ReRAM Storage Class Memory write endurance at 10^8 fell below NAND SSD 10^5 P/E cycle at higher write throughput demand"),
    ("3D NAND Flash 300 Layer Stack","2020s","Manufacturing","manufacturing.precision","3D NAND 300L vertical channel hole etch uniformity at ±2% fell outside wafer edge-to-edge bit cell capacitance tolerance"),
    ("Spin Orbit Torque Memory SOT MRAM","2020s","Manufacturing","manufacturing.precision","SOT-MRAM write current density at 10^7 A/cm2 fell below perpendicular magnetic anisotropy required for 1ns write pulse at 5nm node"),
    ("Magnonic Logic Wave Computer Spin","2020s","Computing & AI","material.limits","Spin wave magnon logic gate propagation loss at 10 dB/mm fell above YIG waveguide threshold for 3-stage logic fan-out computation"),
    ("Photonic Computing Integrated LiDAR Chip","2020s","Computing & AI","manufacturing.precision","Silicon photonic LiDAR PIC beam steering at 128 channels on-chip OPA fell outside ±0.01° resolution for autonomous vehicle range"),
    ("Cryogenic CMOS 4K Qubit Controller","2020s","Computing & AI","manufacturing.precision","Intel Horse Ridge cryogenic CMOS controller at 4K static power of 10mW fell outside dilution refrigerator 1W cooling capacity at 4K stage"),
    ("Optically Pumped Magnetometer Zero Field","2020s","Computing & AI","sensing.observability","OPM atomic magnetometer at zero field sensitivity 15 fT/rtHz fell below SQUID -MEG equivalency in magnetic shielded room"),
    ("Coherent Lidar Frequency Modulation FMCW","2020s","Computing & AI","sensing.observability","FMCW LiDAR coherent ranging at 300m fell below 0.01% range resolution from laser linewidth noise floor at 200kHz bandwidth"),
    ("Optical Phased Array Beam Steer MEMS","2020s","Computing & AI","manufacturing.precision","MEMS micro-mirror OPA beam steering at 100° FOV fell outside 0.1° resolution at 1000 mirror fill factor from diffraction efficiency"),
    ("Single Photon Avalanche Diode SPAD Array","2020s","Computing & AI","manufacturing.precision","SPAD array 3D-stacked LiDAR dark count rate at 1 kHz/μm2 fell above photon shot noise from detector temperature sensitivity"),
    # More aerospace advanced systems
    ("Adaptive Optics Wavefront Sensor Astronomy","2020s","Computing & AI","sensing.observability","Shack-Hartmann AO wavefront sensor fitting error at 50nm RMS fell outside VLT SPHERE Strehl ratio 90% at H-band from atmospheric anisoplanatism"),
    ("Laser Guide Star Sodium Layer Density","2020s","Computing & AI","sensing.observability","Sodium laser guide star return flux at 10^6 photons/s/m2 fell below AO system WFS sensitivity from mesospheric Na layer depletion at zenith"),
    ("Extremely Large Telescope ELT M4 Mirror","2020s","Computing & AI","manufacturing.precision","ELT M4 adaptive mirror 8192 actuator bandwidth at 1 kHz fell outside wind shake correction bandwidth for segmented primary wavefront"),
    ("Space Telescope JWST Wavefront Sensing","2020s","Aerospace","manufacturing.precision","JWST 18-segment gold mirror phasing accuracy at 8nm RMS WFE fell outside L2 thermal stability budget from microshutter contamination"),
    ("Radio Telescope Square Kilometre Array","2020s","Computing & AI","compute.cost","SKA-Low 512 station correlation baseline at 300km required 10 exaflops real-time compute exceeding initial data processor budget"),
    ("High Resolution Spectroscopy Extreme Precision","2020s","Computing & AI","sensing.observability","ESPRESSO spectrograph RV precision at 10 cm/s fell below 3 cm/s Earth-twin detection threshold from atmospheric dispersion correction"),
    ("Space VLBI RadioAstron Baseline","2010s","Aerospace","manufacturing.precision","Spektr-R RadioAstron 10m dish in 350,000km orbit fringe detection sensitivity at 1.3cm fell below correlated flux VLBI baseline recording"),
    ("Optical SETI Laser Pulse Detection Telescope","2020s","Computing & AI","sensing.observability","SETI PANOSETI all-sky optical pulse detection at 1ns temporal resolution fell below 1 photon/m2/pulse Lick Telescope background threshold"),
    ("Astroparticle Physics CTA Cherenkov Array","2020s","Computing & AI","compute.cost","CTA Cherenkov telescope array stereoscopic event reconstruction for 100 TeV gamma ray fell below 1% energy resolution from Monte Carlo statistics"),
    ("Neutrino Telescope IceCube-Gen2 Radio","2020s","Computing & AI","sensing.observability","IceCube-Gen2 radio Askaryan detector in-ice neutrino shower reconstruction at 100 PeV fell outside 10 degree angular resolution for source"),
    # Automotive and transport engineering
    ("EV Motor Copper Hairpin Stator Winding","2020s","Transport","manufacturing.precision","Hairpin stator copper winding laser welding resistance at <0.1mΩ fell outside EV motor bus bar joint reliability for 200k mile target"),
    ("Solid State LiDAR Rotating Flash Scanner","2020s","Computing & AI","manufacturing.precision","Flash LiDAR 905nm pulse 200m range at 10Hz 3D point density fell outside autonomous vehicle object classification minimum point count"),
    ("EV Thermal Management Immersion Cooling","2020s","Transport","manufacturing.precision","Dielectric immersion cooling 800V battery pack module thermal resistance at 0.05 K/W fell outside peak 400kW charge thermal gradient"),
    ("Hydrogen ICE H2 Port Injection NOx","2020s","Transport","regulation.trust","H2 internal combustion engine NOx at 100ppm at stoichiometric fell above Euro 7 0.6mg/km limit requiring TWC catalysis at 700°C"),
    ("48V Mild Hybrid Belt Integrated Starter","2020s","Transport","manufacturing.precision","48V BISG belt integrated starter generator noise vibration at idle fell outside NVH acceptance rating from belt tension torsional vibration"),
    ("Fuel Cell Stack Bipolar Plate Corrosion","2020s","Transport","material.limits","Stainless steel PEMFC bipolar plate contact resistance at 10 mΩ·cm2 fell above 5 mΩ·cm2 DOE target after 6000h fluoride exposure"),
    ("Vehicle to Grid V2G Bidirectional Charger","2020s","Transport","regulation.trust","V2G utility interconnection IEEE 2380 island detection for bidirectional EVSE required utility tariff amendment not approved in 30 states"),
    ("Autonomous Vehicle Sensor Fusion Camera Radar","2020s","Computing & AI","autonomy.control","Camera-radar fusion false negative for pedestrian at rain 25mm/hr fell below ISO 21448 SOTIF 10^-9/hr hazardous event target"),
    ("EV Battery Second Life Grid Storage","2020s","Energy","regulation.trust","Second-life EV battery grid UL 9540A thermal runaway test standard lacked protocol for repurposed NMC from automotive to stationary"),
    ("Synthetic Fuel E-Fuel ICE Drop In","2020s","Manufacturing","regulation.trust","Porsche eFuel EN 228 petrol standard compatibility required mass balance accounting method not approved for carbon neutral fuel claim"),
    # Healthcare IT and digital health
    ("Electronic Health Record AI Clinical Notes","2020s","Computing & AI","compute.cost","GPT-4 clinical note generation accuracy for ICD-10 coding fell below 95% human coder agreement on complex multi-diagnosis encounter"),
    ("Hospital AI Early Warning Sepsis Score","2020s","Computing & AI","autonomy.control","Epic Sepsis Model EHR early warning sensitivity at 63% fell below SIRS-based clinical score recall in external hospital validation"),
    ("Wearable Continuous Glucose ECG Combined","2020s","Computing & AI","sensing.observability","CGM+ECG wearable integration artifact rejection from motion at 30Hz activity fell below iHeart signal quality index for AFib detection"),
    ("Digital Pathology Whole Slide AI Analysis","2020s","Computing & AI","compute.cost","WSI pathology AI 40x scan analysis at 2.5mm2/s fell below pathologist sign-out throughput from GPU inference queue bottleneck"),
    ("Remote Patient Monitor Vital Sign FDA","2020s","Computing & AI","regulation.trust","FDA De Novo wearable multi-vital RPM device authorization required clinical validation dataset not available for SpO2 at dark skin tone"),
    ("Drug Interaction AI Prediction Polypharmacy","2020s","Computing & AI","compute.cost","GNN drug interaction polypharmacy severity prediction AUC at 0.85 fell below clinical pharmacist threshold for autonomous deprescription"),
    ("Surgical Navigation Augmented Reality Hololens","2020s","Computing & AI","manufacturing.precision","Hololens 2 AR surgical navigation hologram registration at 2mm RMS fell outside 1mm radiosurgery co-registration tolerance for spine"),
    ("Hospital Capacity AI Bed Management","2020s","Computing & AI","forecasting.uncertainty","LSTM admission demand forecasting 24-hour ahead MAPE at 12% fell outside 5% accepted range for NHS bed management dashboard"),
    ("AI Medication Reconciliation NLP Discharge","2020s","Computing & AI","autonomy.control","NLP medication reconciliation at hospital discharge fell below 95% error detection from look-alike sound-alike drug name disambiguation"),
    ("Population Health AI Chronic Disease Predict","2020s","Computing & AI","forecasting.uncertainty","Claims-based diabetes complication prediction 5-year AUC at 0.72 fell below 0.80 threshold for value-based care intervention ROI"),
    # Additional space systems
    ("Lunar Communications Relay LunaNet","2020s","Aerospace","manufacturing.precision","NASA LunaNet lunar relay satellite Lunar Distance Communication Service at 1Mbps fell below Artemis surface crew voice/data requirement"),
    ("Mars Telecommunications Orbiter Laser","2020s","Aerospace","manufacturing.precision","MTU optical communication terminal at 250 Mbps fell below DSN 70m Ka-band equivalent from pointing control 2 μrad accuracy limit"),
    ("In Space Propellant Depot Cryogenic","2020s","Aerospace","manufacturing.precision","Cryogenic propellant depot zero-gravity LH2 transfer coupling heat leak at 5W fell above acceptable boiloff budget per orbit"),
    ("Lunar Regolith 3D Print Habitat ISRU","2020s","Aerospace","manufacturing.precision","ICON laser sintered regolith printing compressive strength at 10 MPa fell below structural load requirement for lunar habitat pressurization"),
    ("Space Debris Laser Ranging Tracking","2020s","Aerospace","sensing.observability","SLR debris tracking return signal at 10cm object at 1000km fell below photon detection threshold from aperture vs atmospheric seeing"),
    ("Reusable Rocket Propellant Transfer Cryo","2020s","Aerospace","manufacturing.precision","SpaceX Starship on-orbit propellant transfer in zero-gravity LO2/LCH4 pressurant thermal stability fell outside boiloff tank pressure control"),
    ("Nuclear Electric Propulsion Kilopower Fission","2020s","Aerospace","regulation.trust","NASA Kilopower KRUSTY fission space power launch nuclear safety approval required DOE NSC NEPA environmental review not complete at launch"),
    ("CubeSat Solar Sail Near Earth Asteroid","2020s","Aerospace","manufacturing.precision","NEA Scout aluminum sail deployment at 86m2 fell below 10μN solar radiation pressure acceleration for 2 year asteroid rendezvous trajectory"),
    ("Interstellar Probe Heliosphere Boundary","2020s","Aerospace","manufacturing.precision","NASA Interstellar Probe 90AU mission RTG power at 290W required plutonium-238 supply of 2 kg not available at ORNL production rate"),
    ("Planetary Defense Telescope Near Earth Object","2020s","Aerospace","sensing.observability","NEO Surveyor thermal infrared survey at L1 sensitivity fell below PDCO 90% completeness at 140m diameter in 10-year survey timeline"),
    # More 1990s/2000s tech
    ("E Ink Display Ebook Reader First Gen","2000s","Computing & AI","material.limits","E Ink AM-EPD first generation 4-level grayscale switching speed at 300ms fell above video playback threshold for digital newspaper"),
    ("P2P File Sharing Napster Legal Challenge","2000s","Computing & AI","regulation.trust","Napster P2P music sharing required DMCA safe harbor takedown process not implemented by service allowing secondary copyright infringement"),
    ("WiMAX 802.16e Mobile Broadband","2000s","Computing & AI","manufacturing.precision","Mobile WiMAX OFDMA at 70 Mbps handoff latency at 50ms fell above VoIP 30ms threshold causing LTE market displacement by 2010"),
    ("CDMA2000 1xEV-DV Data Voice","2000s","Computing & AI","manufacturing.precision","1xEV-DV Qualcomm integrated voice data fell behind EV-DO Rev A deployment schedule from 3GPP2 C.S0084 standard publishing delay"),
    ("Digital Cinema 4K Projector DCI Standard","2000s","Computing & AI","regulation.trust","Digital Cinema Initiatives DCI 4K specification adoption required studio studio agreement on KDM key delivery mechanism lacked NDA structure"),
    ("HDTV Recording Blu-ray HD DVD Format War","2000s","Computing & AI","regulation.trust","Blu-ray/HD DVD format war required studio alignment without unified copy protection AACS standard agreement before market fragmentation"),
    ("RFID EPC Gen 2 Supply Chain Standard","2000s","Computing & AI","regulation.trust","EPCglobal Gen 2 RFID standard required ISO 18000-63 harmonization not completed before Walmart RFID mandate 2005 creating dual spec"),
    ("WiGig 802.11ad 60GHz Millimeter Wave","2010s","Computing & AI","manufacturing.precision","WiGig 60GHz wireless docking at 7 Gbps range at 3m fell below USB 3.0 practical distance from oxygen absorption and line-of-sight blockage"),
    ("Near Field Communication NFC Payment","2010s","Computing & AI","regulation.trust","NFC mobile payment EMV contactless tokenization required TSP Token Service Provider certification framework not available at Apple Pay launch"),
    ("Li-Fi Optical Wireless LAN Photodetector","2010s","Computing & AI","manufacturing.precision","Li-Fi IEEE 802.11bb optical wireless LAN at 224 Gbps fell outside practical room coverage from photodetector field-of-view restriction"),
    # More environmental/earth science
    ("Underground Coal Gasification UCG Syngas","2010s","Earth & Resources","regulation.trust","UCG subsurface coal gasification groundwater contamination monitoring standard required EPA UIC Class VI well permit not issued for commercial"),
    ("Enhanced Geothermal System EGS Fracture","2020s","Energy","extraction.cost","AltaRock EGS multilateral well fracture shear stimulation transmissivity at 10^-7 m2/s fell below 200°C brine flow economic for 1MW"),
    ("Carbon Black Recovered Pyrolysis Tire","2020s","Manufacturing","regulation.trust","Recovered carbon black rCB ASTM D1765 grade equivalency REACH substance registration lacked ECHA chemical identity for import authorization"),
    ("Municipal Solid Waste Plasma Gasification","2010s","Manufacturing","manufacturing.precision","Alter NRG plasma arc gasification syngas LHV at 5 MJ/Nm3 fell below 7 MJ/Nm3 required for gas engine turbine combined heat power"),
    ("Landfill Gas Purification Biogas to RNG","2020s","Manufacturing","manufacturing.precision","LFG biogas H2S desulfurization to 4ppm fell outside SoCalGas Rule 30 RNG quality from breakthrough at high H2S inlet load"),
    ("Hazardous Waste Cement Kiln Coprocessing","2020s","Manufacturing","regulation.trust","EPA RCRA Part B permit for hazardous waste coprocessing in cement kiln required Class 3 permit modification not approved in 5 states"),
    ("Tire Pyrolysis Oil Fuel Blending","2020s","Manufacturing","regulation.trust","Recycled tire pyrolysis oil specification EN 590 diesel blend required EN 16709 standard not yet published at 10% blend fraction"),
    ("Oil Contaminated Soil Bioremediation Rate","2020s","Earth & Resources","forecasting.uncertainty","Landfarming hydrocarbon TPH bioremediation rate model fell outside ±40% from soil heterogeneity and seasonal temperature variation"),
    ("Radioactive Waste Vitrification Borosilicate","2020s","Manufacturing","manufacturing.precision","Savannah River DWPF HLW borosilicate glass melt rate at 50L/h fell below 100L/h design from cold cap instability at feed rate"),
    ("Industrial Wastewater Zero Liquid Discharge","2020s","Manufacturing","manufacturing.precision","ZLD membrane brine crystallizer falling film evaporator scale formation at 150g/L TDS fell outside 99% water recovery from silica fouling"),
    # More biotech
    ("Phage Therapy Clinical MDR Bacteria","2020s","Manufacturing","regulation.trust","FDA compassionate use phage therapy for ESKAPE MDR infection required IND application for individually prepared cocktail not feasible at bedside"),
    ("Fecal Microbiota Transplant FMT CDiff","2020s","Manufacturing","regulation.trust","FDA IND requirement for FMT CDiff treatment required donor screening GMP manufacturing not established for stool bank before 2023 BLA path"),
    ("CRISPR Diagnostics SHERLOCK Nucleic Acid","2020s","Computing & AI","sensing.observability","SHERLOCK CRISPR-Cas13a lateral flow assay sensitivity at 100 aM fell below RT-PCR gold standard 10 aM for SARS-CoV-2 Ct35 detection"),
    ("Microfluidic Organ Chip Liver Multi Organ","2020s","Manufacturing","manufacturing.precision","Multi-organ-on-chip liver-gut-kidney interconnected TEER barrier integrity at 200 Ω·cm2 fell below Caco-2 monolayer reference for ADME"),
    ("Cell Therapy NK Natural Killer Expanded","2020s","Manufacturing","manufacturing.precision","Ex vivo NK cell expansion to 10^10 NK cells per patient fell below 10^10 dose requirement from feeder cell contamination concerns"),
    ("Tumor Infiltrating Lymphocyte TIL Manufacturing","2020s","Manufacturing","manufacturing.precision","TIL REP rapid expansion protocol at 14 days fell outside 1500-fold expansion target from poor initial tumor fragment digestion yield"),
    ("Allogeneic iPSC Derived Cardiomyocyte","2020s","Manufacturing","manufacturing.precision","iPSC-CM differentiation maturation at 60% cTnI+ cells fell below 90% required for cardiac patch contractile force in infarcted myocardium"),
    ("Mesenchymal Stem Cell Bone Marrow GMP","2020s","Manufacturing","manufacturing.precision","GMP MSC expansion in bioreactor at 10^8 cells/batch fell below 10^9 required per patient from passage-dependent senescence"),
    ("Dendritic Cell Vaccine Monocyte Differentiation","2020s","Manufacturing","manufacturing.precision","Monocyte-derived DC vaccine maturation CD83+ at 70% fell below 90% immunogenic DC threshold from serum lot variability"),
    ("Blood Stem Cell Mobilization G-CSF Apheresis","2020s","Manufacturing","manufacturing.precision","G-CSF CD34+ mobilization at 20 cells/μL fell below 50 cells/μL minimum required for successful leukapheresis collection"),
    # More manufacturing detail
    ("Aluminum Casting Semi-Solid Thixoforming","2020s","Manufacturing","manufacturing.precision","A357 aluminum semi-solid thixoforming globular microstructure solid fraction at 40% fell outside control window from induction heating"),
    ("Squeeze Casting Aluminum MMC Infiltration","2020s","Manufacturing","manufacturing.precision","Al2O3/Al MMC squeeze cast preform infiltration at 80 MPa fell below full density from residual porosity in ceramic preform at 1000°C"),
    ("Friction Stir Welding Titanium Speed","2020s","Manufacturing","manufacturing.precision","FSW Ti-6Al-4V at 100 mm/min spindle load fell above 20 kN tool capability from elevated flow stress causing tool fracture"),
    ("Electromagnetic Forming Aluminum Sheet","2020s","Manufacturing","manufacturing.precision","Electromagnetic pulse forming Al-6061 die radius springback at 5° fell outside ±1° tolerance for structural automotive component"),
    ("Laser Shock Peening Compressive Residual","2020s","Manufacturing","manufacturing.precision","Nd:YAG LSP residual compressive stress in Ti blade at 600MPa fell below -800MPa fatigue extension required for FOD repair certification"),
    ("Electron Beam Welding Titanium Vacuum","2020s","Manufacturing","manufacturing.precision","EB weld Ti-6Al-4V pore count at 5/cm2 fell above NAVISTAR aerospace EB weld class 1 defect limit from beam oscillation instability"),
    ("Inertia Welding Aerospace Disk Forging","2020s","Manufacturing","manufacturing.precision","Inertia weld IN-718 disk interface grain size at ASTM 6 fell outside AMS 5664 inertia weld fatigue test requirement"),
    ("Hot Isostatic Pressing HIP Titanium Cast","2020s","Manufacturing","manufacturing.precision","Ti-6Al-4V HIP densification at 920°C 103MPa residual porosity at 0.1% fell above aerospace castings AMS 2175 acceptance level"),
    ("Ceramic Injection Molding ZrO2 Dental","2020s","Manufacturing","manufacturing.precision","CIM zirconia dental crown debind sintering density at 99.5% relative fell outside ISO 13356 flexural strength for 5Y-PSZ monolith"),
    ("Waterjet Cutting Composite Carbon Fiber","2020s","Manufacturing","manufacturing.precision","AWJ carbon fiber composite laminate delamination at cut edge fell above ASTM D5766 open hole tension test equivalency for aircraft repair"),
    # More misc
    ("Biometric Fingerprint Sensor Wet Dry","2020s","Computing & AI","sensing.observability","Capacitive fingerprint sensor match rate at 99% fell below 99.9% from wet finger ridge distortion in automotive biometric application"),
    ("Implantable RFID NFC Animal Tracking","2010s","Computing & AI","regulation.trust","ISO 11784/11785 RFID animal transponder frequency at 134.2kHz fell outside EU regulation 2016/429 traceability for aquaculture species"),
    ("Satellite Positioning Indoor Navigation","2020s","Computing & AI","sensing.observability","GNSS indoor accuracy at 10m fell below 1m required for warehouse asset tracking from multipath fading in steel structure"),
    ("Smartcard Secure Enclave Microcontroller","2010s","Computing & AI","manufacturing.precision","GlobalPlatform TEE OS isolation from Normal World at 128-bit AES side channel resistance fell below Common Criteria EAL5+ at 180nm"),
    ("Lidar Sensor Snow Fog Degraded Detection","2020s","Computing & AI","sensing.observability","905nm LiDAR snowfall attenuation at >25mm/hr fell below 30m minimum detection range required for highway autonomous emergency braking"),
    ("Millimeter Wave Security Scanner Threat","2020s","Computing & AI","sensing.observability","TSA mmW AIT K-band scanner threat object classification at 90% fell below 95% from non-metallic non-conventional concealment method"),
    ("Passive Millimeter Wave Camera Concealed","2020s","Computing & AI","sensing.observability","Passive MMW standoff imaging thermal contrast at 0.3K fell below 0.1K required for concealed weapon detection at 10m in outdoor"),
    ("Ground Penetrating Radar Utility Mapping","2020s","Earth & Resources","sensing.observability","GPR subsurface utility depth accuracy at ±15cm fell outside ASCE 38-22 SUE Quality Level A 2cm tolerance in clay soil at 1m depth"),
    ("Acoustic Leak Detection Water Pipe Network","2020s","Computing & AI","sensing.observability","Accelerometer pipe network acoustic correlator leak location at ±2m fell outside DMA district meter area ISO 10013 repair dispatch standard"),
    ("Eddy Current Array Pipeline Corrosion Pig","2020s","Earth & Resources","sensing.observability","ECA ILI pig corrosion depth sizing at ±1mm fell outside API 1163 ILI specification level 2 POD for 20% wall loss threshold"),
    # Pharma manufacturing detail
    ("Spray Drying Amorphous Drug Outlet Temp","2020s","Manufacturing","manufacturing.precision","Spray drying amorphous indomethacin outlet temperature at 60°C fell below 70°C glass transition crystallization risk from inlet variability"),
    ("Wet Ball Milling API Particle Size D90","2020s","Manufacturing","manufacturing.precision","Wet ball milling API d90 at 40μm for BCS class II drug fell outside bioavailability threshold from bimodal distribution fines content"),
    ("Capsule Filling Machine Blend Uniformity","2020s","Manufacturing","manufacturing.precision","Capsule filling machine dosator weight uniformity at ±2% RSD fell outside USP <905> acceptance value L1 for 5mg low dose API capsule"),
    ("Film Coating Pan Tablet Weight Gain","2020s","Manufacturing","manufacturing.precision","Tablet film coating pan weight gain uniformity at ±1% fell outside EU GMP Annex 15 process validation acceptance criteria"),
    ("Roller Compaction Ribbon Solid Fraction","2020s","Manufacturing","manufacturing.precision","Dry granulation ribbon solid fraction uniformity at ±5% fell outside NIR PAT real-time monitoring control limit from roll gap flutter"),
    ("Fluid Bed Granulator Moisture Content NIR","2020s","Manufacturing","manufacturing.precision","FBG end-point determination by NIR at ±0.2% LOD fell outside pharmacopeial drying loss equivalency from product temperature gradient"),
    ("Twin Screw Extruder Residence Time HME","2020s","Manufacturing","manufacturing.precision","HME residence time distribution mean at 3min fell outside amorphous dispersion crystallinity control window from feed rate variability"),
    ("Continuous Manufacturing Direct Compress API","2020s","Manufacturing","manufacturing.precision","Direct compression continuous manufacturing blend potency at ±3% RSD at 1mg dose fell outside FDA process validation guideline acceptance"),
    ("Parenteral Manufacturing Aseptic Fill Stopper","2020s","Manufacturing","manufacturing.precision","Lyophilized vial stopper insertion force uniformity at ±5N fell outside semi-stoppered lyophilization nitrogen purge hermetic seal validation"),
    ("Fermentation pH Control DO Cascade Loop","2020s","Manufacturing","manufacturing.precision","CHO cell culture pH control ±0.05 cascade CO2-base fell outside ICH Q10 pharmaceutical quality system continuous process verification limit"),
    # Additional South American/Caribbean
    ("Bolivia Lithium Nationalization Direct Lithium","2020s","Earth & Resources","regulation.trust","YLB Bolivian state lithium direct lithium extraction pilot fell behind JV partner CATL technology transfer blocked by nationalization policy"),
    ("Cuba Biotechnology Recombinant Interferon","2000s","Manufacturing","regulation.trust","CIB Havana recombinant IFN-alpha-2b WHO prequalification required GMP documentation under Cuban regulatory system not recognized by EMA"),
    ("Trinidad LNG Atlantic Train 5 Expansion","2010s","Earth & Resources","extraction.cost","Atlantic LNG Train 5 expansion fell through from Columbus Energy gas supply shortfall at NGC 1B scf/day commitment not deliverable"),
    ("Guyana Stabroek Deep Water Gas Reinjection","2020s","Earth & Resources","extraction.cost","ExxonMobil Stabroek Block flare-gas reinjection compression fell below regulatory zero-flare target from gas-handling capacity gap"),
    ("Dominican Rep Wind Farm Quilvio","2020s","Energy","regulation.trust","CEL RD wind farm PPA tariff under Dominican Resolution SIE-014 required CESPM grid dispatch priority not awarded under energy auction"),
    ("Jamaica Liquefied Natural Gas JISCO Bogue","2020s","Energy","regulation.trust","OPTrust JPS Bogue LNG regasification terminal required Off-take Agreement JPS amendment not completed before Exmar FSRU contract expiry"),
    ("Puerto Rico Grid Microgrids Virtual Power","2020s","Energy","regulation.trust","PREPA distributed energy Virtual Power Plant interconnection required PREB Rule 4.0 filing amendment not adopted post-Maria recovery"),
    ("Panama Canal Expansion Neopanamax Lock","2010s","Transport","manufacturing.precision","ACP Neopanamax lock rolling gate chain link wear rate at 100k transits fell outside maintenance interval from saltwater corrosion rate"),
    ("Costa Rica Reventazon Hydro Run-of-River","2010s","Energy","manufacturing.precision","ICE Reventazon 305MW run-of-river hydro Francis turbine sand erosion at 60g/m3 fell above maintenance threshold for annual inspection"),
    ("Mexico Solar Photovoltaic Oaxaca CEL Cert","2020s","Energy","regulation.trust","SENER CRE CEL Clean Energy Certificate for solar project in Oaxaca required CENACE grid study interconnection queue backlog 3 years"),
    # Central Asia programs
    ("Kazakhstan Wind Energy Shelek Corridor","2020s","Energy","regulation.trust","KEGOC wind interconnection agreement for Shelek corridor 1000MW required tariff cap revision not granted by Energy Ministry for PPA"),
    ("Mongolia Oyu Tolgoi Underground Mine","2020s","Earth & Resources","extraction.cost","Rio Tinto Oyu Tolgoi Panel 0 underground block cave sublevel drawbell establishment fell 18 months behind from geotechnical cave propagation"),
    ("Kyrgyzstan Kambar-Ata 2 Dam Hydro","2010s","Energy","regulation.trust","Kyrgyzenergo Kambar-Ata 2 HPP financing required Eurasian Development Bank EIA board approval not completed from riparian dispute"),
    ("Tajikistan Rogun Dam 1200MW HPP","2010s","Energy","regulation.trust","OJSC Rogun hydropower plant 335m high earth-rock dam required WB independent panel conflict assessment not completed from Uzbekistan objection"),
    ("Turkmenistan Gas Flaring Zero Upstream","2020s","Earth & Resources","regulation.trust","TNGC Turkmenistan gas flaring reduction fell outside World Bank GGFR 2030 target from absence of domestic gas infrastructure investment"),
    ("Uzbekistan Mazar Wind Farm Navoi","2020s","Energy","regulation.trust","UzWECO wind farm 500MW Navoi required updated power sector law on independent power producers not passed by Uzbek parliament by 2022"),
    ("Azerbaijan Garadagh Solar 230MW","2020s","Energy","regulation.trust","ACWA Garadagh Solar PPA required MENR state grid connection offtake guaranteed schedule amendment not issued before financial close"),
    ("Armenia Nuclear Metsamor NPP Life Extend","2020s","Energy","regulation.trust","ANPP unit 2 Metsamor VVER-440 life extension required IAEA safety peer review findings implementation not completed by 2026 cutoff"),
    ("Georgia Wind Meskheti High Altitude Farm","2020s","Energy","regulation.trust","Renewable Georgia wind farm Meskheti Highlands PPA required ESCO GSE balancing mechanism not approved for wind intermittency compensation"),
    ("Azerbaijan Absheron Gas Field Offshore","2020s","Earth & Resources","extraction.cost","bp Azerbaijan Absheron deep natural gas field HPHT well completion at 7000m depth required sour gas H2S completion technique not qualified"),
    # Additional marine biology and ecology
    ("Salmon Migration Dam Fish Passage Ladder","2010s","Earth & Resources","regulation.trust","FERC relicensing Elwha Dam fish passage redesign required tribal consultation under NHPA Section 106 not completed before dam removal"),
    ("Bioaccumulation PFAS Marine Mammal Blubber","2020s","Earth & Resources","sensing.observability","PFOS marine mammal tissue concentration bioaccumulation factor 10^5 fell outside NOAA 2023 revised toxicity threshold for polar bear"),
    ("Seabird Bycatch Longline Fishery Mitigation","2010s","Earth & Resources","regulation.trust","CCAMLR albatross bycatch mitigation tori line standard required IMO fishing vessel equipment regulation not adopted by flag states"),
    ("Coral Bleaching Thermal Alert NOAA DHW","2020s","Earth & Resources","forecasting.uncertainty","NOAA Degree Heating Week prediction 4-month ahead bleaching alert fell outside ±1 DHW accuracy from MJO SST teleconnection error"),
    ("Sea Turtle Population Recovery Nesting","2020s","Earth & Resources","forecasting.uncertainty","Loggerhead sea turtle nesting population recovery model fell outside 10% from climate-driven nest temperature sex ratio distortion"),
    ("Microplastic Ingestion Zooplankton Trophic","2020s","Earth & Resources","sensing.observability","Copepod microplastic ingestion quantification by FTIR fell outside 20% mass equivalent comparison from particle size distribution bias"),
    ("Deep Sea Vent Carbon Flux Export","2020s","Earth & Resources","sensing.observability","Hydrothermal vent organic carbon flux sediment trap at 3000m fell outside ±30% LOCS carbon pump model from particle remineralization"),
    ("Invasive Species eDNA Early Detection Port","2020s","Earth & Resources","sensing.observability","Port arrival ballast water eDNA metabarcoding invasive species detection at 100 cells/L fell below morphological inspection equivalency"),
    ("Whale Acoustic Migration Passive Sonar","2020s","Earth & Resources","sensing.observability","Passive acoustic monitor blue whale migration track localization at 50km fell below 20km range from noise floor in shipping lane"),
    ("Seagrass Carbon Sequestration Blue Carbon","2020s","Earth & Resources","sensing.observability","Seagrass meadow belowground carbon stock measurement by sediment core fell outside ±25% IPCC Tier 1 default value for VCS project"),
    # Additional energy storage and grid
    ("Compressed Hydrogen 700bar Type 4 Tank","2020s","Transport","manufacturing.precision","Type IV carbon fiber 700bar H2 tank after 5000 fill cycles fell below 90% burst pressure retention from liner permeation fatigue"),
    ("Ammonia Cracker Onboard Fuel Cell Truck","2020s","Transport","manufacturing.precision","Ruthenium ammonia cracker at 400°C NH3 residual at 0.5ppm fell above PEM fuel cell 0.1ppm tolerance from desorption at low temp"),
    ("Liquid Organic Hydrogen Carrier LOHC Dehydrog","2020s","Energy","manufacturing.precision","Dibenzyltoluene LOHC dehydrogenation heat duty at 330°C fell outside H2 release efficiency from catalyst deactivation at 500h"),
    ("Power to Gas Electrolysis Methanation","2020s","Energy","manufacturing.precision","Power-to-methane Sabatier CO2+H2 reactor CO2 conversion at 99% fell below natural gas grid 97% CH4 injection specification"),
    ("Grid Forming Inverter Virtual Oscillator","2020s","Energy","autonomy.control","Virtual oscillator grid-forming inverter synchronization stability at SCR<2 fell outside IEEE 1547.1 performance evaluation test condition"),
    ("Battery Management System SOH Estimation","2020s","Energy","computing.cost","Kalman filter BMS state-of-health estimation at ±3% after 500 cycles fell outside OEM warranty degradation trigger from temperature drift"),
    ("Offshore Wind Turbine Foundation Monopile","2020s","Energy","manufacturing.precision","Monopile driven at 50m water depth 10m diameter fall pipe rock installation tolerances fell outside SCOUR DNV-ST-0437 protection spec"),
    ("Large Wind Turbine Blade Spar Carbon","2020s","Energy","manufacturing.precision","Carbon spar cap VARTM infusion in 115m blade fell outside fiber volume fraction 58% ±2% from resin flow front waviness"),
    ("Floating Offshore Wind Spar Buoy Hull","2020s","Energy","manufacturing.precision","Equinor Hywind spar buoy concrete ballast dry weight uncertainty at ±50t fell outside metacentric height GZ curve stability tolerance"),
    ("Nuclear Fuel Rod Cladding Zircaloy Creep","2020s","Energy","material.limits","Zircaloy-4 PWR fuel rod creep ductility post-irradiation at 800°C fell below 1% threshold for LOCA ballooning criterion in NRC-reviewed DBA"),
    # Final push - diverse topics
    ("Animal Feed Antibiotic Resistance WHO One Health","2020s","Earth & Resources","regulation.trust","WHO AWaRe antibiotic stewardship required animal feed antibiotic restrictions not adopted in 60% of LMIC without veterinary AMR surveillance"),
    ("Gene Drive Malaria Mosquito Anopheles Wild","2020s","Earth & Resources","regulation.trust","DARPA Safe Genes gene drive Anopheles release required CBD Protocol UN environmental risk framework not established for transboundary spread"),
    ("Biocontrol Classical Agent Release EPA","2020s","Earth & Resources","regulation.trust","USDA APHIS Biological Control Safety Framework for exotic parasitoid release required EPA FIFRA exemption not granted for Vespa mandarinia"),
    ("Seed Treatment Neonicotinoid Systemic Bee","2010s","Earth & Resources","regulation.trust","EPA FIFRA neonicotinoid seed treatment reregistration required colony collapse disorder risk assessment not completed for thiamethoxam"),
    ("Carbon Dioxide Removal Ocean Iron Fertilization","2020s","Earth & Resources","regulation.trust","London Protocol ocean iron fertilization CDR regulation required Assessment Framework for Scientific Research not finalized by IMO GESAMP"),
    ("Aquifer Storage Recovery ASR Treated Water","2020s","Earth & Resources","regulation.trust","EPA UIC Class V aquifer storage recovery well permit required state primacy program not adopted for treated surface water injection"),
    ("Groundwater Replenishment Direct Potable Reuse","2020s","Earth & Resources","regulation.trust","California DDW Title 22 direct potable reuse regulation promulgation required stakeholder public notification standard not finalized by 2023"),
    ("Atmospheric Water Generation Solar AWG","2020s","Energy","energy.density","Solar-powered MOF atmospheric water harvester at 5 L/day at 30% RH fell below 10 L/day required for rural household drinking water"),
    ("Fog Collection Mesh Desert Water Supply","2020s","Earth & Resources","manufacturing.precision","Stainless steel woven mesh fog collection efficiency at 25% fell below 35% required for coastal Chile community water supply model"),
    ("Biochar Cookstove Carbon Credit LCA","2020s","Earth & Resources","regulation.trust","Gold Standard cookstove biochar carbon credit required lifecycle assessment boundary not defined for biogenic CO2 permanence by CDM methodology"),
    # More electronics/display
    ("OLED Rollable Display Flexible Panel Hinge","2020s","Computing & AI","manufacturing.precision","LG OLED rollable TV display film adhesion peel strength at 0.5N/cm fell below 90°-peel test equivalent for 100,000 roll cycle endurance"),
    ("Mini LED Local Dimming Zone HDR Precision","2020s","Computing & AI","manufacturing.precision","Mini-LED TV local dimming zone halo artifact at 10000:1 contrast fell outside VESA DisplayHDR 1000 certification performance specification"),
    ("Quantum Dot Enhancement Film QD-CF TV","2020s","Computing & AI","manufacturing.precision","QD enhancement film CdSe photoluminescence quantum yield at 90% fell below color gamut Rec. 2020 compliance from green-red re-absorption"),
    ("Stretchable Electronics Serpentine Interconnect","2020s","Materials & Chem","material.limits","Serpentine Cu interconnect on Ecoflex elastomer at 100% strain fell below 1000 cycle fatigue from crack initiation at serpentine"),
    ("Electrospun Nanofiber Filter PM2.5 Air","2020s","Manufacturing","manufacturing.precision","Electrospun PAN filter ASHRAE 52.2 MERV-15 at 0.3μm filtration fell below 85% efficiency from fiber diameter uniformity variation"),
    ("Smart Textile Conductive Fiber Sensor Wash","2020s","Materials & Chem","material.limits","Silver-coated nylon conductive yarn resistance at 10Ω/cm rose above 1kΩ/cm after 50 laundering cycles from fiber breakage"),
    ("Paper Based Diagnostic Lateral Flow Quant","2020s","Computing & AI","sensing.observability","Quantitative lateral flow reader CRP concentration accuracy at ±20% fell outside point-of-care CRP instrument Roche CARDIAC equivalency"),
    ("Printed Electronics Gravure Roll to Roll","2020s","Computing & AI","manufacturing.precision","Gravure printed silver ink line width at 30μm fell outside RFID antenna impedance specification from ink viscosity printing speed interaction"),
    ("Aerosol Jet Printed Antenna 5G mmW","2020s","Computing & AI","manufacturing.precision","Aerosol jet Ag antenna gain at 28GHz fell 3dB below photoetch reference from edge roughness at 10μm conductor width"),
    ("Inkjet Dispensed Solder Paste SMT","2020s","Manufacturing","manufacturing.precision","Inkjet solder paste deposition volume uniformity at ±5% fell outside IPC-7525 Stencil Design Guide aperture equivalent for 01005 components"),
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
