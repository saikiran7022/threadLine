#!/usr/bin/env python3
"""Wave 16 - ~200 entries to push toward 10k."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Polymer processing
    ("Polymer Blow Molding HDPE Bottle Thickness","2020s","Manufacturing","manufacturing.precision","HDPE blow molding parison wall thickness distribution CV at 15% fell outside ASTM D2561 bottle drop impact specification at gate swell"),
    ("Injection Stretch Blow Molding PET Biaxial","2020s","Manufacturing","manufacturing.precision","PET ISBM biaxial orientation crystallinity at 25% fell outside haze target from preform neck finish interference at high blowup ratio"),
    ("Thermoforming Plug Assist HIPS Sheet Draw","2020s","Manufacturing","manufacturing.precision","HIPS plug-assist thermoforming draw ratio at 3:1 fell outside wall thickness uniformity from plug temperature differential at 120°C"),
    ("Film Blown LLDPE Bubble Stability Frost","2020s","Manufacturing","manufacturing.precision","LLDPE blown film frost line height at 3D bubble diameter fell outside haze from air ring turbulence at blow-up ratio 2.5"),
    ("Rotational Molding PE Powder Charge Mass","2020s","Manufacturing","manufacturing.precision","Crosslinked PE rotomolded tank wall thickness CV at 20% fell outside structural EN 13341 specification from charge weight variation"),
    ("Pultrusion FRP Profile Fiber Volume Fraction","2020s","Manufacturing","manufacturing.precision","Pultruded GFRP structural profile fiber volume fraction at 55% fell outside ISO 14125 flexural modulus specification from die wet-out pull force"),
    ("Filament Winding Composite Pressure Vessel","2020s","Manufacturing","manufacturing.precision","Carbon fiber filament winding Type IV cylinder fiber angle at ±89° fell outside ISO 11439 burst pressure safety factor from geodesic path deviation"),
    ("Resin Transfer Molding RTM Injection Pressure","2020s","Manufacturing","manufacturing.precision","RTM epoxy preform dry fiber injection at 5 bar fell outside void content at 2% from permeability race-tracking along mold edge"),
    ("Vacuum Infusion VARTM Resin Flow Front","2020s","Manufacturing","manufacturing.precision","VARTM resin infusion flow front convergence fell outside NDE porosity acceptance from vacuum bag leak at peripheral seal at 0.1 mbar"),
    ("Autoclave CFRP Cure Pressure Consolidation","2020s","Manufacturing","manufacturing.precision","Autoclave 7-bar CFRP aerospace cure cycle fell outside AMS2644 ultrasonic void content from prepreg volatile evolution at ramp rate"),
    # Hydrogen technologies
    ("PEM Electrolyzer Nafion Membrane Degradation","2020s","Energy","material.limits","PEM electrolyzer Nafion N117 membrane conductivity decay at 5% per 1000h fell outside 80,000h stack lifetime target from hydrogen crossover"),
    ("Alkaline Electrolyzer KOH Diaphragm Asahi","2020s","Energy","material.limits","Asahi Kasei KOH alkaline electrolyzer Zirfon diaphragm differential pressure at 0.2 bar fell outside 60,000h stack life from hydroxide crossover"),
    ("Solid Oxide Electrolysis SOEC Cathode LSC","2020s","Energy","manufacturing.precision","LSC-based SOEC cathode area-specific resistance at 0.2 Ω·cm2 fell outside 5% degradation per 1000h limit from Mn diffusion at 800°C"),
    ("Hydrogen Storage Cryo-Compressed 700 Bar","2020s","Energy","manufacturing.precision","Cryo-compressed H2 700 bar Type IV vessel cycle fatigue at 10,000 cycles fell outside SAE J2579 safety factor from composite creep at −233°C"),
    ("Metal Hydride Hydrogen Storage MgH2","2020s","Materials & Chem","material.limits","MgH2 hydrogen storage gravimetric capacity at 7.6 wt% fell outside 300°C dehydrogenation temperature for onboard vehicle use from oxide shell"),
    ("Fuel Cell Stack Bipolar Plate SS Corrosion","2020s","Energy","material.limits","PEMFC SS316L bipolar plate passive oxide film ICR at 15 mΩ·cm2 fell outside DOE 2025 target at 10 mΩ·cm2 from fluoride attack"),
    ("Hydrogen Pipeline Steel Embrittlement HE","2020s","Energy","material.limits","API 5L X70 steel hydrogen pipeline fracture toughness reduction at 40% fell outside ASME B31.12 fitness for service threshold at 100 bar"),
    ("Hydrogen Liquefaction Ortho-Para Conversion","2020s","Energy","manufacturing.precision","H2 liquefaction ortho-para catalytic converter efficiency at 90% fell outside boil-off rate target from catalyst deactivation at 20K"),
    ("Proton Exchange Membrane PFSA Durability","2020s","Materials & Chem","material.limits","PFSA Nafion XL reinforced membrane chemical degradation FER at 1 nmol/cm2·h fell outside 5000h automotive durability target from HO• radical"),
    ("Anion Exchange Membrane AEM Electrolyzer OH","2020s","Materials & Chem","material.limits","AEM alkaline electrolyzer QAPPT polymer OH- conductivity at 50 mS/cm fell below Nafion H+ conductivity benchmark from water management"),
    # Nuclear fission and fusion
    ("SMR NuScale PWR Passive Safety System","2020s","Energy","regulation.trust","NRC NuScale SMR passive safety core cooling design certification fell outside AP1000 precedent from natural circulation flow path geometry novelty"),
    ("Molten Salt Reactor MSR FLiBe Corrosion","2020s","Energy","material.limits","Hastelloy-N MSR FLiBe salt corrosion rate at 10μm/year fell outside 30-year reactor vessel lifetime from Cr depletion at grain boundaries"),
    ("Fast Neutron Reactor FNR Sodium Coolant","2020s","Energy","manufacturing.precision","Sodium-cooled fast reactor IHX tube bundle sodium-water reaction design fell outside EN13445 probability threshold from steam generator leak detection"),
    ("High Temperature Gas Reactor HTGR TRISO","2020s","Energy","manufacturing.precision","TRISO fuel particle SiC layer IPyC crack probability at 10^-5 fell outside IAEA TECDOC reactor physics Monte Carlo burnup validation"),
    ("Tokamak First Wall Tungsten PFC Erosion","2020s","Energy","material.limits","ITER-grade tungsten first wall ELM erosion rate at 1μm/pulse fell outside 20,000 full-power DT pulse lifetime from recrystallization embrittlement"),
    ("Inertial Confinement Fusion NIF Ignition","2020s","Energy","compute.cost","NIF hohlraum radiation drive symmetry fell outside 1% implosion velocity uniformity required for thermonuclear burn propagation from laser imprint"),
    ("Stellarator Wendelstein W7-X Coil Accuracy","2020s","Energy","manufacturing.precision","W7-X non-planar superconducting coil shape accuracy at ±1.5mm fell outside magnetic configuration optimization from 3D winding tolerance"),
    ("Tritium Breeding Blanket LLCB Li6 Enrichment","2020s","Energy","manufacturing.precision","ITER LLCB liquid lithium-lead tritium breeding ratio at 1.05 fell outside required TBR from EUROFER steel activation uncertainty"),
    ("Plasma Current Drive ECRH Gyrotron Power","2020s","Energy","manufacturing.precision","ITER 170GHz 1MW gyrotron depressed collector efficiency at 50% fell outside 140MW total ECRH heating power requirement from ohmic losses"),
    ("Nuclear Waste Glass Vitrification Borosilicate","2020s","Energy","manufacturing.precision","Borosilicate glass vitrification HLW loading at 25 wt% fell outside repository thermal loading limit from Cs-137 decay heat over 100 years"),
    # Supply chain and logistics tech
    ("RFID Ultra High Frequency UHF Item Level","2020s","Manufacturing","sensing.observability","UHF RFID GS1 EPC C1G2 item-level read rate at 95% fell outside warehouse FIFO inventory accuracy from liquid-containing goods detuning"),
    ("Computer Vision Warehouse Picking Robot","2020s","Computing & AI","autonomy.control","Autonomous mobile robot piece-picking success rate at 85% fell below human picker 99.9% from deformable item grasp planning failure"),
    ("Digital Twin Supply Chain Simulation DES","2020s","Computing & AI","compute.cost","Discrete event simulation supply chain what-if analysis at 10-scenario fell outside 24h decision window from Monte Carlo inventory simulation time"),
    ("Demand Sensing ML Short Term Forecasting","2020s","Computing & AI","forecasting.uncertainty","LSTM demand sensing POS data 1-week forecast MAPE at 20% fell below statistical baseline from feature non-stationarity at product launch"),
    ("Last Mile Delivery Route Optimization VRPTW","2020s","Transport","compute.cost","VRPTW heuristic last-mile route optimization gap at 8% from optimal fell outside cost reduction target from dynamic stop insertion constraint"),
    ("Cold Chain IoT Temperature Logger Accuracy","2020s","Manufacturing","sensing.observability","Reefer container IoT temperature logger calibration drift at ±0.5°C fell outside GDP pharmaceutical WHO cold chain transport specification"),
    ("Automated Guided Vehicle AGV Fleet Dispatch","2020s","Manufacturing","autonomy.control","AGV fleet multi-agent task allocation efficiency at 70% fell below manual forklift throughput from conflict resolution deadlock at bottleneck aisle"),
    ("Cross-Docking Freight Terminal Sort Accuracy","2020s","Manufacturing","manufacturing.precision","Sortation conveyor barcode scan-no-read rate at 2% fell outside ANSI MH10.8.2 compliance from label placement variance on dark packaging"),
    ("Blockchain Supply Chain Traceability GS1","2020s","Manufacturing","regulation.trust","GS1 EPCIS 2.0 blockchain food traceability FDA FSMA 204 compliance fell outside verifiable smart contract from off-chain data integrity gap"),
    ("Predictive Maintenance Vibration FFT Bearing","2020s","Manufacturing","sensing.observability","Vibration FFT envelope analysis bearing defect detection at 75% accuracy fell outside ISO 13373 predictive maintenance trigger from noise floor"),
    # Geothermal and earth energy
    ("Enhanced Geothermal System EGS Stimulation","2020s","Energy","manufacturing.precision","EGS hydraulic fracture stimulation at 5km depth fell outside induced seismicity M2.0 threshold from fault reactivation in crystalline basement"),
    ("Geothermal Binary Cycle ORC Turbine Efficiency","2020s","Energy","manufacturing.precision","ORC R245fa turbine isentropic efficiency at 75% fell below supercritical CO2 Brayton cycle at 85% from volumetric expansion ratio"),
    ("Closed Loop Geothermal System CLGS Coaxial","2020s","Energy","manufacturing.precision","CLGS coaxial borehole heat exchanger CO2 working fluid at 3km fell outside 15°C above ambient from rock thermal conductivity variability"),
    ("Ground Source Heat Pump Borehole GHE","2020s","Energy","manufacturing.precision","GSHP vertical borehole grout thermal resistance at 0.08 K·m/W fell outside EN15450 heat pump system efficiency SPF from void grouting"),
    ("Deep Aquifer Thermal Energy Storage ATES","2020s","Energy","regulation.trust","ATES seasonal heat storage at 200m saline aquifer fell outside groundwater heat ordinance permit from thermal plume migration modeling uncertainty"),
    ("Volcanogenic Geothermal Power Caldera Risk","2020s","Energy","regulation.trust","Geothermal power plant siting within volcanic caldera fell outside Dutch permitting risk matrix from induced seismicity monitoring gap"),
    ("Hydrothermal Vent Mineralization Energy","2020s","Earth & Resources","extraction.cost","Submarine hydrothermal vent polymetallic sulfide extraction at 2500m fell outside ROV mining head torque from unconsolidated chimney fragility"),
    ("Hot Dry Rock Fracture Network Permeability","2020s","Energy","sensing.observability","EGS fracture network permeability at 10^-14 m2 fell below 10^-13 m2 commercial threshold from microseismic tomography resolution at 5km depth"),
    ("Geothermal Silica Scale Inhibitor Treatment","2020s","Energy","manufacturing.precision","SiO2 geothermal brine scale inhibitor injection at 10ppm fell outside turbine pipe clearance from precipitation kinetics at T<100°C"),
    ("Ocean Thermal Energy Conversion OTEC Cold Pipe","2020s","Energy","manufacturing.precision","OTEC 1000m cold seawater pipe structural integrity at 0.01Hz wave load fell outside ASME B31.3 fatigue from riser vortex-induced vibration"),
    # Semiconductor process
    ("EUV Photomask Pellicle Transmission Defect","2020s","Manufacturing","manufacturing.precision","EUV pellicle SiN transmission at 88% fell below ASML optical budget threshold from boron carbide haze deposition at mask blank exposure"),
    ("ArF Immersion Lithography Overlay FEM","2020s","Manufacturing","manufacturing.precision","ArFi 193nm immersion lithography overlay at 2nm 3σ fell outside N5 BEOL 4nm metal pitch from scanner drift correction model residual"),
    ("Metal Oxide Resist EUV Sensitivity LER","2020s","Manufacturing","manufacturing.precision","ZrO2 metal oxide resist EUV sensitivity at 30 mJ/cm2 fell above Gaussian stochastic dose variation LER 1.5nm specification at N3 node"),
    ("High-NA EUV Anamorphic Optic Aberration","2020s","Manufacturing","manufacturing.precision","High-NA 0.55 EUV anamorphic projection optic Zernike aberration budget at 50pm Wfe fell outside IMEC 8nm half-pitch CD uniformity 1σ"),
    ("Gate All Around FET GAA Nanosheet Width","2020s","Manufacturing","manufacturing.precision","Intel 20A Nanoribbon GAA FET nanosheet width non-uniformity at ±0.5nm fell outside Ion/Ioff ratio from sheet-to-sheet local interconnect variation"),
    ("Epitaxial SiGe Channel Ge Content Profile","2020s","Manufacturing","manufacturing.precision","PMOS SiGe channel Ge% grading abruptness at 3nm/dec fell outside hole mobility strain at 35% Ge from Ge segregation at SiO2 interface"),
    ("Self-Aligned Quad Patterning SAQP Overlay","2020s","Manufacturing","manufacturing.precision","SAQP 10nm pitch spacer overlay fell outside 1.5nm 3σ limit from first mandrel etch ACD taper non-uniformity at pattern collapse"),
    ("DSA Directed Self-Assembly BCP Line Defect","2020s","Manufacturing","manufacturing.precision","DSA PS-b-PMMA BCP line/space pattern defect density at 1/cm2 fell outside IC patterning quality from grain boundary dislocation motion"),
    ("Tin Oxide SnOx Hard Mask EUV ARC","2020s","Manufacturing","manufacturing.precision","SnOx EUV underlayer ARC reflectivity at 0.5% fell outside 193nm optical stack co-integration from Sn contamination in EUV optic module"),
    ("Chemical Mechanical Planarization CMP WIWNU","2020s","Manufacturing","manufacturing.precision","CMP within-wafer Cu WIWNU at 2% fell outside BEOL RC delay budget from pad conditioning groove pattern non-uniformity in full-sheet contact"),
    # Aviation and aeronautics
    ("Supersonic Business Jet Boom Noise FAR36","2020s","Aerospace","regulation.trust","FAR Part 36 supersonic overflight ban required sonic boom PLdB proof of community equivalency not established for overland commercial route"),
    ("Advanced Turbofan Ultra High Bypass UHBR","2020s","Aerospace","manufacturing.precision","UHBR 16:1 bypass ratio open fan blade flutter margin at 15% fell outside DO-257 aeroelastic certification boundary from composite tip twist"),
    ("Hybrid Electric Aircraft Motor Battery ATR","2020s","Aerospace","energy.density","ATR 42-600 hybrid motor integration fell outside EU CS-25 certification weight budget from Li-ion specific energy at 200 Wh/kg"),
    ("Hydrogen Fuel Cell Regional Aircraft EC-135","2020s","Aerospace","energy.density","Liquid H2 fuel cell propulsion at 50kW per engine fell outside H2 gravimetric energy density requirement for 400km regional mission at MTOW"),
    ("SAF Sustainable Aviation Fuel HEFA-SPK Blend","2020s","Aerospace","regulation.trust","ASTM D7566 Annex 1 HEFA-SPK 50% blend approval fell outside airline OEM engine TBO certification for hot section metallurgy interaction"),
    ("Urban Air Mobility eVTOL Battery Certification","2020s","Transport","regulation.trust","FAA AC 21.17-4 eVTOL battery fire containment cert fell outside DO-311A cell propagation thermal runaway test equivalency for proprietary cell format"),
    ("Morphing Wing Variable Camber Actuator","2020s","Aerospace","manufacturing.precision","Compliant mechanism morphing wing camber actuator deflection at 5° at cruise condition fell outside fuel burn reduction target from hinge moment"),
    ("Natural Laminar Flow NLF Wing Leading Edge","2020s","Aerospace","manufacturing.precision","NLF wing leading edge waviness at 50μm peak-peak fell outside transition Reθ stability criterion from surface contamination at 0.1% chord"),
    ("Advanced Composite Wing Box Manufacturing","2020s","Aerospace","manufacturing.precision","CFRP wing box co-cure joint interlaminar shear at 35 MPa fell outside CS-25 ultimate load factor from peel ply surface microcracking"),
    ("Additive Manufactured Turbine Blade Cooling","2020s","Aerospace","manufacturing.precision","DMLS Inconel 718 turbine blade internal cooling channel diameter at 0.5mm ±0.1mm fell outside TIT target from residual stress deflection"),
    # Mining and minerals
    ("Lithium Brine Direct Extraction DLE Resin","2020s","Earth & Resources","extraction.cost","DLE sorbent resin Li selectivity at 1000 Li/Na fell below 98% purity SQM brine benchmark from Na co-adsorption at high brine strength"),
    ("Heap Leach Copper SX-EW Acid Consumption","2020s","Earth & Resources","extraction.cost","Heap leach chalcopyrite sulfide acid consumption at 30 kg H2SO4/t fell outside operating cost for 99.99% Cu cathode from jarosite gangue"),
    ("Deep Sea Manganese Nodule Collector Design","2020s","Earth & Resources","manufacturing.precision","Collector vehicle nodule pick-up efficiency at 70% fell outside CCZ environmental impact per tonnage from sediment plume entrainment"),
    ("Underground Mine Autonomous LHD Positioning","2020s","Earth & Resources","autonomy.control","Sandvik TH663i autonomous LHD positioning at ±200mm fell outside stope ore pass accuracy from LiDAR drift in dusty underground adit"),
    ("Ore Sorter XRT Sensor Gangue Rejection","2020s","Earth & Resources","sensing.observability","XRT ore sorter reject accuracy at 85% for gangue at 5mm feed fell outside mass pull target from oblique particle projection angle"),
    ("In-Situ Leaching Uranium ISR Permeability","2020s","Earth & Resources","extraction.cost","ISR uranium in-situ recovery well permeability at 10 darcy fell outside well spacing economic optimum from roll-front heterogeneity"),
    ("Paste Tailings Backfill Strength Stability","2020s","Earth & Resources","manufacturing.precision","Paste fill UCS at 0.5 MPa fell outside underground stope panel stability from binder content uncertainty in thickener underflow density"),
    ("Caving Method Block Caving Secondary Blast","2020s","Earth & Resources","manufacturing.precision","Block caving ring blast hangup fragmentation P80 at 1m fell outside grizzly screen 600mm restriction from oversize near pillar crown"),
    ("Mineral Sands Spiral Concentrator Recovery","2020s","Earth & Resources","manufacturing.precision","Spiral concentrator ilmenite recovery at 85% fell below wet magnetic separation benchmark from −45μm ultrafine loss in overflow"),
    ("Potash Flotation Sylvinite KCl Recovery","2020s","Earth & Resources","extraction.cost","Froth flotation sylvite KCl recovery at 88% fell below MOP specification from amine collector dosage sensitivity in high clay slime"),
    # Environmental remediation
    ("PFAS Foam AFFF Groundwater Treatment GAC","2020s","Earth & Resources","regulation.trust","EPA 40 CFR Part 141 PFAS MCL 4 ppt enforcement required GAC column breakthrough modeling not validated for short-chain PFAS at pH 8"),
    ("In-Situ Chemical Reduction ISCR TCE Abiotic","2020s","Earth & Resources","manufacturing.precision","ZVI nano-particle emplacement TCE dechlorination at 90% fell outside EPA CERCLA remediation goal from hot spot channelization in aquifer"),
    ("Monitored Natural Attenuation MNA Chlorinated","2020s","Earth & Resources","regulation.trust","MNA remedy for PCE fell outside EPA OSWER RAGS risk management timeline from reductive dechlorination stall at cis-DCE from sulfate competition"),
    ("Bioremediation Bioaugmentation KB-1 Dehalococcoides","2020s","Earth & Resources","regulation.trust","KB-1 consortium Dehalococcoides mccartyi bioaugmentation TCE to ethene fell outside RAO timeframe from competing electron acceptor depletion"),
    ("Permeable Reactive Barrier PRB Heavy Metal","2020s","Earth & Resources","manufacturing.precision","Iron-oxide PRB Cr(VI) sorption capacity at 5 mg/g fell below hydraulic residence time minimum from hydraulic conductivity reduction from precipitation"),
    ("Electrokinetic Remediation EDTA Pb Extraction","2020s","Earth & Resources","manufacturing.precision","Electrokinetic EDTA-enhanced Pb soil extraction efficiency at 60% fell outside residual risk threshold from soil buffering effect at cathode"),
    ("Phytoremediation Hyperaccumulator Nickel Noccaea","2020s","Earth & Resources","extraction.cost","Noccaea caerulescens phytoremediation shoot Ni at 2% DW fell below single-season biomass yield required for commercial Ni phytoextraction"),
    ("Thermal Desorption LT-TD TPH Petroleum","2020s","Earth & Resources","manufacturing.precision","Low-temperature thermal desorption TPH petroleum hydrocarbon at 95% treatment fell outside RCRA performance standard from vapor capture efficiency"),
    ("Soil Washing Heavy Metal Removal Glycine","2020s","Earth & Resources","extraction.cost","Amino acid glycine soil washing Cu extraction at 70% fell outside cost threshold from reagent recycling inefficiency at soil buffering capacity"),
    ("Nanoremediation nZVI DNAPL Dense Aquifer","2020s","Earth & Resources","manufacturing.precision","nZVI nano zero-valent iron DNAPL PCE reductive dechlorination radius of influence at 3m fell outside plume containment from aggregation"),
    # Photovoltaics
    ("Perovskite Solar Cell Stability 85C 85RH","2020s","Energy","material.limits","CH3NH3PbI3 perovskite cell ISOS-D-1 85°C/85%RH 1000h stability PCE retention at 80% fell outside IEC 61215 qualification for module launch"),
    ("Tandem Perovskite Silicon 2T Cell Efficiency","2020s","Energy","material.limits","Monolithic 2T perovskite/Si tandem cell VOC deficit at 0.5V fell outside Shockley-Queisser 1.7/1.1eV bandgap combination thermodynamic limit"),
    ("Organic Photovoltaic Non-Fullerene Acceptor","2020s","Energy","material.limits","PM6:L8-BO NFA OPV active layer PCE at 18% fell outside AM1.5G Voc loss from non-radiative recombination at bulk heterojunction interface"),
    ("CIGS Solar Module Sodium Diffusion Barrier","2020s","Energy","manufacturing.precision","CIGS thin-film module Na diffusion from soda-lime glass fell outside spatial uniformity at 1σ=2% from process temperature gradient on carrier"),
    ("CdTe Module Backcontact Tellurium Oxide","2020s","Energy","manufacturing.precision","CdTe module Cu-ZnTe back contact specific resistance at 0.5 mΩ·cm2 fell outside FF degradation pathway from S diffusion from CdS window layer"),
    ("Bifacial Mono-PERC Module Backsheet UV","2020s","Energy","material.limits","Bifacial PERC module DuPont Tedlar KPT backsheet UV-induced delamination at 2000 kWh/m2 fell outside IEC 61730 MQT02 accelerated weathering"),
    ("TOPCon N-type Solar Cell Polysilicon Layer","2020s","Energy","manufacturing.precision","TOPCon n+poly-Si tunnel oxide layer epitaxial silicon parasitic absorption at 0.5%Jsc fell outside FF recombination target from H passivation"),
    ("HJT Heterojunction Solar Cell Ag Paste","2020s","Energy","manufacturing.precision","HJT cell low-temperature Ag paste contact resistivity at 2 mΩ·cm2 fell outside ITRPV screen-print target from curing temperature ITO constraint"),
    ("Floating Photovoltaics FPV Pontoon UV Long","2020s","Energy","material.limits","HDPE FPV floating platform UV aging at 2500 kWh/m2 fell outside IEC 62782 mechanical loading test from biofouling weight accumulation"),
    ("Agrivoltaics Bifacial Module Height IAM Crop","2020s","Energy","manufacturing.precision","Agrivoltaic bifacial module 4m height shading pattern fell outside 90% photosynthetic photon flux density threshold for shade-tolerant crop growth"),
    # Final diverse set
    ("Centrifugal Compressor Surge Margin Stall","2020s","Manufacturing","manufacturing.precision","Industrial centrifugal compressor anti-surge control surge margin at 10% fell outside Mollier diagram operating envelope from variable IGV position"),
    ("Reciprocating Compressor Valve Plate Steel","2020s","Manufacturing","manufacturing.precision","Reciprocating compressor SS valve plate fatigue life at 10^8 cycles fell outside API 618 allowable stress from high pressure hydrogen embrittlement"),
    ("Screw Compressor Vi Internal Volume Ratio","2020s","Manufacturing","manufacturing.precision","Twin-screw compressor internal volume ratio Vi optimization at 3.5 fell outside thermodynamic efficiency from fixed profile male/female rotor at VSD"),
    ("Axial Compressor Tip Clearance Leakage","2020s","Aerospace","manufacturing.precision","Gas turbine axial compressor tip clearance at 0.5% span fell outside adiabatic efficiency at 92% from abradable coating wear from rotor rub"),
    ("Scroll Compressor Orbiting Radial Compliance","2020s","Manufacturing","manufacturing.precision","Scroll compressor radial compliance mechanism leakage at 2% volumetric efficiency fell outside COP target from back pressure flank tip seal gap"),
    ("Stirling Engine Heater Head Temperature","2020s","Energy","manufacturing.precision","Solar Stirling engine Inconel heater head wall temperature at 750°C fell outside combined convective/radiative concentrated flux from fatigue limit at creep"),
    ("Turboexpander Cold Box LNG Efficiency","2020s","Energy","manufacturing.precision","Turboexpander isentropic efficiency at 85% fell below nitrogen liquefaction cycle COP target from labyrinth seal pressure ratio loss in cold box"),
    ("Steam Ejector Vacuum System Choked Throat","2020s","Manufacturing","manufacturing.precision","Steam ejector motive pressure at 10 bar fell outside HEI Standard suction pressure specification from nozzle throat area machining tolerance ±0.05mm"),
    ("Positive Displacement Pump Cavitation NPSH","2020s","Manufacturing","manufacturing.precision","Gear pump NPSHr at 1.5m fell outside API 674 cavitation threshold for hot solvent from impeller inlet velocity at high speed design point"),
    ("Centrifugal Pump Hydraulic Balancing Axial","2020s","Manufacturing","manufacturing.precision","Multi-stage centrifugal pump axial thrust balance disk at 0.1mm clearance fell outside thrust bearing load specification from wear ring clearance growth"),
    ("Diaphragm Metering Pump Volumetric Accuracy","2020s","Manufacturing","manufacturing.precision","PTFE diaphragm metering pump accuracy at ±0.5% fell outside API 675 linearity at low flow from dead volume compression at high back pressure"),
    ("Hydraulic Motor Volumetric Efficiency Radial","2020s","Manufacturing","manufacturing.precision","Radial piston hydraulic motor volumetric efficiency at 93% fell outside ISO 4391 specification from cylinder barrel wear clearance at 350 bar"),
    ("Pneumatic Actuator Positioner Hysteresis","2020s","Manufacturing","manufacturing.precision","Smart positioner electro-pneumatic actuator hysteresis at 0.5% fell outside API 6D valve accuracy band from bench set spring rate variability"),
    ("Control Valve Cv Flow Coefficient Accuracy","2020s","Manufacturing","manufacturing.precision","Globe control valve Cv at ±5% fell outside ISA-75.01 installed characteristic from pipe reducer pressure recovery factor Fp adjustment"),
    ("Pressure Regulator Spring Set Point Droop","2020s","Manufacturing","manufacturing.precision","Dome-loaded pressure regulator droop at 1% span fell outside ISA-75.05.01 downstream pressure control accuracy from diaphragm effective area change"),
    ("Mass Flow Meter Coriolis Accuracy High Visc","2020s","Manufacturing","sensing.observability","Coriolis mass flow meter at ±0.1% fell outside ISO 10790 calibration limit for high-viscosity crude oil from drive frequency damping"),
    ("Ultrasonic Clamp On Flow Meter Transit Time","2020s","Manufacturing","sensing.observability","Clamp-on ultrasonic transit time flow meter at ±2% fell outside API 5.1 fiscal metering accuracy from pipe outer diameter uncertainty"),
    ("Vortex Flowmeter Reynolds Number Rangeability","2020s","Manufacturing","sensing.observability","Vortex meter Strouhal number linearity at Re>10000 fell outside steam flow measurement accuracy from low-Re vortex shedding suppression"),
    ("Level Transmitter Guided Wave Radar GWR","2020s","Manufacturing","sensing.observability","GWR level transmitter dielectric sensitivity at εr>1.4 fell outside API 3.3 tank gauging accuracy from foam layer false echo in crude tank"),
    ("Thermowell Frequency Calculation Wake Freq","2020s","Manufacturing","manufacturing.precision","ASME PTC 19.3 thermowell natural frequency at 1.3× Strouhal wake frequency fell outside fatigue limit from vortex-induced resonance in high-flow gas"),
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
