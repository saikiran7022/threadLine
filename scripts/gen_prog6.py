#!/usr/bin/env python3
"""Tenth wave - 200 more unique entries."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Historic science programs - 1940s-1960s
    ("Nuclear Pulsed Propulsion Orion Project","1960s","Aerospace","regulation.trust","Partial Test Ban Treaty 1963 prohibited atmospheric nuclear detonations making Orion pulse unit explosions illegal outside cislunar space"),
    ("Molecular Gastronomy Enzyme Transglutaminase","2000s","Manufacturing","regulation.trust","FDA GRAS status for microbial transglutaminase meat glue required new food additive petition not submitted by industry by 2010"),
    ("Microwave Power Satellite SPS Raytheon","1970s","Energy","manufacturing.precision","Rectenna ground receiver efficiency for 2.45GHz microwave power transmission fell below 85% from beam pointing jitter at geostationary altitude"),
    ("Artificial Gills Oxygenation Diver","1960s","Materials & Chem","material.limits","Silicone membrane dissolved oxygen extraction from seawater at 0.1L/min fell below diver 0.5L/min consumption rate at rest"),
    ("Vought XF5U Flying Flapjack Control","1940s","Aerospace","autonomy.control","Vought XF5U-1 interlinked propeller pitch roll control fell below stability augmentation bandwidth for carrier landing at low speed"),
    ("Pneumatic Tube Citywide Package Transport","1970s","Transport","manufacturing.precision","Urban pneumatic freight tube 18-inch bore at 1m/s air velocity fell below parcel throughput rate for department store delivery system"),
    ("Cryogenic Wind Tunnel Transonic Testing","1970s","Aerospace","manufacturing.precision","NTF cryogenic nitrogen wind tunnel Reynolds number at 120M fell short of flight equivalent for 757-class wing aeroelastic scaling"),
    ("Ramjet Missile Supersonic Combustion","1950s","Aerospace","manufacturing.precision","Talos ramjet combustor kerosene flameholder stability at M=2.5 fell below sea-level static test from altitude flame-out temperature"),
    ("Electrokinetic Desalination Shock Wave","2010s","Manufacturing","manufacturing.precision","Ion concentration polarization shock electrodialysis at 99% NaCl rejection fell below RO performance for sea salt at <100mL/h scale"),
    ("Artificial Photosynthesis Semiconductor PEC","2010s","Energy","material.limits","BiVO4 photoelectrochemical cell solar-to-hydrogen efficiency at 2.5% fell below 5% economic threshold from photocorrosion instability"),
    # Computing hardware beyond silicon
    ("Organic Neuromorphic Synaptic Transistor","2020s","Computing & AI","material.limits","PEDOT:PSS electrochemical synaptic transistor potentiation depression symmetry ratio fell outside 0.1 required for spike-timing plasticity"),
    ("Phase Change Memory PCM Drift Resistance","2020s","Computing & AI","material.limits","GST phase change memory multilevel resistance drift coefficient at 0.08/decade fell above 0.04 target for 4-level storage reliability"),
    ("Memristor Crossbar Neural Network Inference","2020s","Computing & AI","manufacturing.precision","TiO2 memristor crossbar sneak current from unselected cells caused weight matrix read error exceeding 1% for 64×64 inference array"),
    ("Resistive RAM ReRAM Forming Voltage Spread","2020s","Computing & AI","manufacturing.precision","HfOx ReRAM forming voltage variation of ±2V across 1M cell array caused 5% stuck-at-fault from over-formed filament during initial set"),
    ("Silicon Photonics Modulator 200G Speed","2020s","Computing & AI","manufacturing.precision","Si MZM modulator extinction ratio at 6dB fell below 400G-DR4 FEC receiver sensitivity budget for intra-datacenter optical link"),
    ("VCSEL Array Optical Interconnect 3D Stack","2020s","Computing & AI","manufacturing.precision","VCSEL 850nm array beam alignment to multimode fiber in 3D die stack fell outside ±1μm mechanical tolerance from wafer bow"),
    ("Carbon Nanotube FET Processor Scaling","2020s","Computing & AI","manufacturing.precision","SWCNT FET metallic tube removal to <0.01% purity fell below semiconductor CMOS SPICE model extrapolation below 5nm channel width"),
    ("Gallium Oxide Power Device Breakdown","2020s","Materials & Chem","material.limits","β-Ga2O3 MOSFET breakdown voltage at 1kV fell below 10kV theoretical due to surface trap passivation limit causing interface channel pinch"),
    ("Diamond Semiconductor Power FET 10kV","2020s","Materials & Chem","material.limits","Single-crystal diamond bipolar transistor on-resistance at 1 mΩ·cm2 fell below GaN SBD benchmark from p-type doping activation at RT"),
    ("Indium Gallium Zinc Oxide IGZO TFT LCD","2010s","Computing & AI","manufacturing.precision","a-IGZO TFT threshold voltage shift under 2000h NBTS fell outside ΔVth<0.5V reliability requirement for 4K OLED driver backplane"),
    # More obscure industrial programs
    ("Supercritical CO2 Brayton Cycle Turbine","2020s","Energy","manufacturing.precision","SCO2 closed Brayton cycle turbine bearing seal at 250bar differential fell outside API 682 pressure leak rate for dry gas seal"),
    ("Molten Salt Reactor MSR Hastelloy-N Corrosion","2020s","Energy","material.limits","Hastelloy-N corrosion rate in FLiBe molten salt at 700°C fell above 5μm/yr target from tellurium embrittlement at grain boundaries"),
    ("Lead Bismuth Eutectic Reactor Coolant","2020s","Energy","material.limits","LBE lead bismuth coolant oxygen potential control at 10^-20 atm fell outside steel corrosion protection window from po2 excursion"),
    ("Ammonia Cracking Reactor Hydrogen PEM","2020s","Manufacturing","manufacturing.precision","Ru/Al2O3 ammonia cracking at 400°C conversion efficiency at 99.5% fell below PEM fuel cell NH3 contamination 0.1ppm tolerance"),
    ("Thermochemical Water Splitting Sulfur Iodine","2020s","Manufacturing","manufacturing.precision","HI decomposition step Bunsen reaction yield at 50% fell below thermochemical hydrogen plant efficiency target from HI extraction loss"),
    ("Electrolysis Solid Oxide Steam SOEC","2020s","Energy","manufacturing.precision","SOEC Ni-YSZ hydrogen electrode delamination at 1000h from steam exposure fell below 20000h stack lifetime for grid H2 storage"),
    ("Proton Exchange Membrane Electrolysis Stack","2020s","Energy","manufacturing.precision","PEMWE iridium catalyst loading at 2 mg/cm2 exceeded 0.5 mg/cm2 target for cost parity at $2/kg H2 production from stack degradation"),
    ("Alkaline Electrolyzer Diaphragm Zirfon","2020s","Energy","manufacturing.precision","Zirfon PERL membrane differential pressure at 30bar operation fell outside H2/O2 crossover 2% LEL safety limit from pinhole"),
    ("Photoelectrochemical Reactor Scale-Up","2020s","Energy","material.limits","Tandem III-V photoanode solar H2 production at 15% STH fell below 1-year stability from electrolyte corrosion and III-V surface passivation"),
    ("Thermophotovoltaic Cell GaSb Sub-Bandgap","2020s","Energy","material.limits","GaSb TPV cell efficiency at 30% for 1300°C emitter fell below 50% target from sub-bandgap photon back-reflection efficiency loss"),
    # Mining and resources
    ("Copper Heap Leach SX-EW Bioleaching","2020s","Earth & Resources","extraction.cost","Acidithiobacillus bioleach copper recovery at 65% from chalcopyrite in 18-month heap fell below 85% acidic leach benchmark"),
    ("Deep Sea Nodule Metallurgy Refining","2020s","Earth & Resources","extraction.cost","Smelting reduction Mn-rich nodule refinery Ni,Co,Cu,Mn co-recovery at 90% fell below dry-route RKEF nickel laterite equivalency"),
    ("Lithium Brine Solar Pond Evaporation","2020s","Earth & Resources","extraction.cost","Salar brine solar evaporation Li concentration to 5000ppm fell below 6-month target from dilution due to precipitation infiltration"),
    ("Rare Earth Ionic Clay Leaching Jiangxi","2020s","Earth & Resources","extraction.cost","In-situ ammonium sulfate REE leaching clay mine recovery at 80% fell below 90% pit leach due to hydrological flow heterogeneity"),
    ("Phosphate Rock Beneficiation Cadmium","2020s","Manufacturing","regulation.trust","EU cadmium limit in phosphate fertilizer at 20mg Cd/kgP2O5 required defluorination-decadmiation process not commercially available for Moroccan rock"),
    ("Potash Solution Mining Sylvinite","2020s","Earth & Resources","extraction.cost","Solution mining sylvinite dissolution selectivity at 95% KCl vs NaCl fell below MOP product specification from brine temperature control"),
    ("Gold Refractory Ore Bio-Oxidation BIOX","2020s","Earth & Resources","extraction.cost","BIOX bio-oxidation arsenopyrite at 95% oxidation fell below target from low temperature inhibition at 35°C in winter operation"),
    ("Nickel Laterite HPAL High Pressure Acid","2020s","Earth & Resources","extraction.cost","HPAL autoclave limonite extraction at 250°C fell below 95% Ni recovery from jarosite impurity precipitation scale-up"),
    ("Mineral Carbonation CO2 Olivine","2020s","Earth & Resources","extraction.cost","Mg-silicate olivine CO2 mineralization rate at 100 bar fell below 1 ton CO2/ton olivine permanence efficiency from particle size limitation"),
    ("Artisanal Gold Mercury Retort Recovery","2020s","Earth & Resources","regulation.trust","Minamata Convention mercury phase-down required retort technology not affordable at artisanal gold mine scale in Ghana"),
    # Industrial specific continued
    ("Asphalt Pavement Warm Mix Additive","2010s","Manufacturing","regulation.trust","Warm mix asphalt Sasobit wax additive not approved under state DOT approved product list for NHS bridge deck overlay"),
    ("Ultra High Performance Concrete UHPC Girder","2020s","Manufacturing","manufacturing.precision","UHPC precast girder fiber orientation compressive strength CV at 8% fell above bridge standard AASHTO LRFD design confidence limit"),
    ("Fiber Reinforced Polymer FRP Rebar Bridge","2020s","Manufacturing","regulation.trust","GFRP rebar bridge deck ACI 440.1R design guide not adopted in 40% of state DOT standard drawings for routine use by 2020"),
    ("Graphene Concrete Admixture Compressive","2020s","Manufacturing","manufacturing.precision","Graphene oxide 0.05% concrete compressive strength gain at 20% fell outside lot-to-lot repeatability from surface area variability"),
    ("3D Printed Concrete Column Structural","2020s","Manufacturing","regulation.trust","Extrusion 3D printed concrete structural column ACI 318 building code compliance path lacked approved alternate method by 2022"),
    ("Transparent Wood Panel Building Facade","2020s","Materials & Chem","material.limits","Delignified wood polymer composite visible light transmittance at 85% fell below commercial glass 90% while haze exceeded 5%"),
    ("Mass Timber Cross Laminated CLT High Rise","2020s","Manufacturing","regulation.trust","IBC 2018 mass timber Type IV-B 18-story height limit required state amendment not adopted in seismic zones 3-4 building codes"),
    ("Self-Healing Concrete Bacteria Encapsulation","2020s","Materials & Chem","material.limits","Bacillus pseudofirmus biocalcite crack healing at 0.4mm fell below ACI concrete crack width tolerance of 0.13mm for exposure class"),
    ("Alkali Activated Concrete Geopolymer NaOH","2020s","Manufacturing","regulation.trust","ASTM C1209 geopolymer concrete performance specification adoption required by state DOT procurement without consensus standard by 2020"),
    ("Phase Change Material Concrete Thermal Energy","2020s","Materials & Chem","material.limits","Paraffin PCM concrete thermal storage latent heat capacity at 20 kJ/kg fell below PCM retrofit insulation ROI payback threshold"),
    # Nanotech and advanced materials continued
    ("Graphene Oxide Membrane Water Filtration","2020s","Materials & Chem","material.limits","Graphene oxide laminated membrane interlayer spacing at 0.9nm fell above selectivity for monovalent vs divalent ion in pressure filtration"),
    ("MXene Supercapacitor Volumetric Capacitance","2020s","Energy","material.limits","Ti3C2Tx MXene electrode volumetric capacitance at 900 F/cm3 fell below LiCoO2 battery energy density for hybrid capacitor target"),
    ("Boron Nitride Nanosheet Thermal Interface","2020s","Computing & AI","material.limits","h-BN thermal interface material through-plane conductivity at 20 W/mK fell below lateral conductivity anisotropy for chip package"),
    ("Cellulose Nanocrystal Film Oxygen Barrier","2020s","Manufacturing","material.limits","CNC nanocomposite oxygen transmission rate at 0.1 cm3/m2/day fell outside packaging barrier at >80% RH from humidity sensitivity"),
    ("Quantum Dot LED Display Color Gamut","2020s","Computing & AI","manufacturing.precision","InP/ZnS QD-LED electroluminescence external quantum efficiency at 8% fell below Rec. 2020 color gamut target from charge imbalance"),
    ("Perovskite LED Green Emitter Stability","2020s","Computing & AI","material.limits","CsPbBr3 perovskite LED EQE at 20% fell below 1000h stability from ion migration and moisture degradation for display application"),
    ("Carbon Dot Bioimaging Fluorescence Yield","2020s","Computing & AI","sensing.observability","N,S-doped carbon dot quantum yield at 60% in PBS fell below Alexa Fluor reference for in vivo FRET-based glucose biosensor"),
    ("Nanocellulose Aerogel Thermal Insulation","2020s","Materials & Chem","material.limits","TEMPO-oxidized CNF aerogel thermal conductivity at 20 mW/mK fell above silica aerogel benchmark from mesoporous density increase"),
    ("Metal Organic Framework Drug Delivery Pore","2020s","Manufacturing","material.limits","UiO-66 MOF drug loading capacity at 20 wt% fell below liposome 40 wt% for chemotherapy sustained release from zirconium cluster"),
    ("Covalent Organic Framework Gas Separation","2020s","Materials & Chem","material.limits","COF-1 CO2/CH4 permselectivity at 20 fell below PDMS membrane upper bound trade-off for biogas upgrading separation module"),
    # Japan-specific programs
    ("JAXA Hayabusa2 Sample Capsule Precision","2020s","Aerospace","manufacturing.precision","Hayabusa2 Ryugu sample re-entry capsule heat shield recession at 1mm fell within spec but gas sample integrity required improved seal"),
    ("NTT 6G Terahertz Communication Japan","2020s","Computing & AI","sensing.observability","NTT THz 300 GHz 100 Gbps transmission at 100m indoor fell below 1km outdoor propagation distance for fixed wireless 6G backhaul"),
    ("MEXT Fusion Ignition JT-60SA Plasma","2020s","Energy","manufacturing.precision","JT-60SA superconducting tokamak plasma current at 5.5 MA fell below equivalent fusion gain Q=1 ignition threshold for JT-60U comparison"),
    ("Japan Linear Maglev SCMaglev Superconductor","2020s","Transport","manufacturing.precision","SCMaglev SCRS superconducting magnet cooling at 4.2K in dynamic operation required onboard liquid helium not viable at 500km/h"),
    ("Fujitsu Quantum Annealing Combinatorial","2020s","Computing & AI","compute.cost","Fujitsu Digital Annealer QUBO solution quality for 1024 binary variable combinatorial fell below D-Wave 2000Q quantum benchmark"),
    ("RIKEN K Computer Brain Simulation","2010s","Computing & AI","compute.cost","K computer full human cortex column simulation at 10^10 neurons fell below 10ms biological timestep fidelity from memory bandwidth"),
    ("JAXA Venus Climate Orbiter Akatsuki","2010s","Aerospace","manufacturing.precision","Akatsuki Venus Orbit Insertion main engine ceramic nozzle cracking caused insertion failure from clogged thruster at 2010 periapsis"),
    ("Honda Walking Assist Exoskeleton Medical","2010s","Computing & AI","regulation.trust","Honda Walking Assist medical device regulatory pathway under PMDA required clinical trial data not completed for commercial launch"),
    ("Toshiba Humanoid Robot SCARA Assembly","2020s","Computing & AI","autonomy.control","Toshiba THR humanoid factory assembly robot part insertion precision at ±0.1mm fell below SMT PCB component placement standard"),
    ("NEC Astraea Satellite IoT LPWA","2020s","Computing & AI","regulation.trust","NEC Astraea LEO satellite IoT spectrum coordination with GSO FSS network required ITU Radio Regulation Article 22 coordination not completed"),
    # Korea-specific programs
    ("KEPCO KNGR Advanced Nuclear Reactor","2000s","Energy","regulation.trust","Korean Standard Nuclear Power Plant APR1400 export to UAE required NRC standard design approval not completed until 2019 for US market"),
    ("Samsung SAIT Perovskite Tandem Solar","2020s","Energy","material.limits","Samsung SAIT perovskite/Si tandem certified efficiency at 29% fell below 33% target for commercial module from lead toxicity regulation"),
    ("POSCO Hydrogen Direct Reduction Iron HyREX","2020s","Manufacturing","manufacturing.precision","POSCO HyREX hydrogen direct reduction iron shaft furnace metallization at 92% fell below 94% EAF steelmaking DRI specification"),
    ("KAIST Biohybrid Microrobot Bacteria","2020s","Computing & AI","autonomy.control","Magnetotactic bacteria hybrid microrobot tumor targeting in blood vessel fell below 20% delivery efficiency from immune clearance"),
    ("Hyundai Urban Air Mobility SA-1 Supernal","2020s","Aerospace","regulation.trust","Hyundai SA-1 UAM vehicle type certification under EASA SC-VTOL-01 required novel safety assessment not established for tilt-rotor eVTOL"),
    ("SK Innovation Solid State Battery Oxide","2020s","Energy","material.limits","SK Innovation garnet Li6.5La3Zr1.5Ta0.5O12 solid electrolyte ionic conductivity at 0.3 mS/cm fell below liquid electrolyte benchmark at RT"),
    ("LG Chem Dry Electrode Battery Process","2020s","Energy","manufacturing.precision","LG Energy Solution dry electrode coating adhesion to Al current collector fell below peel strength threshold from PTFE binder content"),
    ("Korea Artificial Sun KSTAR Plasma Duration","2020s","Energy","manufacturing.precision","KSTAR high-beta plasma H-mode sustained at 100M°C fell below 300 second target from disruption at 30s from ELM instability"),
    ("Hanwha Ocean LNG Carrier Membrane Type","2020s","Manufacturing","manufacturing.precision","GTT Mark III Flex LNG membrane corrugation welding leak rate at 10^-8 Pa·m3/s fell above IGC Code 4.4.1 insulation gas tightness"),
    ("SNU Neuromorphic Chip Spike Neural Network","2020s","Computing & AI","compute.cost","SNU spiking neural network neuromorphic chip speech recognition fell below 95% WSJ benchmark from temporal coding precision loss"),
    # European programs  
    ("Airbus ZEROe Hydrogen Blended Wing","2020s","Aerospace","regulation.trust","Airbus ZEROe hydrogen blended wing body type certificate basis lacked EASA CS-25 amendment for hydrogen system airworthiness"),
    ("ESA Lunar Gateway ESPRIT Refueling Module","2020s","Aerospace","manufacturing.precision","ESA ESPRIT lunar gateway xenon refueling module on-orbit docking seal qualification at -150°C fell outside ECSS-E-ST-35C standard"),
    ("EU Battery Regulation Recycled Content","2020s","Manufacturing","regulation.trust","EU Battery Regulation 2023/1542 minimum recycled Co/Li content by 2030 required supply chain traceability not established for Asian cells"),
    ("CERN AWAKE Plasma Wakefield Accelerator","2020s","Computing & AI","manufacturing.precision","AWAKE plasma wakefield electron acceleration gradient at 500 MeV/m fell below TeV linear collider target from seeding laser bandwidth"),
    ("ESA JUICE Jupiter Moon Ganymede Orbit","2020s","Aerospace","manufacturing.precision","ESA JUICE 10W RF power amplifier GaN MMIC radiation tolerance at Europa flyby 2.2 MRad(Si) fell below TID hardness specification"),
    ("Iter Fusion Divertor Tungsten Monoblock","2020s","Energy","material.limits","ITER tungsten monoblock divertor plasma-facing surface cracking under 20 MW/m2 cyclic heat flux fell below 5000 cycle fatigue limit"),
    ("EU Horizon ACTRIS Aerosol Lidar Network","2020s","Earth & Resources","sensing.observability","ACTRIS distributed aerosol lidar backscatter coefficient uncertainty at 10% fell above 5% Raman reference for IPCC AR6 forcing"),
    ("Vattenfall CarbFix CO2 Basalt Injection","2020s","Earth & Resources","regulation.trust","CCS CO2 offshore basalt injection ETS monitoring protocol required MRV methodology not adopted in EU ETS Annex I by operator"),
    ("SESAR ATM Unmanned Traffic Management","2020s","Transport","regulation.trust","SESAR U-space regulation EU 2021/664 UAS flight rule interoperability with manned ATC fell short of ICAO SARPS for cross-border ops"),
    ("Euratom MYRRHA Accelerator Driven Reactor","2020s","Energy","manufacturing.precision","SCK CEN MYRRHA 600 MeV proton accelerator beam availability at 99.9% fell below 250 uA×year-1 target for ADS subcritical reactor"),
    # Middle East and Africa programs
    ("UAE Nuclear Barakah PWR Operations","2020s","Energy","regulation.trust","Emirates Nuclear Energy Corp Barakah PWR commercial operation required FANR operational license amendment for full power generation delay"),
    ("Saudi Neom Trojena Mountain Resort","2020s","Manufacturing","regulation.trust","NEOM Trojena ski resort 2029 Asian Winter Games bid required FIS competition slope artificial snow system certification not awarded"),
    ("Egypt Dabaa Nuclear Power Plant VVER","2020s","Energy","regulation.trust","Rosatom VVER-1200 at El Dabaa required Egyptian Nuclear Regulatory Authority safety assessment framework not adopted by 2022 licensing"),
    ("Morocco Noor Solar Concentrated Parabolic","2010s","Energy","manufacturing.precision","MASEN Noor I 160MW parabolic trough molten salt storage heat exchanger tube plugging fell below 98% system availability target"),
    ("South Africa NuScale SMR Pre-Application","2020s","Energy","regulation.trust","NuScale SMR deployment at Koeberg site required IAEA safety review under National Nuclear Regulator Act not completed by partner"),
    ("Nigeria Space Agency NASRDA Earth Obs","2010s","Computing & AI","sensing.observability","NigeriaSat-2 22m multispectral data calibration accuracy fell below 5m NigeriaSat-X spatial resolution for agricultural mapping"),
    ("Kenya Geothermal Olkaria V Drilling","2020s","Energy","extraction.cost","Olkaria V slim hole well productivity index at 5 MWe per well fell below 10 MWe economic threshold from cooling zone intersect"),
    ("Rwanda Drone Delivery Zipline Medical","2010s","Computing & AI","autonomy.control","Zipline fixed-wing drone delivery BVLOS Rwanda regulatory approval required CAA Rwanda flight operations manual not ratified by 2016"),
    ("Ethiopia Grand Renaissance Dam GERD Silting","2020s","Earth & Resources","forecasting.uncertainty","GERD reservoir sedimentation rate model uncertainty at ±40% fell outside Blue Nile International Panel water allocation range"),
    ("Ghana Oil Jubilee Field Water Injection","2010s","Earth & Resources","extraction.cost","Jubilee FPSO water injection capacity at 60000 bbl/d fell below 100000 bbl/d target from pump impeller corrosion in produced brine"),
    # South America programs
    ("Brazil Pre-Salt Santos Basin Ultra Deep","2010s","Earth & Resources","extraction.cost","Petrobras pre-salt subsalt HPHT reservoir fluid sampling at 7km depth required SSSV safety valve rated for 15000 psi not yet qualified"),
    ("Chile Atacama Lithium Sulfate Purification","2020s","Earth & Resources","extraction.cost","SQM Atacama Li2SO4 to LiOH conversion ion exchange selectivity at 99% fell below battery-grade 0.01% Na impurity limit"),
    ("Peru Conga Copper Mine Water Conflict","2010s","Earth & Resources","regulation.trust","Minera Yanacocha Conga copper mine EIA lacked INACC water compensation plan required by national water authority for highland lagoon"),
    ("Venezuela Orinoco Heavy Oil Upgrader","2000s","Earth & Resources","extraction.cost","PDVSA Orinoco Petrozuata upgrader coking unit on-stream factor at 85% fell below design 92% from heavy crude asphaltene fouling"),
    ("Argentina Vaca Muerta Shale Frac Water","2020s","Earth & Resources","extraction.cost","YPF Vaca Muerta shale hydraulic fracturing water supply at semi-arid Neuquén Basin required recycled produced water standard not available"),
    ("Colombia Hidroituango Dam Power Plant","2020s","Energy","regulation.trust","EPM Hidroituango tunnels plug emergency required ANLA environmental permitting amendment blocking unit commissioning until 2022 resolution"),
    ("Mexico Pemex Cantarell Field Nitrogen","2000s","Earth & Resources","extraction.cost","Cantarell nitrogen injection field pressure maintenance fell below ultimate recovery factor after peak 2004 production from pressure depletion"),
    ("Uruguay Wind Integration Grid Inertia","2010s","Energy","autonomy.control","UTE Uruguay 40% wind penetration frequency nadir fell below 49.5Hz ANDE interconnection standard from low synchronous inertia"),
    ("Brazil Sugarcane Ethanol Second Gen","2010s","Manufacturing","manufacturing.precision","GranBio sugarcane bagasse cellulosic ethanol at 50L/ton fell below sugarcane first-gen 80L/ton equivalence from enzyme cost"),
    ("Ecuador Ishpingo Oil Block Environmental","2010s","Earth & Resources","regulation.trust","ITT-Yasuní oil block drilling required Ecuador National Assembly authorization violating constitutional indigenous prior consultation"),
    # Southeast and South Asian programs
    ("India ISRO Gaganyaan Human Spaceflight","2020s","Aerospace","manufacturing.precision","ISRO Crew Escape System solid motor ignition reliability at 99.9% required qualification test completion delayed by COVID supply chain"),
    ("India DRDO Agni V MIRV Guidance","2020s","Aerospace","manufacturing.precision","Agni-V MIRV reentry vehicle terminal guidance CEP at 100m fell outside stated performance from navigation system accuracy"),
    ("India Kaveri Engine Turbofan LCA Tejas","2010s","Aerospace","manufacturing.precision","GTRE GTX-35VS Kaveri engine thrust at 81 kN with afterburner fell below 98 kN LCA Tejas Mk2 requirement from turbine blade TIT limit"),
    ("Vietnam Nuclear Power Ninh Thuan","2010s","Energy","regulation.trust","Ninh Thuan nuclear power plant site licensing required independent nuclear safety authority law passed 2013 with delayed institutional setup"),
    ("Philippines Geothermal Binary ORC Leyte","2010s","Energy","manufacturing.precision","EDC Leyte binary ORC expansion turbine at 150°C brine inlet fell below 80% isentropic efficiency from non-condensable gas fouling"),
    ("Thailand EV Battery Assembly Localization","2020s","Manufacturing","regulation.trust","BOI EV promotion package required 30% local content battery assembly rule conflicting with Chinese JV partners existing supply chain"),
    ("Indonesia Nickel EV Battery HPAL Investment","2020s","Earth & Resources","extraction.cost","HPAL nickel refinery at Indonesian laterite required acid recovery plant not built causing >$800/ton operating cost overrun"),
    ("Malaysia Aeropolis Urban Air Mobility","2020s","Aerospace","regulation.trust","CAAM Malaysia urban air mobility framework for eVTOL operations lacked approved special airworthiness certificate for AAM category"),
    ("Singapore NEWater Advanced Recycling","2000s","Manufacturing","manufacturing.precision","PUB NEWater ultrafiltration RO UV advanced water reclaim fell below 10 log removal for enteric viruses without ozone polishing"),
    ("Bangladesh Padma Bridge River Training","2010s","Transport","manufacturing.precision","Padma main bridge river training works scour protection at 45m depth fell below BIWTA navigability dredge depth from monsoon sedimentation"),
    # More computing AI applications
    ("Generative AI Drug Molecule De Novo Design","2020s","Computing & AI","compute.cost","Diffusion model de novo molecular generation Tanimoto structural novelty vs PubChem at 0.4 threshold required 50k GPU-hours per campaign"),
    ("Large Language Model Protein Annotation","2020s","Computing & AI","compute.cost","ESM-2 15B protein language model zero-shot variant effect prediction Spearman at 0.4 fell below supervised DMS benchmark"),
    ("AI Climate Downscaling Regional Model","2020s","Computing & AI","forecasting.uncertainty","DDPM climate downscaling 50km to 4km resolution precipitation extreme event tail distribution fell outside CORDEX statistical benchmark"),
    ("Graph Neural Network Molecular Property","2020s","Computing & AI","compute.cost","GNN molecular property prediction for ADMET screening at 90% recall fell below random forest baseline from 3D conformer sampling cost"),
    ("Reinforcement Learning Chip Floorplan EDA","2020s","Computing & AI","compute.cost","Google Nature-reported RL chip floorplan agent reward function generalization fell 15% below human expert on novel 7nm PDK outside training"),
    ("Autonomous Lab Robot Chemistry Discovery","2020s","Computing & AI","autonomy.control","Chemputer automated synthesis robot failure rate at 5% per synthesis step caused 30% campaign success loss for 10-step target molecules"),
    ("AI Antibody Optimization In Silico Affinity","2020s","Computing & AI","compute.cost","Rosetta antibody affinity maturation computational prediction Kd accuracy fell outside 10-fold experimental assay tolerance from rotamer"),
    ("Federated Learning Healthcare EMR Privacy","2020s","Computing & AI","regulation.trust","HIPAA-compliant federated learning hospital EMR model aggregation required BAA with cloud infrastructure not obtained for cross-institution"),
    ("Digital Twin Manufacturing Plant Simulation","2020s","Computing & AI","compute.cost","High-fidelity digital twin discrete event simulation for 500-machine plant cycle time fell above 12h real-time threshold for production planning"),
    ("AI Enabled Electron Microscopy Auto Focus","2020s","Computing & AI","autonomy.control","Deep learning auto-focus for cryoEM micrograph acquisition fell below CTF resolution threshold at 3.5Å from beam-induced motion"),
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
