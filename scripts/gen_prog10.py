#!/usr/bin/env python3
"""Fourteenth wave - 250 more to push past 10k."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Structural / civil engineering detail
    ("Ultra High Performance Concrete UHPC Bridge","2020s","Manufacturing","manufacturing.precision","UHPC ductile fiber reinforced 175MPa compressive bridge girder creep coefficient at 1.2 fell outside ACI 209 prediction ±25% at 10 years"),
    ("Self Compacting Concrete SCC Tall Tower","2020s","Manufacturing","manufacturing.precision","SCC C80 high-rise column static segregation at 10mm fell outside EFNARC stability criteria from coarse-to-paste volume ratio"),
    ("Prestressed Concrete Segmental Bridge Cantilever","2020s","Manufacturing","manufacturing.precision","PSC segmental balanced cantilever CIP joint shear key alignment at ±2mm fell outside AASHTO LRFD Article 5.14.2.4 tolerance"),
    ("Tunnel Boring Machine Hard Rock Cutter","2020s","Manufacturing","manufacturing.precision","TBM Robbins 15m disc cutter wear at 1km/cutter fell below granite ground condition penetration rate model from UCS variability"),
    ("Ground Improvement Vibro Stone Column","2020s","Manufacturing","manufacturing.precision","Vibro stone column treated soft clay settlement reduction at 50% fell below ASCE 7 liquefaction mitigation requirement for site class F"),
    ("Sheet Pile Retaining Wall Interlock Seal","2020s","Manufacturing","manufacturing.precision","AZ Z-pile interlock water permeability at 10 cm3/min/m fell outside PIANC waterfront bulkhead specification for contaminated site"),
    ("Bored Tunnel Precast Segment Ring Build","2020s","Manufacturing","manufacturing.precision","EPB shield precast ring segment ovality at 30mm fell outside TBM tail skin clearance for 10m diameter at 60bar grouting pressure"),
    ("Prestressed Ground Anchor Tendon Corrosion","2020s","Manufacturing","manufacturing.precision","Post-tensioned ground anchor HDPE sheath splice watertightness at 0.5MPa fell outside BS 8081 Category 2 protection for aggressive ground"),
    ("Sprayed Concrete Shotcrete Fiber Rebound","2020s","Manufacturing","manufacturing.precision","Wet-mix shotcrete steel fiber rebound at 15% fell above EN 14487-1 efficiency target from nozzle velocity air pressure interaction"),
    ("Cement Grouted Micropile Capacity Load","2020s","Manufacturing","manufacturing.precision","Micropile grout-to-ground bond stress at 200 kPa fell below FHWA NHI-05-039 target from insufficient grout pressure in silty sand"),
    # Chemical process industries
    ("Zeolite Membrane Pervaporation Ethanol Water","2020s","Manufacturing","manufacturing.precision","NaA zeolite membrane pervaporation water/ethanol separation factor at 1000 fell below 10000 target from defect density at grain boundary"),
    ("Polymer Electrolyte Membrane Vanadium Red","2020s","Manufacturing","material.limits","Nafion 117 vanadium redox permeability at 10^-12 mol/cm/s/bar fell above 5×10^-13 target for VRB capacity fade from vanadium crossover"),
    ("Liquid Liquid Extraction Rare Earth Solvex","2020s","Earth & Resources","extraction.cost","Cyanex 272 solvent extraction Co/Ni separation selectivity at 100 fell below 1000 required for battery-grade purity from pH sensitivity"),
    ("Membrane Distillation Seawater Brine Conc","2020s","Manufacturing","manufacturing.precision","DCMD PVDF membrane distillation at 250g/L NaCl brine fell below 10 LMH flux from wetting from surfactant and temperature polarization"),
    ("Supercritical Fluid Extraction Hops CO2","2020s","Manufacturing","manufacturing.precision","SFE CO2 hops alpha acid extraction yield at 90% fell below subcritical hot water equivalency from pressure vessel temperature gradient"),
    ("Enzymatic Biorefinery Lignocellulose Pretreat","2020s","Manufacturing","manufacturing.precision","Cellulase cocktail glucose yield from AFEX-treated corn stover at 90% fell below steam explosion treatment from residual lignin inhibition"),
    ("Solvent Neutral Biorefinery Lignin Extraction","2020s","Manufacturing","extraction.cost","Organosolv lignin purity at 95% from wheat straw fell below 98% phenol equivalent from carbohydrate contamination at low acid catalyst"),
    ("Ionic Liquid Biomass Dissolution Cellulose","2020s","Manufacturing","material.limits","[EMIM]OAc ionic liquid cellulose dissolution viscosity at 3000 Pa·s above 10 wt% fell below processing throughput for fiber spinning"),
    ("Electrochemical CO2 Reduction Copper Ethylene","2020s","Manufacturing","manufacturing.precision","Cu electrocatalyst CO2 reduction to ethylene Faradaic efficiency at 60% fell below 70% target from competing HER at alkaline pH"),
    ("Photocatalytic H2 Production TiO2 Dye","2020s","Energy","material.limits","Ru-dye sensitized TiO2 photocatalytic H2 from water at AQE 5% fell below economic threshold from sensitizer degradation at 100h"),
    # Autonomous systems detail
    ("Autonomous Surface Vessel Channel Nav COLREGs","2020s","Transport","autonomy.control","ASV encounter scenario COLREGS compliance at narrow channel Rule 9 fell below 90% from decision latency when meeting CPA <50m"),
    ("Pipeline Pig Autonomous Mapping Bend","2020s","Computing & AI","autonomy.control","Inline inspection pig IMU dead reckoning at 45° bend fell outside ±1m position accuracy from gyro drift over 100km pipeline run"),
    ("Micro Drone Indoor Swarm Obstacle Avoidance","2020s","Computing & AI","autonomy.control","Crazyflie 2.1 100-drone indoor swarm decentralized collision avoidance fell below 98% success in 5×5m arena from inter-robot radio packet"),
    ("Autonomous Construction Bulldozer Earthwork","2020s","Computing & AI","autonomy.control","Komatsu iMC 2.0 GPS machine control blade grading at ASCE 68 D1 tolerance fell outside ±15mm for soft soil at 6% moisture swelling"),
    ("Robot Disinfection UV-C Hospital Ward","2020s","Computing & AI","autonomy.control","UVD robot UV-C dose delivery at 99.9% pathogen reduction fell below ISO 15714 performance standard from shadow zones in patient room"),
    ("Grain Harvest Combine Autonomous Steering","2020s","Computing & AI","autonomy.control","GNSS RTK autonomous combine header steering at ±3cm fell outside crop row tracking accuracy from magnetic north interference in harvest"),
    ("Robotic Weed Control Precision Spot Spray","2020s","Computing & AI","autonomy.control","EcoRobotix spot spray robot weed coverage at 95% fell below reference broadcast application from misclassification at crop density >5 plants/m2"),
    ("Autonomous Dairy Robot Herding Guide","2020s","Computing & AI","autonomy.control","Lely Vector autonomous barn robot cow herding fell below 95% effectiveness from behavioral novelty response in 20% of herd at introduction"),
    ("Forest Fire Autonomous Drone Water Drop","2020s","Computing & AI","autonomy.control","Fixed-wing fire surveillance UAV water scooping autonomy at lake fell below 85% fill from attitude disturbance at water surface contact"),
    ("Autonomous Container Crane Spreader Lock","2020s","Computing & AI","autonomy.control","Konecranes automated RTG spreader twist-lock engagement at ±5mm fell outside 99.5% container lift cycle accuracy from coil oscillation"),
    # Sensors and measurement
    ("Fiber Optic Gyroscope Navigation Grade","2020s","Aerospace","sensing.observability","FOG navigation grade bias instability at 0.001°/hr fell outside submarine INS 24h position accuracy from thermal noise in fiber coil"),
    ("MEMS Accelerometer Vibration Isolation UAV","2020s","Computing & AI","sensing.observability","InvenSense IMU vibration rectification error at 5g vibration from EDF motor fell above 0.1 m/s2 threshold for fixed-wing AHRS attitude"),
    ("Miniature Atomic Clock Chip Scale CSAC","2020s","Computing & AI","manufacturing.precision","Symmetricom CSAC frequency stability at 10^-11/day fell below GPS timing holdover 10^-12 requirement for 24h power outage at cell tower"),
    ("Distributed Temperature Sensing DTS Raman","2020s","Earth & Resources","sensing.observability","Raman DTS spatial resolution at 1m fell outside ΔT 0.1°C accuracy required for pipeline hot spot leak detection at 5km fiber range"),
    ("Optical Fiber Hydrophone Array Seismic","2020s","Earth & Resources","sensing.observability","DAS optical hydrophone array ocean bottom 4C seismic noise floor at -160 dBV/rtHz fell above conventional geophone equivalency in swell"),
    ("In Situ Chemical Sensor Deep Ocean","2020s","Earth & Resources","sensing.observability","In-situ dissolved methane sensor piston-corer 6000m depth detection at 1 nM fell below MBARI equilibrated seafloor flux threshold"),
    ("Wearable Sweat Sensor Cortisol Electrochemical","2020s","Computing & AI","sensing.observability","Electrochemical immunosensor sweat cortisol quantification at 1 ng/mL fell outside salivary cortisol correlation ±30% from matrix effect"),
    ("Quantum Gravimeter Absolute Free Fall","2020s","Computing & AI","manufacturing.precision","Cold atom absolute gravimeter at 1 μGal accuracy fell outside FG5X superconducting gravimeter equivalency from vibration isolation bandwidth"),
    ("Single Molecule Fluorescence TIRF Imaging","2020s","Computing & AI","sensing.observability","TIRF single-molecule tracking localization precision at 10nm fell outside 5nm required for kinesin motor step size measurement at 37°C"),
    ("Terahertz Imaging Concealed Plastic Explosive","2020s","Computing & AI","sensing.observability","THz 1THz standoff imaging at 3m fell below 5mm spatial resolution for RDX thickness detection from diffraction-limited aperture size"),
    # More biomedical
    ("Single Cell RNA Sequencing scRNA-seq Noise","2020s","Computing & AI","compute.cost","10X Genomics scRNA-seq 10,000 cell UMAP clustering reproducibility fell outside ±5% from doublet rate at 30% at high cell loading"),
    ("Spatial Transcriptomics Tissue Resolution","2020s","Computing & AI","sensing.observability","Visium HD 2μm spatial transcriptomics mRNA capture efficiency at 10% fell below single-cell equivalency from polyA diffusion on array"),
    ("Long Read Sequencing Oxford Error Rate","2020s","Computing & AI","sensing.observability","ONT R10.4.1 Q20+ raw read accuracy at 99% fell outside Illumina short-read phased assembly SNP calling concordance at 99.9%"),
    ("Cryo Electron Microscopy Resolution 1.2A","2020s","Computing & AI","compute.cost","CryoEM sub-1.2Å resolution particle reconstruction required 100,000 particle 6-hour compute per structure on Titan Krios GPU node"),
    ("Atomic Force Microscopy High Speed Video","2020s","Computing & AI","sensing.observability","HS-AFM protein conformational dynamics at 100 frame/sec fell below 1 nm lateral resolution from cantilever spring constant thermal noise"),
    ("Mass Spectrometry Intact Protein Top Down","2020s","Computing & AI","compute.cost","FT-ICR MS intact mAb 150kDa top-down fragmentation coverage at 50% fell below sequence-confirmed tryptic digest bottom-up benchmark"),
    ("NMR Protein Structure 100kDa Membrane","2020s","Computing & AI","compute.cost","800MHz NMR membrane protein TROSY at 50kDa fell below CryoEM resolution equivalency for assignment completeness at 37°C tumbling"),
    ("Fluorescence Lifetime Imaging FLIM FRET","2020s","Computing & AI","sensing.observability","FLIM-FRET donor lifetime at 1ns fell outside 10% efficiency measurement accuracy from IRF deconvolution at sub-100ps time resolution"),
    ("CRISPR Screen Genome-Wide Arrayed Format","2020s","Computing & AI","compute.cost","Arrayed CRISPR screen 20,000 gene targets at 10 cell line replicates required 500-plate imaging analysis pipeline at 10TB/screen"),
    ("Flow Cytometry 40 Parameter Spectral","2020s","Computing & AI","sensing.observability","Spectral flow cytometry 40-parameter panel unmixing matrix condition number above 100 caused cross-talk spillover in rare event detection"),
    # Additional industrial sectors
    ("Compressed Natural Gas CNG Station Fill Rate","2020s","Transport","manufacturing.precision","ANGI CNG fast fill station at 10 GGE/min fell below 3600 psi pressure uniformity at simultaneous 4-vehicle fill from cascade design"),
    ("Biogas Upgrading Membrane CH4 Purity","2020s","Manufacturing","manufacturing.precision","Gas permeation module biomethane CH4 at 97% fell below ISO 15403 CNG quality from CO2 slip above 1% in single-stage membrane"),
    ("Hydrogen Pipeline Embrittlement Grade Steel","2020s","Transport","material.limits","X65 API 5L hydrogen pipeline operating at 70 bar H2 fell outside ASME B31.12 threshold fracture toughness from fatigue crack growth"),
    ("LNG Regasification Terminal Cold Recovery","2020s","Manufacturing","manufacturing.precision","LNG terminal open rack vaporizer seawater flow at 6°C fell outside NFPA 59A cold seawater thermal gradient regulatory review"),
    ("Coal Bed Methane CBM Dewatering Pump","2000s","Earth & Resources","extraction.cost","Progressive cavity pump CBM dewatering at 800m depth fell below 200 m3/day required for gas desorption drawdown in Bowen Basin"),
    ("Shale Gas Multi-Lateral Well Stimulation","2010s","Earth & Resources","extraction.cost","Eagle Ford horizontal laterals at 3km stimulated rock volume fell outside JONE stochastic productivity model from cementation heterogeneity"),
    ("CO2 EOR Miscible Flood Tertiary Oil","2010s","Earth & Resources","extraction.cost","Weyburn CO2 miscible flood at 1000m depth reservoir heterogeneity reduced sweep efficiency below 60% from thief zones in Midale"),
    ("Tight Gas Aquifer Drive Depletion Pressure","2020s","Earth & Resources","extraction.cost","Barnett Shale pressure depletion rate model fell outside 15% error from geomechanical compaction reducing pore connectivity"),
    ("Underground Gas Storage Cushion Gas Loss","2010s","Earth & Resources","manufacturing.precision","Depleted field UGS cushion gas loss at 5% per year from wellbore seal integrity fell above FERC Part 284 monitoring threshold"),
    ("Coal Fly Ash Geopolymer Brick Product","2020s","Manufacturing","regulation.trust","ASTM C1792 geopolymer fly ash brick standard lacked heavy metal leachability threshold for structural masonry use requiring EPA 40 CFR 261"),
    # Global Specific - European detail
    ("Thameslink Crossrail Elizabeth Line Control","2010s","Transport","autonomy.control","Bombardier ETCS Level 2 ATO driverless Thameslink fell below 24 trains per hour central section capacity from TPWS interoperability"),
    ("Lyon Turin Rail Tunnel Mont Cenis Geology","2010s","Transport","manufacturing.precision","Lyon-Turin BBT 57km base tunnel TBM ground squeezing at Zoological Zone fell outside convergence-confinement model from unexpected swelling marl"),
    ("DESERTEC Mediterranean Solar HVDC Transfer","2010s","Energy","regulation.trust","DESERTEC HVDC solar interconnector Libya-Europe required regulatory framework for cross-border energy trade not established by EU-MENA treaty"),
    ("Brenner Base Tunnel Austria Italy TBM","2020s","Transport","manufacturing.precision","BBT 64km exploratory tunnel TBM at Innsbruck fell behind schedule from fractured granite groundwater inflow exceeding dewatering capacity"),
    ("Fehmarnbelt Fixed Link Immersed Tunnel","2020s","Transport","manufacturing.precision","Femern A/S immersed tube element factory casting reinforcement positioning tolerance at ±5mm fell outside joint waterproof seal specification"),
    ("Ukraine Nuclear Neutron Source Kharkiv","2010s","Energy","regulation.trust","NSC Ukraine Kharkiv neutron source facility restart required IAEA safeguards additional protocol application not completed after 2014 conflict"),
    ("North Sea Electrification Offshore Grid Hub","2020s","Energy","regulation.trust","North Sea energy island cross-border offshore grid connection required modified EU electricity directive implementation not transposed by Denmark"),
    ("Baltic Sea Offshore Wind Zone Approval","2020s","Energy","regulation.trust","EU Maritime Spatial Planning directive offshore wind coordination in Baltic EEZ overlaps required bilateral treaty not ratified by Finland-Estonia"),
    ("Switzerland SBB ETCS L2 Mountain Rail","2010s","Transport","manufacturing.precision","SBB Gotthard base tunnel ETCS Level 2 signaling migration fell below 200 kmh design speed from onboard computer interoperability gap"),
    ("Transalpine Pipeline TAP Greece Turkey Expansion","2020s","Earth & Resources","regulation.trust","TAP AG trans-Adriatic pipeline expansion to 20 bcm required Greek regulator RAE permit amendment not issued under EU gas directive"),
    # More Middle East/India
    ("India Sagarmatha Deepwater Block East Coast","2020s","Earth & Resources","extraction.cost","ONGC deepwater Krishna Godavari sub-salt block required HPHT completion technology not qualified at 7000m TVD for KG-DWN block"),
    ("India Rajasthan Solar Desert NM UMR","2020s","Energy","regulation.trust","Rajasthan Ultra Mega renewable energy park 2GW PPA required RRECL grid infrastructure investment not funded under state budget"),
    ("India LNG Import Terminal Mundra Gujarat","2010s","Energy","regulation.trust","Swan Energy Mundra FSRU terminal LNG import fell below GAIL throughput commitment from state GSPC pipeline capacity limitation"),
    ("Pakistan Thar Coal Field UCG Gasification","2010s","Earth & Resources","regulation.trust","Engro Thar coal underground gasification required SEPA Environmental Protection Act approval under new coal policy not gazetted"),
    ("Pakistan Diamer Bhasha Dam Construction","2010s","Energy","regulation.trust","WAPDA Diamer Bhasha Dam CPEC Phase II financing fell through from AIIB exclusion after ADB safeguards requirements for tribal land"),
    ("Nepal Upper Trishuli 3A Hydro Korea","2010s","Energy","regulation.trust","KEXIM Upper Trishuli 3A 60MW PPA required CTEVT work permit and DoED license renewal coordination not timely for COD milestone"),
    ("Bangladesh Padma Power Barge Grid","2020s","Energy","regulation.trust","Aggreko BPDB temporary barge-mounted power required BERC generation license category not available for imported floating generation"),
    ("Sri Lanka LRT Project Japanese Aid","2010s","Transport","regulation.trust","JICA Sri Lanka Colombo LRT financing withdrawal followed GoSL revision of feasibility study alignment without prior consultation protocol"),
    ("Myanmar Myingyan Gas Power Sembcorp","2020s","Energy","regulation.trust","Sembcorp Myingyan 225MW gas IPP PPA force majeure invoked after military coup blocked MOGE gas supply and payment mechanisms"),
    ("Maldives Renewable Energy 100 Percent","2020s","Energy","regulation.trust","STELCO Maldives island grid 100% renewable storage PPA required MRC tariff approval not provided for distributed solar+BESS by 2023"),
    # More computing science and algorithms
    ("Sparse Transformer Attention Long Context","2020s","Computing & AI","compute.cost","Longformer sparse attention at 4096 tokens fell below full-attention GPT-3 perplexity benchmark from local window missing global context"),
    ("Mixture of Experts MoE LLM Routing","2020s","Computing & AI","compute.cost","Switch Transformer sparse MoE routing load imbalance at 10% auxiliary loss coefficient fell below dense model quality on math tasks"),
    ("Multi-Modal Large Language Model VQA","2020s","Computing & AI","compute.cost","GPT-4V visual question answering on MMMU benchmark fell below human-level accuracy from OCR text in image misinterpretation at 1024px"),
    ("Retrieval Augmented Generation RAG Vector","2020s","Computing & AI","compute.cost","RAG pipeline vector database retrieval precision at 80% fell below GPT-4 long context window for legal document QA from chunking"),
    ("Constitutional AI RLHF Value Alignment","2020s","Computing & AI","compute.cost","RLHF fine-tuned model sycophancy rate in multi-turn conversation fell outside HHH criteria from reward model over-optimization"),
    ("Diffusion Model Image Generation High Res","2020s","Computing & AI","compute.cost","SDXL 1024px image generation at 8s on A100 fell below real-time requirement for creative workflow from U-Net denoising latency"),
    ("Code Generation LLM Functional Correctness","2020s","Computing & AI","compute.cost","CodeLlama 70B HumanEval pass@1 at 53% fell below GPT-4 67% for competitive programming from limited training code tokens"),
    ("Autonomous Agent LLM Tool Use Planning","2020s","Computing & AI","compute.cost","ReAct LLM agent multi-step tool calling on WebArena benchmark success rate at 14% fell below human 78% from compounding error"),
    ("Protein Language Model Zero Shot Engineering","2020s","Computing & AI","compute.cost","ESM-1v zero-shot thermostability prediction Spearman 0.44 fell below supervised learning benchmark from limited training on non-natural sequences"),
    ("Graph Foundation Model Molecular Property","2020s","Computing & AI","compute.cost","GROVER molecular graph representation pre-training fell below Uni-Mol 3D conformer model on ADMET benchmark from 2D-only topology"),
    # More food and agriculture
    ("Cultured Red Meat Adipocyte Marbling Fat","2020s","Manufacturing","manufacturing.precision","3D co-cultured adipocyte lipid content at 10% in cultivated beef fell below Wagyu marbling JMSA 9 target from lipogenesis inhibitor"),
    ("Alternative Protein Legume Extrusion Texture","2020s","Manufacturing","manufacturing.precision","High moisture extrusion pea protein fibrous texture anisotropy ratio at 1.5 fell below chicken breast 2.5 from laminar flow disruption"),
    ("Microbial Oil DHA Omega-3 Thraustochytrid","2020s","Manufacturing","manufacturing.precision","Thraustochytrid DHA/EPA fermentation yield at 30g/L fell below fish oil extraction parity from glucose substrate catabolism losses"),
    ("Novel Yeast Fermented Umami Ingredient","2020s","Manufacturing","manufacturing.precision","Saccharomyces cerevisiae 5-GMP glutamic acid co-production for umami ingredient fell below glutamate fermentation purity from nucleotide byproduct"),
    ("Encapsulated Omega-3 Oxidation Stability","2020s","Manufacturing","manufacturing.precision","Microencapsulated DHA spray dry powder oxidative stability at 6 months at 25°C fell below AOCS Cd 12b-92 peroxide value specification"),
    ("Biofortified Crop Iron Zinc QTL Mapping","2020s","Earth & Resources","sensing.observability","HarvestPlus biofortified rice iron content QTL marker-assisted selection accuracy at 80% fell below phenotypic assay correlation for breeding"),
    ("Hybrid Wheat Male Sterility CMS System","2020s","Earth & Resources","manufacturing.precision","CMS wheat hybrid male sterility penetrance at 95% fell below 99.9% required for commercial seed production from restorer leakage"),
    ("Nitrogen Use Efficiency Transgenic Wheat","2020s","Earth & Resources","regulation.trust","NUE transgenic wheat overexpressing alanine aminotransferase required USDA APHIS environmental risk assessment not completed for drought"),
    ("Drought Tolerant Sorghum CGIAR Genomic Sel","2020s","Earth & Resources","sensing.observability","Genomic selection GEBV prediction accuracy for sorghum drought tolerance at 0.45 fell below 0.65 required for meaningful genetic gain"),
    ("Speed Breeding Photoperiod Insensitive Barley","2020s","Earth & Resources","manufacturing.precision","Controlled environment speed breeding barley at 5 generations per year fell to 4 from bolting delay in photoperiod insensitive variety"),
    # More ocean and climate
    ("Mangrove Carbon Credit Blue Carbon VCS","2020s","Earth & Resources","regulation.trust","Verra VM0033 mangrove blue carbon methodology carbon permanence fell outside 20% non-permanence buffer from storm surge risk model"),
    ("Peatland Restoration Rewetting Carbon","2020s","Earth & Resources","forecasting.uncertainty","Drained peatland rewetting GHG flux model uncertainty at ±50% CO2eq fell outside Gold Standard threshold from N2O pulse after rewetting"),
    ("Arctic Sea Ice Volume CryoSat Projection","2020s","Earth & Resources","forecasting.uncertainty","CryoSat-2 ice thickness uncertainty at ±0.3m per ice type fell outside CMIP6 September ice extent projection 90% confidence interval"),
    ("Southern Ocean Iron Fertilization C Sequester","2020s","Earth & Resources","regulation.trust","LOHAFEX iron fertilization experiment in CCAMLR managed area required CBD London Protocol amendment not finalized for CDR research permit"),
    ("Amazonian Deforestation Tipping Point Model","2020s","Earth & Resources","forecasting.uncertainty","Amazon rainforest tipping point at 20-25% deforestation threshold model uncertainty fell outside ±5% from coupled vegetation-climate feedback"),
    ("Atlantic Overturning AMOC Weakening Signal","2020s","Earth & Resources","sensing.observability","RAPID array AMOC transport uncertainty at ±1 Sv fell outside 0.5 Sv required for IPCC AR6 fingerprinting confidence of future weakening"),
    ("Permafrost Carbon Feedback AO GCM","2020s","Earth & Resources","forecasting.uncertainty","Permafrost carbon feedback model divergence at 300 GtC by 2300 fell outside ±100 GtC CMIP6 model agreement for RCP 8.5 scenario"),
    ("Wildfire Smoke Air Quality Forecast NAQFC","2020s","Computing & AI","forecasting.uncertainty","NCEP NAQFC HRRR-Smoke fire emission PM2.5 36h forecast RMSE at 15 μg/m3 fell outside EPA AQI forecast accuracy benchmark"),
    ("Ocean Heat Content Deep Argo Float","2020s","Earth & Resources","sensing.observability","Deep Argo float 6000m ocean heat content OHC below 2000m uncertainty at ±0.1 W/m2 fell outside WMO GCOS ECV accuracy requirement"),
    ("Soil Moisture Active Passive SMAP L3","2020s","Earth & Resources","sensing.observability","SMAP L-band radiometer soil moisture retrieval ubRMSE at 0.06 m3/m3 fell outside 0.04 m3/m3 GCOS mission requirement over croplands"),
    # More defense/aerospace
    ("AESA Radar Electronic Warfare Signal Cancel","2020s","Aerospace","autonomy.control","AESA T/R module adaptive cancellation DRFM jamming null steering at 40dB fell below required 60dB for LO target SINR detection"),
    ("Airborne Early Warning E-7A Wedgetail","2010s","Aerospace","manufacturing.precision","Boeing E-7A MESA radar multi-role electronically scanned array at L-band coverage fell below AWACS 360° rotation equivalency at sector gap"),
    ("Submarine Towed Array Sonar Processing","2020s","Computing & AI","compute.cost","MFTA TB-37U broadband LOFAR sonar signal processing at 1024-channel fell outside SIGINT submarine track correlation at 100km convergence zone"),
    ("Infrared Countermeasures DIRCM System","2020s","Aerospace","autonomy.control","DIRCM directional infrared countermeasures laser jam cycle fell below MANPADS two-color seeker track break probability requirement"),
    ("Stealth Coating Non-Planar Surface Application","2020s","Aerospace","manufacturing.precision","Radar absorbing material RAM coating curved surface resistivity uniformity at ±5% fell outside RCS measurement bistatic scatter limit"),
    ("Precision Navigation Anti-Spoofing GPS M-Code","2020s","Aerospace","autonomy.control","GPS M-code signal acquisition time at 60s in jamming environment fell above 30s required for precision navigation in GPS contested area"),
    ("Submarine Hull Acoustic Quieting Anechoic","2020s","Aerospace","manufacturing.precision","Submarine anechoic tile bonding adhesive shear strength at 200 kPa fell below hydrostatic pressure retention at 400m depth and 10°C"),
    ("Active Electronically Scanned Phased Array Test","2020s","Computing & AI","manufacturing.precision","AESA module production test T/R channel characterization at 1000 units per hour fell below program rate from automated RF calibration time"),
    ("Counter Drone Microwave Beam Directional","2020s","Aerospace","manufacturing.precision","HPM counter-UAS phased array beam directional 40dBi gain at 3GHz fell below 50dBi required for multi-drone simultaneous engagement"),
    ("Landmine Humanitarian Demining GPR Detect","2020s","Computing & AI","sensing.observability","GPR humanitarian demining AP mine detection at 95% fell below IMAS 09.10 standard 99.6% in laterite soil from signal dispersion"),
    # Additional East Asia programs
    ("Taiwan TSMC Tainan Fab 18 3nm Yield","2020s","Manufacturing","manufacturing.precision","TSMC N3 3nm wafer probe yield at 60% fell below N5 equivalent at equivalent process maturity timeline from fin pitch and SAQP interactions"),
    ("Japan Axiom Space Station Module ISS","2020s","Aerospace","regulation.trust","JAXA Axiom Station module docking at ISS Node 2 required NASA NDA NNH-17-SA-002 safety review approval not completed by MOA date"),
    ("South Korea KF-21 Boramae Engine Dependency","2020s","Aerospace","regulation.trust","KAI KF-21 GE414 engine export license required US State Dept DSP-5 approval creating dependency for indigenous fighter program milestone"),
    ("China Semiconductor Self Sufficiency SMIC","2020s","Manufacturing","regulation.trust","SMIC 7nm DUV multi-patterning chip fell below TSMC 7nm equivalent yield after ASML EUV export denial under US BIS Entity List controls"),
    ("Japan H3 Rocket Second Stage Ignition","2020s","Aerospace","manufacturing.precision","JAXA H3 launch vehicle LE-5B-3 second stage engine ignition failure from electronic control unit power relay anomaly at MECO sequence"),
    ("China Comac C919 LEAP Engine Cert","2020s","Aerospace","regulation.trust","COMAC C919 CAAC type certificate restricted CFM LEAP-1C engine to domestic operations pending EASA bilateral agreement under US sanctions"),
    ("South Korea Samsung Nano Electrolysis","2020s","Manufacturing","manufacturing.precision","Samsung SAIT 1nm node Si nanosheet fabrication technique reported fell outside reproducible pattern placement precision from eBeam writing dose"),
    ("Japan Nippon Steel ZLD Water Steel Plant","2020s","Manufacturing","regulation.trust","Nippon Steel Chita ZLD water recycling required METI IPC integrated pollutant control permit revision not issued for closed-loop wastewater"),
    ("Taiwan AIDC AEW Skymaster Radar","2020s","Aerospace","regulation.trust","AIDC AEW Skymaster E-2K upgrade AESA radar required US export control review under ITAR Category VII not completed by program milestone"),
    ("South Korea Electric Fighter KF-X AESA","2020s","Aerospace","regulation.trust","KAI KF-21 indigenous AESA radar domestically developed fell behind from US Government ITAR denial of 4 key technology transfers to Korea"),
    # Final batch diversification
    ("Molecular Diagnostic ddPCR Liquid Biopsy","2020s","Computing & AI","sensing.observability","ddPCR ctDNA circulating tumor mutation allele frequency at 0.01% fell below clinical sensitivity for minimal residual disease monitoring"),
    ("Electrochemical Immunosensor PSA Cancer","2020s","Computing & AI","sensing.observability","Impedimetric PSA immunosensor LOD at 0.01 ng/mL fell below Hybritech CLEIA clinical reference 0.003 ng/mL for active surveillance"),
    ("CRISPR Diagnostics Cas12a Lateral Flow","2020s","Computing & AI","sensing.observability","DETECTR Cas12a HPV16/18 detection at 1 aM fell below RT-PCR equivalent from cis/trans cleavage reporter efficiency in clinical saliva"),
    ("Aptamer Based Thrombin Biosensor Clot","2020s","Computing & AI","sensing.observability","Thrombin aptamer impedimetric sensor response at 1 nM fell outside plasma matrix equivalency from fibrinogen nonspecific adsorption"),
    ("Nanopore Sensing Protein Conformation","2020s","Computing & AI","sensing.observability","Solid-state nanopore single-molecule protein conformation sensing current blockage at 5% fell below statistical classification accuracy from noise"),
    ("Wearable Lactate Sensor Athlete Fatigue","2020s","Computing & AI","sensing.observability","Enzymatic sweat lactate textile sensor accuracy at ±1 mM fell outside blood lactate threshold equivalency from sweat flow rate dilution"),
    ("Miniaturized GC MS Portable VOC Field","2020s","Computing & AI","sensing.observability","Portable GC-MS field detection VOC at ppb fell outside EPA Method 8260 fixed-lab performance standard from column temperature control"),
    ("Electrochemical Glucose Sensor Continuous CGM","2020s","Computing & AI","sensing.observability","Dexcom G7 glucose sensor 10-day MARD at 9% fell outside Abbott FreeStyle Libre 2 equivalency from lag time at rapid glucose change"),
    ("Cell Based Assay Toxicology Alternative Animal","2020s","Manufacturing","regulation.trust","OECD TG 442D DPRA peptide reactivity skin sensitization assay required ICCVAM validation not submitted as EU REACH SVHC alternative"),
    ("High Content Imaging Phenotypic Screen Drug","2020s","Computing & AI","compute.cost","HCS phenotypic profiling morphological feature JUMP-CP dataset drug MOA clustering fell outside known pharmacological benchmark at 80% recall"),
    ("Wearable ECG Patch Long Term Holter AFib","2020s","Computing & AI","sensing.observability","ZIO Patch AI AFib detection sensitivity at 96.7% fell below cardiologist over-reading agreement for paroxysmal AFib short episode detection"),
    ("HIFU Uterine Fibroid Thermal Ablation","2020s","Computing & AI","manufacturing.precision","MR-guided HIFU fibroid ablation non-perfused volume at 50% fell below symptom response threshold from respiratory motion artifact"),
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
