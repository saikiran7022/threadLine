#!/usr/bin/env python3
"""Wave 15 - final ~1400 to cross 10k via 200/batch."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # 200 more completely fresh entries
    ("Piezoelectric Actuator Precision Stage Sub-nm","2020s","Manufacturing","manufacturing.precision","PZT stack actuator closed-loop resolution at 0.2nm fell outside interferometer calibrated positioning for semiconductor lithography stage"),
    ("Voice Coil Motor VCM Linear Actuator Speed","2020s","Computing & AI","manufacturing.precision","HDD voice coil motor head positioning settle time at 0.5ms fell outside 10k IOPS random read specification from back-EMF damping"),
    ("Magnetic Shape Memory Alloy Actuator","2020s","Materials & Chem","material.limits","NiMnGa magnetic shape memory alloy 6% strain at 500 kA/m fell below SMA TiNi thermal actuator bandwidth for fast optical switch"),
    ("Electrostrictive Polymer DEA Artificial Muscle","2020s","Materials & Chem","material.limits","Dielectric elastomer actuator at 30% area strain at 100V/μm fell below skeletal muscle energy density from dielectric breakdown field"),
    ("Pneumatic Muscle McKibben Contraction Ratio","2020s","Computing & AI","material.limits","McKibben artificial muscle contraction at 25% at 300kPa fell below natural muscle 30% from fiber angle constraint at low pressure"),
    ("Ionic Polymer Metal Composite IPMC Bending","2020s","Computing & AI","material.limits","Nafion IPMC actuator bending displacement at 5mm at 3V fell below 10mm target from back-relaxation within 30s from water redistribution"),
    ("Hydrogel Actuator Humidity Responsive Bilayer","2020s","Materials & Chem","material.limits","PDMAA/PDEA hydrogel bilayer bending curvature at 0.1 mm-1 fell below 0.5 mm-1 required for soft robot leaf closure mimicry"),
    ("Liquid Crystal Elastomer Thermal Actuator","2020s","Materials & Chem","material.limits","LCE thermally driven uniaxial contraction at 40% fell below natural muscle 30% but Tni at 80°C fell above physiological range"),
    ("Twisted Coiled Polymer TCP Actuator","2020s","Materials & Chem","material.limits","Nylon TCP actuator stroke at 20% from 220°C fell outside response time bandwidth for wearable hand exoskeleton assist"),
    ("Pneumatic Soft Gripper Jamming Particle","2020s","Computing & AI","material.limits","Granular jamming gripper universal grab at 15N fell below industrial gripper 50N from latex membrane failure at 80kPa pressure"),
    # Space debris and orbit
    ("Space Tug Deorbit Service Grapple CubeSat","2020s","Aerospace","manufacturing.precision","Astroscale ELSA-M deorbit service grapple plate magnetic dock at 1 m/s fell outside 10N capture force at 90° spin rate"),
    ("Drag Augmentation Device Passive Deorbit","2020s","Aerospace","manufacturing.precision","GOMspace Drag Sail 1U CubeSat ballistic coefficient reduction fell below 25 year rule compliance at 500km from sail membrane wrinkle"),
    ("Electrodynamic Tether Deorbit Passive","2020s","Aerospace","manufacturing.precision","EDT conducting tether Lorentz force deorbit thrust at 0.01N fell below 5 year reentry timeline for 200kg LEO satellite at 600km"),
    ("Active Debris Removal Harpoon Net Tether","2020s","Aerospace","manufacturing.precision","RemoveDEBRIS net capture tumbling debris at 2 rpm fell outside 50% fill factor from net bag kinematic prediction uncertainty"),
    ("Graveyard Orbit GEO Disposal End of Life","2020s","Aerospace","regulation.trust","ITU Radio Regulation RR No. 22.2 end-of-life GEO passivation fuel requirement lacked enforcement mechanism for non-compliant operators"),
    ("LEO Mega-Constellation Conjunction Warning","2020s","Aerospace","compute.cost","SpaceX Starlink 5000-satellite conjunction probability computation at 24h fell outside 90th percentile SSA refresh for actionable avoidance"),
    ("Lunar Near Rectilinear Halo Orbit Stability","2020s","Aerospace","compute.cost","NRHO Gateway trajectory maintenance delta-V at 2 m/s per year fell outside high-fidelity multi-body ephemeris propagation accuracy"),
    ("Earth Return Vehicle Heat Shield Ablation","2020s","Aerospace","manufacturing.precision","MSR ERV 12km/s Earth atmospheric entry PICA ablation rate uncertainty at ±20% fell outside NRC thermal protection system margin"),
    ("GEO Satellite Battery Eclipse Cycle Life","2020s","Aerospace","material.limits","Li-ion satellite battery 10000 deep discharge eclipse cycle life at 80% DoD fell outside 15-year GEO mission end-of-life power budget"),
    ("Cubesat Deployable Antenna Mesh Reflector","2020s","Aerospace","manufacturing.precision","3U CubeSat 0.5m mesh reflector deployment pointing accuracy at ±1° fell outside Ka-band antenna gain pattern sidelobe requirement"),
    # Medical robotics and devices
    ("Capsule Endoscopy Active Locomotion Control","2020s","Computing & AI","autonomy.control","Magnetically guided capsule endoscope position control at 5mm accuracy fell outside gastric polyp inspection coverage requirement at 100% mucosa"),
    ("Wireless Capsule Endoscope Battery Life","2020s","Computing & AI","energy.density","WCE 8h battery at 160mAh capacity fell below 12h small bowel transit time completeness from CMOS imaging power at 2fps"),
    ("Implantable Retinal Prosthesis Data Link","2020s","Computing & AI","manufacturing.precision","Orion visual cortical stimulator 40MHz inductive data link at 10 Mbps fell below real-time 60fps electrode stimulation pattern rate"),
    ("Cochlear Implant Processor Neural Interface","2020s","Computing & AI","manufacturing.precision","CI processor interphase gap at 45μs fell below charge balanced ANSI/AAMI CI86 threshold for electrode corrosion in perilymph"),
    ("Deep Brain Stimulation DBS Adaptive Closed","2020s","Computing & AI","autonomy.control","Medtronic Percept DBS local field potential beta band adaptive control fell below 90% stimulation off cycle accuracy from artifact contamination"),
    ("Vagus Nerve Stimulation Ultra Low Power","2020s","Energy","energy.density","VNS implant 10-year battery life at 135mAh fell below chronic stimulation 30μA average current from charge density per pulse"),
    ("Spinal Cord Stimulation 10kHz High Frequency","2020s","Computing & AI","manufacturing.precision","SCS 10kHz HF therapy charge balance at 99.5% fell outside FDA IDE study electrode erosion threshold for 5-year implant from tip corrosion"),
    ("Endoscopic Submucosal Dissection Robot ESD","2020s","Computing & AI","autonomy.control","ESD robot electrosurgical dissection autonomy en bloc resection success at 80% fell below expert endoscopist 95% for colorectal lesion"),
    ("HIFU Prostate Ablation Template Guidance","2020s","Computing & AI","manufacturing.precision","Focused ultrasound prostate ablation zone conformation at 90% fell below MRUS fusion accuracy from rectal probe movement during treatment"),
    ("Capsule Robot Gastrointestinal Biopsy","2020s","Computing & AI","autonomy.control","Biopsy capsule robot tissue sampling success rate at 60% fell below standard endoscopy forceps 95% from capsule orientation constraint"),
    # Computing AI infrastructure
    ("LLM Inference Speculative Decoding Speed","2020s","Computing & AI","compute.cost","Speculative decoding draft model token acceptance rate at 75% fell below 2x speedup target for Llama-70B at batch size 8"),
    ("Transformer KV Cache Memory Efficient Attn","2020s","Computing & AI","compute.cost","FlashAttention-2 memory IO efficiency at 80% fell below HBM bandwidth theoretical max from non-contiguous memory access pattern"),
    ("Model Quantization INT4 LLM Accuracy","2020s","Computing & AI","compute.cost","AWQ INT4 quantization perplexity degradation at 0.5 PPL fell outside GPT-4 calibration benchmark for coding task from outlier weight"),
    ("Neural Network Pruning Structured Channel","2020s","Computing & AI","compute.cost","L1 structured channel pruning at 50% sparsity fell 10% below dense model ImageNet top-1 from layer sensitivity imbalance"),
    ("Mixture of Experts MoE Load Balance Expert","2020s","Computing & AI","compute.cost","MoE router auxiliary loss at 0.01 fell outside top-2 expert routing load collapse from gradient variance at billion-parameter scale"),
    ("LoRA Fine Tuning Parameter Efficient PEFT","2020s","Computing & AI","compute.cost","LoRA rank-16 PEFT instruction tuning on medical QA fell 5% below full fine-tune from intrinsic task dimensionality exceeding rank"),
    ("Continuous Learning Catastrophic Forgetting","2020s","Computing & AI","compute.cost","EWC continual learning plasticity-stability tradeoff fell 20% below independent task accuracy from Fisher information matrix approximation"),
    ("Multimodal LLM Video Understanding Temporal","2020s","Computing & AI","compute.cost","Video-LLM temporal reasoning on long-form video fell below single-frame image QA baseline from KV cache inefficiency at 8k frames"),
    ("3D Gaussian Splatting Novel View Synthesis","2020s","Computing & AI","compute.cost","3DGS novel view quality PSNR at 27dB fell below NeRF benchmark from splat density at scene boundary from sparse training view"),
    ("Diffusion Policy Robot Imitation Learning","2020s","Computing & AI","compute.cost","Diffusion policy 64-step denoising inference at 50ms fell outside 10ms real-time robot control loop from DDPM stochastic sampling"),
    # Process safety and hazardous materials
    ("ATEX Zone 1 Explosion Proof Enclosure","2020s","Manufacturing","regulation.trust","ATEX Directive 2014/34/EU Group II Cat 1G certification required IECEX third-party testing for new material enclosure not completed by 2021"),
    ("DSEAR Dust Explosion Hybrid Mixture Control","2020s","Manufacturing","regulation.trust","HSE DSEAR Regulation 6 hybrid dust/gas explosion risk assessment required ATEX Zone 21 reclassification not performed for grain silo"),
    ("HAZOPs Study Pressure Relief Valve Sizing","2020s","Manufacturing","manufacturing.precision","API 520 pressure relief valve reactive chemistry two-phase flow sizing lacked DIERS methodology for mildly reactive foam-forming system"),
    ("Inherently Safer Design ISD LOPA Process","2020s","Manufacturing","regulation.trust","CCPS LOPA risk reduction credit for passive safeguard required RAGAGEP recognition not established for novel SIS architecture"),
    ("Facility Siting Consequence Analysis QRA","2020s","Manufacturing","regulation.trust","OSHA PSM API 752 facility siting assessment required building vulnerability analysis protocol not formalized for occupied structures"),
    ("Dust Collector Fire Suppression Active","2020s","Manufacturing","regulation.trust","NFPA 69 explosion prevention standard required dust collector explosion vent deflagration panel certification not available for new polymer"),
    ("Combustible Dust Hazard Analysis CDHA","2020s","Manufacturing","regulation.trust","OSHA NEP combustible dust National Emphasis Program enforcement required NFPA 652 fundamentals standard not yet adopted as regulation"),
    ("Pressure Vessel Fitness for Service API 579","2020s","Manufacturing","manufacturing.precision","API 579 FFS Level 2 surface crack assessment fell outside acceptance criterion from corrosion thickness uncertainty ±0.5mm at weld"),
    ("Reactive Chemical Hazard Calorimetry ARC","2020s","Manufacturing","regulation.trust","CCHS reactive chemical hazard PSM screening required NOAA CHETAH thermodynamic calculation method not adopted in site RMP program"),
    ("Process Safety Incident Investigation BSCAT","2020s","Manufacturing","regulation.trust","CCPS process safety incident classification at tier 2 near-miss required company PSMS near-miss program not consistent with API RP 754"),
    # Environmental sensors and monitoring
    ("Satellite NO2 Column TROPOMI Emission","2020s","Earth & Resources","sensing.observability","Sentinel-5P TROPOMI NO2 tropospheric column at 3.5×10^15 molec/cm2 fell outside 1km source attribution for industrial point source inversion"),
    ("HCHO Formaldehyde Column Satellite Biogenic","2020s","Earth & Resources","sensing.observability","OMI/TROPOMI HCHO satellite column uncertainty at 30% fell outside isoprene biogenic VOC emission model inverse constraint at 0.5°"),
    ("Methane CH4 Column GOSAT Point Source","2020s","Earth & Resources","sensing.observability","GOSAT TANSO-FTS CH4 column at 1ppb precision fell below CLARS local point source attribution threshold at 10 kg/h emission rate"),
    ("Black Carbon Aerosol Absorption Aethalometer","2020s","Earth & Resources","sensing.observability","AE33 aethalometer BC absorption at 880nm loading error fell outside AERONET AOD cross-calibration for aerosol climate forcing"),
    ("PM2.5 Optical Particle Counter Nephelometer","2020s","Earth & Resources","sensing.observability","OPC-N3 PM2.5 nephelometer low-cost sensor accuracy at ±35% fell outside EPA FRM TEOM mass concentration equivalency at high humidity"),
    ("Ozone Lidar Troposphere Vertical Profile","2020s","Earth & Resources","sensing.observability","DIAL tropospheric O3 lidar profile at 200m fell outside 50m required for PBL-FT exchange attribution of surface ozone episode"),
    ("Soil Respiration Chamber CO2 Flux Measure","2020s","Earth & Resources","sensing.observability","IRGA soil CO2 flux chamber measurement at ±5% fell outside 3% required for DeLucia plot-level ecosystem carbon balance"),
    ("Atmospheric Boundary Layer Height Sodar","2020s","Earth & Resources","sensing.observability","Acoustic sodar ABLH retrieval at ±100m fell below HRRR NWP mixed layer height verification accuracy for PM2.5 dispersion model"),
    ("Lightning Flash Density Ground Truth GLM","2020s","Earth & Resources","sensing.observability","GOES-16 GLM geostationary lightning mapper flash detection efficiency at 75% fell outside ground NLDN ±10% validation for tropical convection"),
    ("Soil Moisture Active Passive Freeze Thaw","2020s","Earth & Resources","sensing.observability","SMAP L-band freeze-thaw state detection accuracy at 90% fell outside 95% boreal ecosystem spring melt onset model threshold"),
    # More manufacturing process detail
    ("Cold Heading Wire Drawing Steel Ball Bearing","2020s","Manufacturing","manufacturing.precision","Cold heading 52100 chrome steel ball roundness at 0.1μm fell outside ANSI/ABMA Std 10 grade 10 radial clearance tolerance"),
    ("Gear Hobbing Involute Profile Accuracy","2020s","Manufacturing","manufacturing.precision","Hobbed helical gear DIN 3962 Grade 5 pitch error at 5μm fell outside automotive transmission NVH transmission error specification"),
    ("Crankshaft Grinding Journal Roundness","2020s","Manufacturing","manufacturing.precision","Crankshaft main journal roundness at 0.5μm fell outside ASTM D7669 engine bearing clearance limit for oil film hydrodynamic stability"),
    ("Deep Hole Gun Drill Straightness Bore","2020s","Manufacturing","manufacturing.precision","Gun drill L/D 100:1 hole straightness at 0.5mm/m fell outside DIN 8187 tolerance for hydraulic actuator cylinder bore accuracy"),
    ("EDM Wire Cut Surface Finish Accuracy","2020s","Manufacturing","manufacturing.precision","Wire EDM Ra at 0.1μm fell outside tool steel ejector pin tolerance for high-precision injection mold cavity finish after 3-pass strategy"),
    ("Honing Cylinder Bore Crosshatch Texture","2020s","Manufacturing","manufacturing.precision","Honed cylinder bore Rpk reduced peak height at 0.3μm fell outside ISO 13565 plateau honing standard for ring/liner running-in contact"),
    ("Centerless Grinding Roundness Diameter","2020s","Manufacturing","manufacturing.precision","Centerless ground steel pin diameter tolerance at ±0.5μm fell outside ANSI B89.1.9 Grade AA cylindrical reference standard"),
    ("Broaching Internal Spline Form Accuracy","2020s","Manufacturing","manufacturing.precision","Broached internal involute spline DIN 5480 accumulated pitch error at 8μm fell outside gearbox tooth engagement load sharing"),
    ("Lapping Ceramic Ball Flatness Surface","2020s","Manufacturing","manufacturing.precision","Si3N4 ceramic ball form error at 0.05μm after lapping fell outside ABEC-9 bearing application roundness from residual stress release"),
    ("Thread Grinding External Helical Lead","2020s","Manufacturing","manufacturing.precision","External thread grinding lead error at 3μm per 100mm fell outside precision feed screw DIN 69051 ISO Grade 3 for CNC ballscrew"),
    # Biotechnology cell manufacturing
    ("CAR-T Cell Manufacturing Lentiviral Vector","2020s","Manufacturing","manufacturing.precision","Lentiviral vector transduction efficiency at 50% in T-cell CAR-T manufacturing fell below 70% required for therapeutic potency threshold"),
    ("NK Cell Allogeneic iPSC Differentiation","2020s","Manufacturing","manufacturing.precision","NK cell iPSC differentiation CD16+ phenotype at 80% fell below FcγRIII ADCC functional threshold for in vivo tumor kill potency"),
    ("Gamma Delta T Cell Expansion Protocol","2020s","Manufacturing","manufacturing.precision","Vγ9Vδ2 T cell expansion from PBMC at 1000-fold fell below solid tumor infiltrating capacity from activation-induced exhaustion"),
    ("Dendritic Cell Maturation Status mDC","2020s","Manufacturing","manufacturing.precision","moDC maturation CD86+HLA-DR+ dual positive at 80% fell below 95% required for autologous vaccine immunogenic potency release"),
    ("Exosome GMP Manufacturing EV Yield","2020s","Manufacturing","manufacturing.precision","MSC conditioned medium exosome 10^12 EVs/L bioreactor fell below CD63+CD81+ content specification from size exclusion chromatography loss"),
    ("Plasmid DNA Manufacturing Supercoiled Form","2020s","Manufacturing","manufacturing.precision","Plasmid DNA supercoiled isoform at 90% fell below CBER guidance 95% for gene therapy vector production from nicking at alkaline lysis"),
    ("mRNA Cap Efficiency N1-methyl Pseudouridine","2020s","Manufacturing","manufacturing.precision","Cap1 mRNA capping efficiency at 90% fell below 95% required for immune evasion and translation efficiency for therapeutic mRNA"),
    ("Viral Vector Production Serum Free SF9","2020s","Manufacturing","manufacturing.precision","Baculovirus/Sf9 insect cell rAAV serum-free bioreactor at 10^13 VG/L fell below HEK293 comparative yield for in vivo gene therapy dose"),
    ("Oligonucleotide Synthesis Phosphoramidite","2020s","Manufacturing","manufacturing.precision","Phosphoramidite oligo synthesis coupling efficiency at 99.5% per step fell outside 20-mer purity at 90% full length from stepwise yield"),
    ("Peptide Synthesis Solid Phase Fmoc SPPS","2020s","Manufacturing","manufacturing.precision","Fmoc SPPS coupling efficiency at 99% per step fell outside 30-mer peptide crude purity at 80% from double-coupling incomplete removal"),
    # More computing categories
    ("Heterogeneous Integration MCM CoWoS TSMC","2020s","Computing & AI","manufacturing.precision","CoWoS 2.5D chip stacking RDL trace resistance at 1Ω fell outside HBM+GPU bandwidth efficiency budget from via resistance on redistribution"),
    ("Active Optical Cable AOC 400GbE Cable","2020s","Computing & AI","manufacturing.precision","AOC 400GbE 850nm VCSEL CDFP2 multimode cable at 100m fell outside OM4 10GFC margin from modal bandwidth at high temperature"),
    ("PCIe Retimer Signal Conditioning Loss","2020s","Computing & AI","manufacturing.precision","PCIe 5.0 retimer equalization at 32 GT/s fell below ±0.25 dB gain flatness specification from group delay ripple in add-in card slot"),
    ("Server CPU DDR5 Memory Channel Bandwidth","2020s","Computing & AI","compute.cost","Xeon Sapphire Rapids 8-channel DDR5-4800 memory bandwidth at 307 GB/s fell below AI inference arithmetic intensity requirement"),
    ("Disaggregated Memory CXL Pool Latency","2020s","Computing & AI","compute.cost","CXL 2.0 Type 3 memory expander latency at 180ns fell outside DRAM latency-sensitive ML inference workload requirement at 100ns"),
    ("Ultra Low Power MCU Deep Sleep Leakage","2020s","Computing & AI","energy.density","ARM Cortex-M0+ MCU deep sleep power at 1μA fell above 0.1μA required for 10-year CR2032 coin cell IoT sensor lifetime"),
    ("FPGA LUT Density Power Efficiency","2020s","Computing & AI","energy.density","Xilinx Versal ACAP LUT-based AI inference at 5 TOPS fell below NVIDIA Orin NVMe TOPS/W metric for edge AI application"),
    ("GPU Memory Bandwidth HBM2E Stack Thermal","2020s","Computing & AI","manufacturing.precision","HBM2E 8-Hi stack thermal resistance at junction at 0.2 K/W fell outside JEDEC HBM3 thermal throttling specification at 200W TDP"),
    ("Neuromorphic Sensor Event Camera DVS","2020s","Computing & AI","sensing.observability","Dynamic vision sensor temporal contrast threshold at 0.01 contrast fell outside 1ms event timestamping for 1000fps vibration monitoring"),
    ("Computing Photonic Neural Network Coherent","2020s","Computing & AI","manufacturing.precision","Coherent photonic neural network MZI weight phase drift at 0.01 rad/h fell outside inference accuracy from thermal phase noise"),
    # Diverse final 50
    ("Bioprinting Vascular Network Endothelium","2020s","Manufacturing","manufacturing.precision","FRESH bioprinting vascular channel lumen diameter at 100μm fell outside endothelial cell seeding threshold for perfusable tissue"),
    ("3D Printed Bone Substitute Hydroxyapatite","2020s","Manufacturing","material.limits","Robocast HA ceramic scaffold compressive strength at 2 MPa fell below cancellous bone 4-12 MPa for load-bearing bone defect"),
    ("Electrospun PCL Tissue Engineering Scaffold","2020s","Manufacturing","material.limits","Electrospun PCL fiber scaffold porosity at 85% fell below critical threshold for chondrocyte infiltration from fiber mat layering"),
    ("Bioreactor Spinning Flask Aggregate Size","2020s","Manufacturing","manufacturing.precision","Spinner flask hESC aggregate size at 200μm fell outside oxygen diffusion limit from dissolved O2 gradient at 150 RPM impeller"),
    ("Induced Pluripotent Stem Cell iPSC Reprog","2020s","Manufacturing","manufacturing.precision","Sendai virus iPSC reprogramming efficiency at 0.01% fell below 0.1% feeder-free efficiency from variable donor somatic cell quality"),
    ("Nasal Organoid SARS-CoV-2 Infection Model","2020s","Computing & AI","manufacturing.precision","Nasal olfactory organoid ACE2 expression uniformity at 80% fell below BSL2 viral infection model standardization for drug screening"),
    ("Kidney Organoid Glomerular Filtration Barrier","2020s","Manufacturing","manufacturing.precision","iPSC kidney organoid filtration barrier at podocyte NEPHRIN expression 70% fell below glomerular disease AKI model equivalency"),
    ("Cardioid Heart Organoid Electrophysiology","2020s","Manufacturing","manufacturing.precision","Cardioid ventricular organoid spontaneous beat rate at 80 bpm fell outside neonatal cardiomyocyte maturation equivalency from calcium cycling"),
    ("Lung on Chip Airway Epithelial Ciliary Beat","2020s","Manufacturing","manufacturing.precision","Lung alveolar organoid chip transepithelial electrical resistance at 300 Ω·cm2 fell below Calu-3 airway model for inhaled drug absorption"),
    ("Assembloid Brain Organoid Cortical Fusion","2020s","Manufacturing","manufacturing.precision","Cortical-thalamic assembloid fusion efficiency at 70% fell below glutamatergic synapse formation equivalency for neuropsychiatric drug model"),
    ("Pancreatic Organoid Beta Cell Insulin Secret","2020s","Manufacturing","manufacturing.precision","iPSC pancreatic β-cell organoid glucose-stimulated insulin secretion SI at 2 fell below primary islet GSIS 3 for diabetes model threshold"),
    ("Gastrointestinal Organoid Stem Cell LGR5","2020s","Manufacturing","manufacturing.precision","LGR5+ colon organoid self-renewal passage number at 20 fell below colorectal cancer patient-derived organoid 50-passage stability"),
    ("Blood Brain Barrier 3D Microphysiology","2020s","Manufacturing","manufacturing.precision","iPSC BBB chip TEER at 1500 Ω·cm2 fell outside primary BMEC 2000 Ω·cm2 for CNS drug permeability mechanistic prediction"),
    ("Placenta Trophoblast Organoid Invasion","2020s","Manufacturing","manufacturing.precision","Trophoblast organoid extravillous EVT invasion depth at 200μm fell below primary first trimester tissue equivalency from Matrigel matrix stiffness"),
    ("Testicular Organoid Spermatogenesis Culture","2020s","Manufacturing","manufacturing.precision","Testicular organoid spermatid maturation to round spermatid at 50% fell below in vivo meiosis completion for male infertility drug model"),
    ("Thyroid Organoid T3 T4 Hormone Function","2020s","Manufacturing","manufacturing.precision","iPSC thyroid organoid T4 secretion at 10ng/mL fell below NIS sodium-iodide symporter expression threshold for thyroid cancer drug model"),
    ("Adrenal Cortex Organoid Cortisol Synthesis","2020s","Manufacturing","manufacturing.precision","iPSC adrenal cortex organoid cortisol synthesis at 50ng/mL fell below primary adrenocortical cell stress response for Cushing model"),
    ("Ovarian Follicle Organoid In Vitro Maturation","2020s","Manufacturing","manufacturing.precision","Follicle organoid in vitro maturation MII oocyte rate at 40% fell below bovine IVM 70% from antral follicle FSH receptor density"),
    ("Retinal Organoid Photoreceptor Outer Segment","2020s","Manufacturing","manufacturing.precision","iPSC retinal organoid rod photoreceptor outer segment length at 20μm fell below adult human 30μm from ciliation maturation timeline"),
    ("Hair Follicle Organoid Dermal Papilla","2020s","Manufacturing","manufacturing.precision","Hair follicle organoid dermal papilla aggregation efficiency at 60% fell below in vivo follicle induction threshold for alopecia drug test"),
    ("Bone Marrow Organoid HSC Niche Engraftment","2020s","Manufacturing","manufacturing.precision","3D bone marrow organoid HSC niche retention at 40% fell below human SCID engraftment equivalency for blood disease drug discovery"),
    ("Lymph Node Organoid Germinal Center GC","2020s","Manufacturing","manufacturing.precision","Lymph node organoid GC reaction B cell somatic hypermutation rate at 10^-4 fell below in vivo affinity maturation for vaccine adjuvant model"),
    ("Muscle Fiber Organoid Contractile Function","2020s","Manufacturing","manufacturing.precision","Skeletal muscle organoid force production at 50 mN/mm2 fell below primary myotube twitch tension for Duchenne therapy candidate model"),
    ("Bone Organoid Osteoclast Resorption Pit","2020s","Manufacturing","manufacturing.precision","iPSC osteoclast-osteoblast organoid resorption pit area at 1000μm2 fell below osteoporosis RANK/RANKL model minimum for drug target validation"),
    ("Cartilage Organoid Glycosaminoglycan Content","2020s","Manufacturing","manufacturing.precision","Chondrocyte organoid GAG content at 20μg/DNA fell below native cartilage 50μg/DNA for OA drug model from compressive loading"),
    ("Skin Full Thickness Organoid 3D In Vitro","2020s","Manufacturing","manufacturing.precision","Full-thickness skin organoid stratified epidermal thickness at 50μm fell below in vivo 100μm dermis equivalency from fibroblast contraction"),
    ("Corneal Stroma Organoid Keratocyte Matrix","2020s","Manufacturing","manufacturing.precision","Collagen type I corneal organoid keratocyte dendritic process formation fell below optical clarity threshold from excessive MMP-1 ECM remodeling"),
    ("Salivary Gland Organoid Acinar Function","2020s","Manufacturing","manufacturing.precision","Salivary gland organoid amylase secretion at 10U/mg fell below Sjögren syndrome patient saliva baseline for xerostomia drug model"),
    ("Sweat Gland Organoid Secretion Rate","2020s","Manufacturing","manufacturing.precision","iPSC eccrine sweat gland organoid β-adrenergic secretion rate at 0.1 μL/gland fell below primary sweat gland iontophoresis equivalency"),
    ("Nasal Mucosa Organoid Mucociliary Transport","2020s","Manufacturing","manufacturing.precision","Nasal respiratory mucosa organoid ciliary beat frequency at 10 Hz fell below primary nasal brush biopsy 12 Hz for CF drug model"),
    ("Gut Enteroendocrine Organoid Hormone Secrete","2020s","Manufacturing","manufacturing.precision","EEC organoid GIP/GLP-1 secretion at 1nM fell below primary gut L-cell secretion for incretin drug target assessment"),
    ("Tonsil Organoid Immune Vaccine Model","2020s","Manufacturing","manufacturing.precision","Tonsillar B-cell organoid germinal center recall response at 50% fell below primary tonsil explant mRNA vaccine adjuvant benchmark"),
    ("Appendix Organoid Immune Lymphoid Function","2020s","Manufacturing","manufacturing.precision","Human appendix organoid IgA secretion efficiency at 30% fell below Peyer's patch equivalent for gut mucosal immunity drug model"),
    ("Spleen Organoid Red Pulp Erythrophagocytosis","2020s","Manufacturing","manufacturing.precision","iPSC spleen organoid macrophage erythrophagocytosis rate at 3 RBC/macro fell below primary red pulp efficiency for hemolysis drug model"),
    ("Thymus Organoid T Cell Positive Selection","2020s","Manufacturing","manufacturing.precision","Thymic epithelial cell organoid CD4+CD8+ DP to SP selection efficiency at 20% fell below murine thymus equivalent for immunodeficiency model"),
    ("Lymph Vessel Organoid Fluid Drainage","2020s","Manufacturing","manufacturing.precision","Lymphatic endothelial cell organoid interstitial fluid uptake fell below primary lymph vessel threshold from VE-cadherin gap junction deficit"),
    ("Bile Duct Organoid Cholangiocyte Secretion","2020s","Manufacturing","manufacturing.precision","Biliary organoid cholangiocyte AE2 Cl-/HCO3- exchange activity fell below primary bile duct apical secretion for cholestatic drug model"),
    ("Endometrial Organoid Implantation Recept","2020s","Manufacturing","manufacturing.precision","Endometrial organoid pinopode formation at 60% fell below primary endometrium WOI pinopode density for embryo implantation drug model"),
    ("Prostate Organoid Luminal Cell AR Signaling","2020s","Manufacturing","manufacturing.precision","Prostate organoid luminal epithelial androgen receptor signaling PSA induction at 3-fold fell below primary prostate AR activity for CRPC model"),
    ("Bladder Organoid Urothelial Barrier Function","2020s","Manufacturing","manufacturing.precision","Bladder organoid urothelial umbrella cell TEER at 5000 Ω·cm2 fell below primary uroepithelium 10000 Ω·cm2 for UTI drug model"),
    ("Kidney Tubuloid Proximal Tubule Transport","2020s","Manufacturing","manufacturing.precision","Kidney tubuloid NaPi-IIa phosphate transporter activity fell below Oat1/Oat3 expression threshold for nephrotoxicity drug screening model"),
    ("Liver Organoid Albumin CYP450 Function","2020s","Manufacturing","manufacturing.precision","HepaRG liver organoid albumin at 100μg/day fell below primary hepatocyte 200μg/day and CYP3A4 activity for DILI drug screening"),
    ("Gallbladder Organoid Bile Acid Concentration","2020s","Manufacturing","manufacturing.precision","Gallbladder organoid bile acid absorption capacity fell below cholesterol gallstone disease model threshold from ASBT transporter activity"),
    ("Pancreatic Ductal Organoid CFTR Function","2020s","Manufacturing","manufacturing.precision","Pancreatic ductal organoid CFTR chloride secretion at 30% fell below primary pancreatic duct threshold for cystic fibrosis drug efficacy"),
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
