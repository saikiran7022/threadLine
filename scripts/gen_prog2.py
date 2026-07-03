#!/usr/bin/env python3
"""Sixth wave programmatic entries."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Robotics & automation detail
    ("Compliant Gripper Adaptive Grasping Soft","2020s","Computing & AI","autonomy.control","Pneumatic soft gripper suction cup compliance on non-rigid produce at 0.5N grasp force fell below 90% success rate"),
    ("Mobile Robot Navigation Semantic Mapping","2020s","Computing & AI","autonomy.control","3D semantic scene graph updating latency at 10Hz LiDAR in dynamic hospital environment caused 200ms stale obstacle representation"),
    ("Cable-Driven Parallel Robot Wrench Feasibility","2020s","Computing & AI","manufacturing.precision","CDPR cable tension distribution optimization for 8-cable 6-DoF system fell outside wrench-feasible workspace at payload corner"),
    ("Dexterous Hand Robot Fingertip Tactile","2020s","Computing & AI","sensing.observability","BioTac liquid-filled tactile fingertip sensor 19-electrode spatial resolution fell below 2mm required for card-flip dexterity"),
    ("Legged Robot Terrain Classification Vision","2020s","Computing & AI","autonomy.control","Foot contact terrain type classification from IMU data fell below 85% accuracy on wet rock and loose scree combined condition"),
    ("Robotic Disassembly Lithium Battery End-of-Life","2020s","Computing & AI","autonomy.control","AI-driven robotic cell disassembly plan failed on non-standard format EV battery pack variants in >20% of module configurations"),
    ("Exoskeleton Lumbar Spinal Load Reduction","2020s","Computing & AI","sensing.observability","Lumbar spine compressive force estimation from surface EMG in powered exoskeleton fell below NIOSH 3400N lifting limit accuracy"),
    ("Surgical Stapler Force Feedback Haptic","2020s","Computing & AI","sensing.observability","Robotic linear stapler tissue thickness sensing at 1.5-4.5mm fell below ±0.3mm required for appropriate cartridge selection"),
    ("Drone Swarm Anti-Jamming Navigation","2020s","Computing & AI","autonomy.control","Multi-hop relay navigation through GPS-jammed area in 20-UAV swarm caused heading divergence above 15° after 5km flight"),
    ("Continuum Robot Flexible Bronchoscope","2020s","Computing & AI","autonomy.control","Concentric tube robot Cartesian tip position accuracy in deflection-dependent elastic parameter uncertainty fell below 2mm spec"),
    # Energy storage detail
    ("Compressed CO2 Energy Storage Cavern","2020s","Energy","manufacturing.precision","Supercritical CO2 injection pump seal reliability at 150 bar cavern pressure and -10°C geothermal temperature unresolved at scale"),
    ("Reversible Solid Oxide Cell RSOC Durability","2020s","Energy","manufacturing.precision","RSOC switching between fuel cell and electrolysis mode caused LSC cathode performance decay 3x faster than single-mode operation"),
    ("Thermophotovoltaic TPV Emitter Thermal Shock","2020s","Energy","manufacturing.precision","Silicon carbide emitter thermal shock from cyclic 1500°C heat-cool operation caused surface micro-crack accumulation over 1000 cycles"),
    ("Phase Change Material PCM Building Integration","2020s","Energy","manufacturing.precision","Microencapsulated paraffin PCM concrete panel leakage under freeze-thaw cycling exceeded 5% mass loss in 100 thermal cycles"),
    ("Seasonal Thermal Energy Storage Aquifer ATES","2020s","Energy","sensing.observability","Aquifer thermal energy storage plume interaction monitoring between adjacent well doublets fell below 0.5°C resolution for efficient control"),
    ("Thermo-Electric Generator Waste Heat Auto","2020s","Energy","manufacturing.precision","Bismuth telluride TE module pressure contact at exhaust pipe vibration caused thermal resistance increase above 5% per 10000km"),
    ("Kinetic Energy Recovery KERS Industrial","2020s","Energy","manufacturing.precision","Flywheel carbon fiber rim delamination at 30000 RPM rim speed caused imbalance detection to exceed safe run limit at 2 years"),
    ("Ice Thermal Storage Building Chiller Plant","2020s","Energy","manufacturing.precision","Ice-on-coil storage tank heat transfer coefficient in discharge mode at 40% ice coverage fell below design cooling capacity"),
    ("Gravity Train Energy Storage Mountain","2020s","Energy","manufacturing.precision","Regenerative rail electric braking efficiency at 10MW regeneration at 40% grade fell below 85% inverter round-trip efficiency target"),
    ("Supercapacitor Energy Density MXene Composite","2020s","Energy","material.limits","Ti3C2Tx-MXene/rGO hybrid supercapacitor energy density fell below 50 Wh/kg target at power density 10 kW/kg charge rate"),
    # Construction & civil specific
    ("Autonomous Concrete Pump Placement Robot","2020s","Manufacturing","autonomy.control","Concrete pump boom robot nozzle position accuracy at 30m reach fell below 50mm required for reinforced slab tolerance"),
    ("Post-Tensioned Flat Plate Slab Robotic Stress","2020s","Manufacturing","sensing.observability","Embedded acoustic emission stress corrosion sensing in PT tendon duct fell below 1% wire break detection sensitivity at 250mm depth"),
    ("Automated Rebar Placement Tying Robot","2020s","Computing & AI","autonomy.control","Rebar cage tying robot wire-twist sequence on D29 rebar at 150mm spacing fell below 95% tie reliability for foundation mat"),
    ("Ultra-High Performance Fiber Reinforced UHPFRC","2020s","Manufacturing","manufacturing.precision","UHPFRC flow consistency at 180mm mini-slump for 20mm aggregate size fell below self-consolidating target in 38°C outdoor pour"),
    ("Ground Penetrating Radar Rebar Mapping","2020s","Computing & AI","sensing.observability","400 MHz GPR rebar detection depth accuracy at 150mm cover fell below 10mm position resolution for BIM-level as-built verification"),
    ("Self-Healing Concrete Calcium Silicate Encap","2020s","Manufacturing","manufacturing.precision","Sodium silicate microcapsule crack-healing efficiency at crack width >0.3mm fell below 80% permeability restoration at 6 months"),
    ("Concrete 3D Printing Layer Bond Strength","2020s","Manufacturing","manufacturing.precision","Shotcrete 3D printing interlayer adhesion fell below 80% monolithic strength limit required for structural wall EN 206 compliance"),
    ("Carbon Fiber Tendons Post-Tension Bridge","2020s","Manufacturing","regulation.trust","AASHTO Guide for CFRP post-tensioning anchorage long-term creep and fatigue test data required before code adoption"),
    ("Smart Tile Vibration Sensing Floor Grid","2020s","Computing & AI","sensing.observability","Piezo tile footstep localization at 0.5m accuracy fell below 80% in multi-person occupancy scenario for emergency evacuation use"),
    ("Recycled Aggregate Concrete Structural Grade","2020s","Manufacturing","regulation.trust","EN 206 structural concrete clause for 100% recycled aggregate use required drying shrinkage and creep data not yet submitted to CEN"),
    # Semiconductor fab detail
    ("ALD Titanium Nitride Barrier Via Fill","2020s","Computing & AI","manufacturing.precision","TiN ALD barrier layer seam formation at sub-5nm via aspect ratio >15:1 caused void nucleation in subsequent Cu fill"),
    ("Tungsten CVD Contact Plug Fluorine","2020s","Computing & AI","manufacturing.precision","WF6 CVD tungsten contact plug fluorine out-diffusion at 300°C anneal caused TiN barrier oxidation and contact resistance spike"),
    ("Silicon Germanium HBT BiCMOS RF Fab","2020s","Computing & AI","manufacturing.precision","SiGe base layer boron thermal diffusion during emitter poly-Si deposition caused Ft variation exceeding RF amplifier spec"),
    ("Buried Oxide SOI Wafer Defect Density","2020s","Computing & AI","manufacturing.precision","SIMOX buried oxide interface defect density at >5x10^10 cm^-2 caused fully-depleted SOI FET body potential floating artifact"),
    ("Directed Self-Assembly Graphoepitaxy","2020s","Computing & AI","manufacturing.precision","PS-b-PMMA block copolymer graphoepitaxial alignment on trench guiding pattern at 14nm half-pitch showed >1% defect density"),
    ("Metal Gate Last High-K Replacement Gate","2020s","Computing & AI","manufacturing.precision","TiN/HfO2 replacement metal gate work function tuning at 5nm FinFET lateral variation caused Vt spread exceeding SRAM design window"),
    ("Cobalt Local Interconnect Middle-of-Line","2020s","Computing & AI","manufacturing.precision","Cobalt local interconnect grain growth at 350°C anneal caused resistance increase from void formation at 15nm contact to gate"),
    ("Boron Nitride Gate Dielectric 2D FET","2020s","Computing & AI","manufacturing.precision","h-BN dielectric layer MoS2 FET interface trap density from native oxide transition fell above 10^12 eV^-1 cm^-2 target"),
    ("Atomic Layer Etching Precision Etch","2020s","Computing & AI","manufacturing.precision","ALE Si half-cycle etch per cycle uniformity at ±0.02nm across 300mm wafer fell below EPC specification for gate recess"),
    ("Extreme UV Mask Pellicle Durability","2020s","Computing & AI","manufacturing.precision","SiN EUV pellicle transmittance decrease under 250W EUV radiation at 10^8 shot dose fell below 88% OPE spec after 1M wafer exposures"),
    # Biotech scale-up
    ("mRNA Vaccine LNP Encapsulation Uniformity","2020s","Manufacturing","manufacturing.precision","Microfluidic LNP mRNA encapsulation efficiency at GMP scale fell below 85% at 500mL/min flow rate from mixing non-uniformity"),
    ("Viral Vector AAV Purification Yield","2020s","Manufacturing","manufacturing.precision","CsCl ultracentrifuge AAV8 full capsid separation yield fell below 50% recovery from empty-to-full ratio above 10:1"),
    ("CHO Cell Bioreactor Fed-Batch Antibody Titer","2020s","Manufacturing","manufacturing.precision","pH and dissolved oxygen control in 10,000L CHO fed-batch bioreactor caused ±0.05 pH oscillation exceeding IgG titer consistency"),
    ("Plasmid DNA GMP Manufacturing Scale","2020s","Manufacturing","manufacturing.precision","Plasmid DNA supercoiling proportion fell below 90% after alkaline lysis at 50L fermentation scale for gene therapy batch"),
    ("Cell Therapy T-Cell Expansion Manufacturing","2020s","Manufacturing","manufacturing.precision","CAR-T ex vivo T-cell expansion in G-Rex bioreactor CD4:CD8 ratio consistency fell outside 1:1 to 3:1 target across donor lots"),
    ("Microbial Fermentation Terpenoid Scale","2020s","Manufacturing","manufacturing.precision","E. coli terpenoid fermentation product inhibition at 5g/L titre caused growth arrest before economic extraction threshold"),
    ("Penicillin Fermentation Green Solvent Extract","2020s","Manufacturing","manufacturing.precision","Penicillin G solvent extraction yield in 2-methyltetrahydrofuran fell below n-butyl acetate benchmark from biphasic emulsion"),
    ("Continuous Chromatography MAb Purification","2020s","Manufacturing","manufacturing.precision","Simulated moving bed multi-column IgG capture resin fouling at 200-cycle operation caused step yield drop below 98% threshold"),
    ("Microalgae Astaxanthin Extraction CO2","2020s","Manufacturing","manufacturing.precision","Supercritical CO2 Haematococcus pluvialis astaxanthin extraction at 400 bar fell below 95% ketocarotenoid recovery from wet paste"),
    ("Enzyme Immobilization Carrier Stability","2020s","Manufacturing","manufacturing.precision","Lipase covalent immobilization on mesoporous SBA-15 silica operational stability at pH 7 fell below 100 batch reuse cycles"),
    # Transport infrastructure
    ("Maglev Guideway Precision Fabrication","2020s","Transport","manufacturing.precision","Transrapid stator pack reaction rail air gap tolerance at 10mm levitation height fell below ±0.5mm over 100km guideway segment"),
    ("Autonomous Rail Inspection Crawler","2020s","Transport","sensing.observability","Ultrasonic flaw detection crawler head coupling at 200km/h inspection speed fell below 90% defect detection rate for 3mm crack"),
    ("Electric Aircraft Ground Power Unit","2020s","Aerospace","manufacturing.precision","Solid-state GPU 270VDC output voltage stability at step-load 400A EV aircraft recharge fell outside MIL-STD-704F ±6V window"),
    ("Airport Gate Biometric Boarding Scan","2020s","Computing & AI","sensing.observability","1:N biometric facial recognition matching at boarding gate at 1 passenger/second fell below 99.5% genuine accept rate threshold"),
    ("Automated Ship Ballast Water Treatment","2020s","Transport","regulation.trust","IMO BWM Convention D-2 standard electrochlorination system treatment efficacy certification at low salinity port fell below viability"),
    ("Truck Platooning Safety Assured 10m Gap","2020s","Transport","autonomy.control","CACC vehicle following at 10m inter-truck gap fell outside ISO 22733 cut-in detection deceleration standard in mixed traffic"),
    ("Electric Ferry Fast Swap Battery System","2020s","Transport","manufacturing.precision","Standardized ferry battery cassette swapping cradle alignment at ±30mm sea swell caused connector mating force exceedance at scale"),
    ("Autonomous Train Operation ATO GoA4","2020s","Transport","autonomy.control","Obstacle detection algorithm GoA4 driverless metro at 80km/h fell below CENELEC EN 50126 SIL3 false negative rate requirement"),
    ("Traffic Signal AI Adaptive Control","2020s","Computing & AI","autonomy.control","Deep RL adaptive traffic signal controller failed to generalize from training intersection topology to 20% novel junction types"),
    ("Carbon Fiber Car Body Crash Energy Absorb","2020s","Transport","regulation.trust","CFRP crash box ECE R94 front offset deformable barrier test failed certification due to non-progressive fragmentation mode"),
    # Scientific instruments
    ("Atom Probe Tomography Organic Material","2020s","Computing & AI","manufacturing.precision","Voltage-pulsed atom probe field evaporation of polymeric material at 20K caused preferential evaporation artefact in mass spectrum"),
    ("Scanning Transmission Electron Microscopy 4D","2020s","Computing & AI","compute.cost","4D-STEM electron diffraction dataset at 1M patterns at 1ms dwell required 100TB storage and 24h ptychography reconstruction"),
    ("Synchrotron Nano-Tomography Operando Cell","2020s","Computing & AI","compute.cost","Operando battery nano-CT at 50nm voxel resolution required 6h beamtime per sample exceeding available facility access"),
    ("Magnetometer Superconducting SQUID Sensitivity","2020s","Computing & AI","manufacturing.precision","SQUID magnetometer flux noise at 1 fT/√Hz required liquid helium cooling not compatible with portable deployment target"),
    ("High Resolution SIMS Isotope Mapping","2020s","Computing & AI","manufacturing.precision","NanoSIMS spatial resolution at 50nm ion beam fell below 10nm target for dopant mapping in 3nm FinFET transistor channel"),
    ("Confocal Raman Microscopy Depth Resolution","2020s","Computing & AI","sensing.observability","Confocal Raman axial resolution in scattering polymer film fell below 500nm required for layer-by-layer interface identification"),
    ("Fluorescence Lifetime Imaging FLIM Single Cell","2020s","Computing & AI","compute.cost","TCSPC FLIM exponential decay fitting per pixel at 256x256 image required 10min compute exceeding live-cell imaging window"),
    ("Cryo-Electron Tomography Sub-Tomogram Avg","2020s","Computing & AI","compute.cost","CryoET sub-tomogram averaging at 4Å resolution for ribosome complex required 500,000 subtomograms exceeding data collection time"),
    ("Ultrafast Electron Diffraction Pump Probe","2020s","Computing & AI","manufacturing.precision","Pulsed electron gun temporal resolution at 100fs pulse width required cathode gun brightness exceeding current DTEM spec"),
    ("X-Ray Ptychography Semiconductor In-Line","2020s","Computing & AI","compute.cost","In-line ptychographic X-ray CDI for chip overlay metrology required 2h reconstruction per site exceeding HVM throughput target"),
    # Arctic & extreme environment
    ("Permafrost Foundation Passive Cooling Pile","2020s","Earth & Resources","manufacturing.precision","Two-phase thermosyphon passive cooling pile performance at 3°C mean annual ground temperature fell below -0.5°C target in warm permafrost"),
    ("Ice Breaker Azimuth Thruster Propeller Ice","2020s","Transport","manufacturing.precision","Azipod propeller blade ice impact load at 1m level ice at 3 knots exceeded classification society IACS-UR-I3 design load in Baltic"),
    ("Arctic Pipeline Hot Oil Tracing System","2020s","Earth & Resources","manufacturing.precision","Skin-effect electric heat tracing pipe temperature uniformity at -50°C ambient fell below API 14C minimum flow assurance requirement"),
    ("Autonomous Undersea Vehicle Arctic Ice","2020s","Computing & AI","autonomy.control","AUV under-ice navigation acoustic positioning failure in multiyear ice rough draft caused 500m position uncertainty during survey"),
    ("Polar Weather Forecast Ensemble Model","2020s","Earth & Resources","forecasting.uncertainty","ECMWF Arctic surface temperature 5-day ensemble spread exceeded 5°C RMSE causing icebreaker routing uncertainty in Kara Sea"),
    ("Cold Climate PV Module Soiling Snow","2020s","Energy","manufacturing.precision","Photovoltaic module anti-soiling hydrophobic coating snow adhesion at -15°C caused 30% output reduction vs heated module control"),
    ("Sub-Zero Concrete Placement Cold Weather","2020s","Manufacturing","manufacturing.precision","Admixture concrete accelerator dosing at -20°C placement temperature fell below ACI 306 minimum 10°C concrete temperature at pour"),
    ("Gas Insulated Switchgear Arctic SF6","2020s","Energy","manufacturing.precision","SF6 gas insulated switchgear liquefaction at -40°C caused dielectric strength failure below IEC 62271-203 Arctic temperature class"),
    ("Arctic LNG Storage Tank Thermodynamic Efficiency","2020s","Energy","manufacturing.precision","Full containment LNG tank perlite annular space settling at -162°C over 20 years caused cold spot heat ingress above boil-off spec"),
    ("Tundra Restoration Seed Bank Drone","2020s","Earth & Resources","autonomy.control","Seed drill drone autonomous seed placement accuracy in tundra polygon terrain at 20cm micro-topography fell below 80% germination patch"),
    # Nuclear fusion detail
    ("ITER Central Solenoid Winding Pack","2020s","Energy","manufacturing.precision","CS module Nb3Sn strand critical current uniformity across 6-module set fell below 750 A/mm2 at 13T required for plasma initiation"),
    ("DEMO Tritium Breeding Ratio Target","2020s","Energy","material.limits","Li4SiO4 ceramic breeder pebble tritium release kinetics at 700°C fell below TBR 1.1 required for self-sufficient tritium inventory"),
    ("Spherical Tokamak MAST-U Super-X Divertor","2020s","Energy","manufacturing.precision","Super-X divertor tungsten target plate plasma heat flux footprint diffusion factor fell below 10x needed for detachment regime operation"),
    ("Compact Stellarator Field Coil Precision W7-X","2020s","Energy","manufacturing.precision","Wendelstein 7-X non-planar superconducting coil winding surface deviation exceeded ±1.5mm tolerance causing magnetic island formation"),
    ("Laser Fusion Driver NIF Efficiency Improvement","2020s","Energy","manufacturing.precision","NIF krypton fluoride UV laser wall-plug efficiency upgrade from 0.7% to 7% required new gain medium and pulse power at scale"),
    ("Fusion Blanket Tritium Permeation Barrier","2020s","Energy","material.limits","Al2O3 tritium permeation barrier on EUROFER steel fusion blanket module fell below 10^4 permeation reduction factor at 500°C"),
    ("Inertial Confinement Fusion Capsule Symmetry","2020s","Energy","manufacturing.precision","NIF hohlraum laser illumination symmetry at ±2% drive asymmetry caused implosion shape perturbation exceeding ignition performance threshold"),
    ("Magneto-Inertial Fusion Staged Z-Pinch","2020s","Energy","manufacturing.precision","Magnetized liner inertial fusion (MagLIF) laser pre-heating pulse coupling to gas-filled target fell below 3% energy coupling efficiency"),
    ("Hybrid Fusion-Fission Blanket Neutron Mult","2020s","Energy","material.limits","Beryllium neutron multiplier tritium retention in fusion blanket exceeded 10 appm limit from irradiation-induced He bubble swelling"),
    ("Fueling Pellet Injection Fusion Plasma Core","2020s","Energy","manufacturing.precision","Centrifuge pellet injection fueling at 500 m/s speed for 5cm deuterium pellet fell below ITER 90% core fueling efficiency target"),
    # AI/ML infrastructure
    ("Distributed Training All-Reduce Network","2020s","Computing & AI","compute.cost","AllReduce bandwidth utilization in 10000-GPU LLM training fell below 60% from gradient communication bottleneck at 400Gbps IB HDR"),
    ("Neuromorphic Chip Weight Precision Low Power","2020s","Computing & AI","manufacturing.precision","Phase change memory weight storage in neuromorphic chip conductance drift caused 5% accuracy drop on MNIST per day at 25°C"),
    ("Federated Learning Gradient Compression","2020s","Computing & AI","compute.cost","Top-k gradient sparsification at 99% compression for federated LLM fine-tuning caused 3% accuracy degradation on heterogeneous clients"),
    ("Mixture of Experts MoE Router Balancing","2020s","Computing & AI","autonomy.control","Expert load balancing auxiliary loss in 64-expert MoE transformer caused expert collapse to <10 active experts after 10k steps"),
    ("Continual Learning Catastrophic Forgetting","2020s","Computing & AI","autonomy.control","Elastic weight consolidation in task-incremental learning fell below 80% previous task retention after 10 sequential classification tasks"),
    ("Causal Inference ML Observational Data","2020s","Computing & AI","autonomy.control","Causal structure learning from observational EHR data required confounding adjustment unsatisfied by available covariate set"),
    ("Foundation Model Alignment RLHF Reward Hack","2020s","Computing & AI","autonomy.control","RLHF reward model overoptimization caused sycophancy behavior measurable 3% accuracy drop on held-out alignment eval benchmark"),
    ("Sparse Attention Mechanism Long Context","2020s","Computing & AI","compute.cost","Sparse attention approximation error in 1M token context window caused 2% perplexity degradation vs full attention baseline"),
    ("Quantum Machine Learning NISQ Advantage","2020s","Computing & AI","compute.cost","Variational quantum eigensolver circuit depth for 20-qubit drug binding energy estimation required T1 coherence 10x current NISQ device"),
    ("AI Chip Chiplet Assembly CoWoS Yield","2020s","Computing & AI","manufacturing.precision","CoWoS-S packaging 6-chiplet HBM3 AI accelerator substrate bump bond yield at <3μm overlay fell below 99% required for ROI"),
    # Climate & earth detailed
    ("Geologic Carbon Storage Monitoring Seismic","2020s","Earth & Resources","sensing.observability","Time-lapse 4D seismic monitoring CO2 plume at 1km depth required ±0.2% velocity change detection below acquisition noise floor"),
    ("Ocean Dissolved Inorganic Carbon Sensor Ship","2020s","Earth & Resources","sensing.observability","Underway DIC sensor spectrophotometric accuracy at high sea state swell fell below ±2 μmol/kg WMO accuracy standard"),
    ("Eddy Covariance CO2 Flux Forest Ecosystem","2020s","Earth & Resources","sensing.observability","Eddy covariance nighttime CO2 flux measurement at low wind speed u*<0.2 m/s fell below FLUXNET gap-filling accuracy threshold"),
    ("Aerosol Optical Depth Lidar Ground Network","2020s","Earth & Resources","sensing.observability","AERONET CIMEL sunphotometer pointing accuracy at 0.2 mrad fell below AOD ±0.01 standard for fine-mode aerosol partitioning"),
    ("Soil Moisture Active Passive SMAP Freeze-Thaw","2020s","Earth & Resources","sensing.observability","SMAP L-band radiometer freeze-thaw state detection error at transition temperatures caused 10% uncertainty in high-latitude carbon flux"),
    ("Global Ocean Heat Content Argo Float Network","2020s","Earth & Resources","sensing.observability","Argo profiling float salinity drift from biofouling caused 0.01 PSU bias uncorrected in deep ocean heat content decadal trend"),
    ("Ice Core Greenhouse Gas Dating Resolution","2020s","Earth & Resources","sensing.observability","Air bubble gas age-ice age difference uncertainty in EPICA Dome C ice core fell above ±200yr required for CO2-temperature phasing"),
    ("Coral Bleaching UAV Hyperspectral Map","2020s","Earth & Resources","sensing.observability","Hyperspectral UAV coral health mapping at 5cm resolution fell below 90% bleaching area accuracy at >1m wave swell interference"),
    ("Wildfire Smoke PM2.5 Chemical Transport","2020s","Earth & Resources","forecasting.uncertainty","WRF-Chem wildfire smoke PM2.5 24h forecast RMSE exceeded 20 μg/m3 from fire emission inventory uncertainty in western US"),
    ("Lightning Flash Rate Climate Sensitivity","2020s","Earth & Resources","forecasting.uncertainty","Cloud-to-ground lightning flash rate sensitivity to 1°C warming prediction uncertainty spanned 2x in 10 CMIP6 models"),
    # Bioprocessing
    ("Lyophilized Biologic Stability Prediction","2020s","Manufacturing","manufacturing.precision","Lyophilization cycle optimization for mAb formulation residual moisture fell outside 0.5-2% target in 8% of vials during scale-up"),
    ("Single-Use Bioreactor Extractable Leachable","2020s","Manufacturing","regulation.trust","ICH Q8 extractable/leachable analysis for single-use bioreactor polyethylene bag required USP 661 validation not completed for GMP"),
    ("Hollow Fiber Filtration Tangential Flow","2020s","Manufacturing","manufacturing.precision","Hollow fiber TFF membrane protein passage at 10kDa MWCO fell above 2% for IgG monomer from fiber-to-fiber pore variability"),
    ("Drug Product Fill-Finish Particulate Control","2020s","Manufacturing","manufacturing.precision","Aseptic fill-finish line visible particle generation from conveyor vibration fell outside EU GMP Annex 1 ISO class 5 cleanliness"),
    ("Gene Therapy Lentiviral Vector Titer","2020s","Manufacturing","manufacturing.precision","LV vector functional titer assay RSV-luc transduction unit per mL reproducibility fell below 3-fold required for lot release"),
    ("Spray Drying Inhaled Drug Particle Size","2020s","Manufacturing","manufacturing.precision","Spray dryer inlet air temperature and feed rate co-optimization for MMAD 3-5μm fell outside 90% of batches at 30L/h feed rate"),
    ("Bioburden Testing Rapid Method Automated","2020s","Manufacturing","regulation.trust","FDA BAM rapid microbiological method validation for luminescence ATP bioluminescence required compendial harmonization not finalized"),
    ("Cold Chain 2-8C Storage Monitoring IoT","2020s","Manufacturing","regulation.trust","WHO Annex 5 TIR monitoring logger calibration and data integrity qualification for 2-8°C IVD storage lacked updated WHO PQ guidance"),
    ("Drug Dissolution Testing In Vitro Correlation","2020s","Manufacturing","manufacturing.precision","IVIVC Level A correlation slope for extended release metformin fell outside FDA 80-125% bioequivalence window at 500mg dose"),
    ("Aseptic Isolator Glove Integrity Real-Time","2020s","Manufacturing","manufacturing.precision","ISO 14644-7 glove integrity testing online pressure decay threshold at 0.03 bar fell below 3-minute test for GMP annex 1 frequency"),
    # Telecom & internet
    ("Satellite Internet Gateway Interference","2020s","Computing & AI","regulation.trust","Starlink V-band gateway earth station interference coordination with FSS incumbents required ITU Resolution 770 update"),
    ("5G Millimeter Wave Building Penetration","2020s","Computing & AI","manufacturing.precision","28GHz 5G NR signal penetration through thermally insulating Low-E glass fell below -40dB causing indoor coverage gap"),
    ("Open RAN vRAN L1 Real-Time Processing","2020s","Computing & AI","compute.cost","vRAN L1 physical layer PUSCH decoding at 100MHz 5G TDD required 10 TOPS per cell exceeding cost-effective COTS GPU spec"),
    ("Wi-Fi 7 Multi-Link Operation Latency","2020s","Computing & AI","manufacturing.precision","MLO 802.11be link aggregation packet reordering latency at 4ms inter-link delay fell outside 1ms deterministic bound for XR gaming"),
    ("Quantum Internet Repeater Bell State Measure","2020s","Computing & AI","manufacturing.precision","Bell state measurement efficiency at telecom wavelength quantum repeater node fell below 50% photon coincidence detection threshold"),
    ("LEO Satellite Doppler Tracking Handover","2020s","Computing & AI","manufacturing.precision","Doppler-compensated beam handover between adjacent Starlink satellites at 27,000 km/h orbital velocity caused 20ms gap in TCP flow"),
    ("Submarine Cable Amplifier Raman Gain","2020s","Computing & AI","manufacturing.precision","Distributed Raman amplification in C+L band submarine cable fell below 0.15dB/km net gain uniformity across 10000km fiber span"),
    ("Network Slice AI Service Level Agreement","2020s","Computing & AI","autonomy.control","Autonomous 5G network slice resource allocation ML model violated latency SLA in 3% of admitted flows exceeding 99.9% target"),
    ("Private 5G Enterprise Spectrum Sharing CBRS","2020s","Computing & AI","regulation.trust","CBRS SAS secondary user spectrum access latency at <30ms incumbent protection caused 10% channel capacity underutilization"),
    ("IoT Device Identity Certificate Lifecycle","2020s","Computing & AI","regulation.trust","ETSI EN 303 645 IoT device certificate rotation for 10^9 device fleet required PKI infrastructure beyond current CA scalability"),
    # More varied entries to close the gap
    ("Ultrasound Bone Healing LIPUS Device","2020s","Manufacturing","manufacturing.precision","Low-intensity pulsed ultrasound transducer acoustic output uniformity across patient population fell below FDA 501(k) intensity spec"),
    ("Microfluidic Lab-on-Chip Blood Analysis","2020s","Computing & AI","manufacturing.precision","PDMS microfluidic channel blood plasma separation efficiency at 10μm gap fell below 95% at flow rates above 5μL/min haematocrit 40%"),
    ("Telemedicine Remote Auscultation Stethoscope","2020s","Computing & AI","sensing.observability","Digital stethoscope Bluetooth audio compression at 128kbps caused heart murmur frequency fidelity loss below 1000Hz clinical threshold"),
    ("Point of Care Troponin Lateral Flow Sensitivity","2020s","Computing & AI","sensing.observability","High-sensitivity troponin I lateral flow assay LOD fell above 6 ng/L ESC 0/1h rapid rule-out protocol analytical cutoff"),
    ("Robotic Pharmacy Dispensing Verification","2020s","Computing & AI","autonomy.control","Pharmacy robot barcode verification for liquid unit dose at 1000 doses/hour fell below 99.99% accuracy FDA inspection threshold"),
    ("AI Radiology Report Generation Factual","2020s","Computing & AI","autonomy.control","LLM radiology report generation hallucinated finding rate fell above 2% from limited anatomical grounding on rare pathology"),
    ("Wearable Sleep Apnea OSA Detection","2020s","Computing & AI","sensing.observability","Wrist-worn accelerometry OSA detection sensitivity fell below 80% AHI>15 threshold versus PSG gold standard in obese patients"),
    ("Continuous Glucose Monitor CGM Accuracy","2020s","Computing & AI","sensing.observability","CGM interstitial glucose lag during rapid glucose change fell outside 15-minute equilibration window causing MARD above 10%"),
    ("Implantable Glucose Sensor Biocompatibility","2020s","Manufacturing","material.limits","Hydrogel-coated glucose oxidase enzyme sensor drift from fibrous encapsulation fell below ±15% of YSI reference after 30 days in vivo"),
    ("AI Dermatology Rare Skin Disease Classify","2020s","Computing & AI","autonomy.control","CNN skin disease classification on rare disease class (<200 training images) fell below 70% sensitivity required for clinical alert"),
    ("Robotic Total Hip Replacement Accuracy","2020s","Computing & AI","sensing.observability","Robotic arm cup placement accuracy from CT-to-robot registration fell below 2° inclination angle versus manual press-fit target"),
    ("Wireless Body Area Network BAN Security","2020s","Computing & AI","regulation.trust","IEEE 802.15.6 BAN encryption standard fell below HIPAA ePHI encryption specification requiring FDA cybersecurity guidance update"),
    ("Ingestible Sensor pH Capsule Gastric","2020s","Computing & AI","sensing.observability","pH capsule telemetry signal strength in obese patients at >30cm tissue depth fell below SmartPill receiver sensitivity threshold"),
    ("Digital Pathology Whole Slide Scanner Speed","2020s","Computing & AI","manufacturing.precision","40x whole slide scanner z-stack focus uniformity at 15μm section thickness fell below 80% sharp-focus tile rate at 100k tiles/hour"),
    ("Clinical Trial ePRO Mobile App Adherence","2020s","Computing & AI","regulation.trust","FDA eCOA guidance for electronic patient-reported outcome app validation required SSED checklist not available for novel endpoints"),
]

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
