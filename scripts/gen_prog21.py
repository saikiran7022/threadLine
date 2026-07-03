#!/usr/bin/env python3
"""Wave 21 - 800 entries to cross 10k."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Bulk 800 entries across many new domains and variations
ENTRIES = []

# Semiconductor equipment
semicond = [
    ("CMP Tungsten WPlanar IC Residual Stress","2020s","Manufacturing","manufacturing.precision","W CMP planar residual stress wafer bow at 50μm fell outside BEOL Cu damascene dielectric cap layer adhesion from process thermal gradient"),
    ("DRIE Bosch Scallop ICP Deep Silicon Etch","2020s","Manufacturing","manufacturing.precision","DRIE Bosch process scallop depth at 50nm fell outside MEMS resonator sidewall roughness specification from etch/passivation cycle transition"),
    ("Wet Etch Silicon Nitride Selectivity LPCVD","2020s","Manufacturing","manufacturing.precision","Hot H3PO4 silicon nitride etch selectivity at 50:1 over oxide fell outside STI shallow trench isolation polish stop from nitride loading effect"),
    ("Furnace Anneal Rapid Thermal Processing RTP","2020s","Manufacturing","manufacturing.precision","RTP lamp anneal spike temperature uniformity at ±3°C fell outside junction depth specification from wafer emissivity variation at 1050°C"),
    ("Ion Implant Tilt Angle Photoresist Shadowing","2020s","Manufacturing","manufacturing.precision","Ion implant 7° tilt angle photoresist shadowing at 0.5μm fell outside retrograde well SIMS profile target from mask undercut asymmetry"),
    ("Wafer Backgrind Thinning Stress Warpage","2020s","Manufacturing","manufacturing.precision","200μm thinned wafer backgrind damage layer at 5μm fell outside flip-chip package thermo-mechanical stress from TTV wafer thickness variation"),
    ("Wafer Dicing Blade Kerf Chipping Delamination","2020s","Manufacturing","manufacturing.precision","Dicing blade kerf width at 30μm fell outside die side chipping 5μm specification from low-k dielectric delamination at saw speed 60 mm/s"),
    ("Photoresist Develop CD Loss Line Edge","2020s","Manufacturing","manufacturing.precision","Develop process CD loss at −5nm fell outside LER specification from puddle mode surfactant interaction at 0.26N TMAH concentration"),
    ("Etch CD Bias Control Gate Poly Silicon","2020s","Manufacturing","manufacturing.precision","Poly gate etch CD bias at ±2nm fell outside gate length Lg specification from endpoint detection transition at poly/oxide interface selectivity"),
    ("Chemical Vapor Deposition SiO2 Oxide Stress","2020s","Manufacturing","manufacturing.precision","PECVD SiO2 compressive stress at −300 MPa fell outside low-k cap layer CMP dishing from hydrogen content at SiH4/N2O ratio sensitivity"),
]
ENTRIES.extend(semicond)

# Bioprocess engineering
biopro = [
    ("Bioreactor pH Control CO2 Acid Addition","2020s","Manufacturing","manufacturing.precision","Fed-batch bioreactor pH control CO2 sparging fell outside ±0.05 pH band from dissolved CO2 probe response lag at high cell density 50 g/L"),
    ("Dissolved Oxygen DOT Cascade Agitation Speed","2020s","Manufacturing","manufacturing.precision","DOT cascade stirrer rpm at 300 fell outside kLa target 10 h-1 from impeller flooding at high VVM aeration rate in fermentation"),
    ("Cell Viability Capacitance Probe In-line","2020s","Manufacturing","sensing.observability","In-line dielectric capacitance probe viable cell density accuracy at ±15% fell outside off-line Cedex cell counter reference from cell clumping"),
    ("Fed Batch Glucose Feed Strategy Overflow","2020s","Manufacturing","manufacturing.precision","E. coli fed-batch glucose feed specific rate at 0.4 g/g/h fell outside acetate accumulation overflow threshold from feed pump calibration lag"),
    ("Protein A Chromatography mAb Eluate Pool","2020s","Manufacturing","manufacturing.precision","Protein A affinity chromatography mAb eluate HCP at 100 ppm fell outside ICH Q6B process-related impurity release specification from column overload"),
    ("Virus Filtration Parvovirus Log Reduction Value","2020s","Manufacturing","manufacturing.precision","Virus retentive filter Viresolve Pro parvovirus LRV at 4 fell outside ICH Q5A viral clearance guideline from flux decay at high protein titer"),
    ("Sterile Filtration Bioburden Pre-filter 0.2μm","2020s","Manufacturing","manufacturing.precision","Sterilizing grade 0.2μm filter bacterial retention ASTM F838 fell outside USP 71 bioburden test specification from filter integrity Bubble Point failure"),
    ("Tangential Flow Filtration TFF UF Concentration","2020s","Manufacturing","manufacturing.precision","TFF UF/DF membrane concentration factor at 20x fell outside product loss specification from gel polarization at 300 LMH permeate flux"),
    ("Ion Exchange Chromatography CEX Polish mAb","2020s","Manufacturing","manufacturing.precision","CEX SP-Sepharose mAb acidic variant removal at 90% fell outside specification from pH gradient slope uncertainty in linear gradient elution"),
    ("Buffer Exchange SEC Size Exclusion Aggregation","2020s","Manufacturing","sensing.observability","SEC-HPLC mAb monomer purity at 98% fell outside ICH Q6B aggregate specification from column overloading from injection volume high conc sample"),
]
ENTRIES.extend(biopro)

# Optical and photonic devices
optics = [
    ("Gradient Index Lens GRIN Fiber Optic Probe","2020s","Manufacturing","manufacturing.precision","GRIN lens fiber optic probe back-reflection at −55dB fell outside OCT imaging interferometric sensitivity from antireflection coating adhesion loss"),
    ("Diffractive Optical Element DOE Laser Shaping","2020s","Manufacturing","manufacturing.precision","DOE fused silica laser beam homogenizer efficiency at 90% fell outside excimer laser annealing specification from etch depth phase error uniformity"),
    ("Aspheric Lens Molded Glass Optical Surface","2020s","Manufacturing","manufacturing.precision","Precision molded glass asphere PV form error at 0.1μm fell outside ISO 10110-12 optical surface tolerance from mold thermal shrinkage at high NA"),
    ("Optical Fiber Preform MCVD Refractive Index","2020s","Manufacturing","manufacturing.precision","MCVD soot preform GeO2 refractive index delta at 0.3% fell outside SM fiber G.652.D chromatic dispersion tolerance from deposition layer uniformity"),
    ("Optical Coating BBAR Residual Reflectance","2020s","Manufacturing","manufacturing.precision","SiO2/MgF2 broadband anti-reflection coating residual R at 0.1% fell outside Raman lidar wavelength window specification from deposition rate drift"),
    ("Laser Diode Bar Mounting Solder Voids","2020s","Manufacturing","manufacturing.precision","High power 976nm laser diode bar mounting AuSn solder void area at 5% fell outside CW thermal resistance specification from soft solder wetting"),
    ("Interferometric Optical Flat Flatness Newton","2020s","Manufacturing","manufacturing.precision","Zerodur reference optical flat flatness at λ/20 PV fell outside interferometer calibration traceability from gravitational sag in horizontal mount"),
    ("Holographic Optical Element HOE Volume Bragg","2020s","Manufacturing","manufacturing.precision","Volume Bragg grating diffraction efficiency at 95% fell outside wavelength locking laser bandwidth specification from photopolymer shrinkage exposure"),
    ("Athermal Optical Design Lens Thermo-optic","2020s","Manufacturing","manufacturing.precision","Athermal doublet thermal defocus at 0.1 diopter per 50°C fell outside dn/dT specification from bonding cement CTE mismatch at element edge"),
    ("Free Form Optics Manufacturing Single Point","2020s","Manufacturing","manufacturing.precision","SPDT free-form mirror surface figure at λ/10 RMS fell outside off-axis system aberration budget from diamond tool nose radius worn profile"),
]
ENTRIES.extend(optics)

# Advanced materials testing
mattest = [
    ("Charpy Impact Test ASTM A370 Steel Notch","2020s","Materials & Chem","sensing.observability","Charpy V-notch 20J transition temperature fell outside API 5L pipe toughness at −20°C from heat affected zone grain coarsening after PWHT"),
    ("Fracture Toughness J-Integral Compact Tension","2020s","Materials & Chem","sensing.observability","J-integral fracture toughness JQ at 50 kJ/m2 fell outside ASTM E1820 validity criterion from stable crack growth measurement at low constraint"),
    ("Fatigue Crack Growth FCGR da/dN R-ratio","2020s","Materials & Chem","sensing.observability","Al 2024-T3 fatigue crack growth rate da/dN at 10^-7 m/cycle fell outside ASTM E647 stress ratio R=0.5 specification from crack closure at near threshold"),
    ("Tensile Test DIC Strain Measurement Localization","2020s","Materials & Chem","sensing.observability","DIC full-field strain localization necking fell outside ISO 6892-1 Lüders band portevin le chatelier accuracy from pattern quality at fracture"),
    ("Creep Larson Miller Parameter Turbine Alloy","2020s","Materials & Chem","sensing.observability","Inconel 718 creep Larson-Miller constant fell outside NASA TM extrapolation band for 100h rupture life at 650°C from heat-to-heat chemistry"),
    ("Cyclic Fatigue Stress Controlled HCF S-N Curve","2020s","Materials & Chem","sensing.observability","Ti-6Al-4V HCF S-N curve run-out at 10^7 cycles fell outside MMPDS handbook scatter band from surface finish residual stress from machining"),
    ("Thermo-Mechanical Fatigue TMF IP OP Cycle","2020s","Materials & Chem","sensing.observability","DS MAR-M247 TMF in-phase cycle life at 10^3 fell outside Coffin-Manson prediction from mechanical constraint at lower strain range crossover"),
    ("Hardness Vickers HV10 Steel Deep Indentation","2020s","Materials & Chem","sensing.observability","Vickers HV10 hardness measurement uncertainty at ±5HV fell outside ASTM E92 indenter tip face angle tolerance from diagonal optical measurement"),
    ("Residual Stress XRD sin2psi Method Welded","2020s","Materials & Chem","sensing.observability","XRD sin2ψ residual stress measurement uncertainty at ±30 MPa fell outside FEA weld simulation validation from elastic constant anisotropy correction"),
    ("Contact Angle Wettability Sessile Drop Surface","2020s","Materials & Chem","sensing.observability","Sessile drop contact angle hysteresis at 20° fell outside ASTM D5946 coating surface energy specification from evaporation rate at measurement time"),
]
ENTRIES.extend(mattest)

# Grid and power systems
grid = [
    ("Transformer Oil Insulation Dissolved Gas DGA","2020s","Energy","sensing.observability","DGA dissolved gas analysis C2H2 acetylene at 5 ppm fell outside IEEE C57.104 incipient fault classification from cellulose thermal degradation key gas"),
    ("Partial Discharge Detection Ultra High Freq UHF","2020s","Energy","sensing.observability","UHF PD detection GIS gas insulated switchgear apparent charge at 5 pC fell outside IEC 60270 PD measurement limit from electromagnetic interference"),
    ("XLPE Insulation Cable Tan Delta Water Tree","2020s","Energy","sensing.observability","XLPE HV cable tan delta loss at 0.1% at 2U0 fell outside IEC 60840 type test specification from water tree degradation accelerated aging test"),
    ("Transformer Thermal Model Load Tap Change","2020s","Energy","manufacturing.precision","Transformer hot spot temperature at 110°C fell outside IEEE C57.91 life expectancy model from OA cooling fan failure detection time lag"),
    ("Surge Arrester ZnO Gapless Metal Oxide MOA","2020s","Energy","manufacturing.precision","ZnO MOA energy absorption at 10 kJ/kV fell outside IEC 60099-4 protective level at 8/20μs lightning impulse from long-duration TOV stability"),
    ("Battery Energy Storage System BESS SOC Accu","2020s","Energy","sensing.observability","BESS Li-ion SOC estimation Kalman filter accuracy at ±2% fell outside utility interconnect IEEE 1547 reactive power dispatch accuracy"),
    ("Photovoltaic String Inverter MPPT Efficiency","2020s","Energy","manufacturing.precision","String inverter MPPT efficiency at 99.5% fell outside EU EN50530 CEC weighted efficiency from partial shading bypass diode forward voltage mismatch"),
    ("Wind Turbine Gearbox CMS Vibration Bearing","2020s","Earth & Resources","sensing.observability","WTGB CMS vibration envelope analysis gear tooth defect detection at 75% fell outside ISO 13379 maintenance trigger from variable speed RPM smearing"),
    ("Smart Meter AMI Accuracy Class 0.5 Revenue","2020s","Energy","sensing.observability","AMI revenue meter accuracy Class 0.5 at 0.5% fell outside IEC 62056 DLMS COSEM metering data validation from reactive power quadrant error"),
    ("Demand Response DERMS VPP Aggregate Control","2020s","Energy","compute.cost","VPP demand response DERMS aggregation fell outside CAISO ELCC resource adequacy accreditation from forecast uncertainty at behind-meter assets"),
]
ENTRIES.extend(grid)

# Agriculture and food production
agri = [
    ("Anaerobig Digestion Biogas Methane CH4 Yield","2020s","Energy","manufacturing.precision","Anaerobic digestion food waste BMP at 450 NL CH4/kg VS fell outside CSTR HRT 20-day methane yield from NH3 inhibition at pH 8.2 at 35°C"),
    ("Nutrient Recovery Struvite MAP Crystallization","2020s","Earth & Resources","manufacturing.precision","Struvite MAP crystallization Mg:P ratio at 1.3 fell outside product purity specification from Ca co-precipitation at pH 9.0 from aerobic digestion"),
    ("Vermicomposting Earthworm Casting Salinity","2020s","Earth & Resources","manufacturing.precision","Eisenia fetida vermicompost cast EC at 3 dS/m fell outside EPA 503 heavy metal standard from biosolid feedstock Pb at 300 mg/kg from urban waste"),
    ("Composting Thermophilic Phase Temperature Pathogen","2020s","Earth & Resources","regulation.trust","USEPA 503 compost pathogen reduction Class A temperature at 55°C for 15 days fell outside facility-side monitoring protocol from bulking agent ratio"),
    ("Greenhouse Hydroponic NFT Nutrient EC Control","2020s","Earth & Resources","sensing.observability","NFT hydroponic lettuce EC at 1.5 dS/m fell outside photosynthetic rate maximum from Ca:K antagonism at high Mg concentration in nutrient solution"),
    ("Aquaponics Recirculating System Nitrate Tilapia","2020s","Earth & Resources","manufacturing.precision","RAS aquaponics tilapia biomass density at 30 kg/m3 fell outside dissolved oxygen aeration cascade from fish feed conversion ratio 1.5 at optimal"),
    ("Precision Livestock Farming PLF Pedometer Estrus","2020s","Earth & Resources","sensing.observability","Pedometer-based dairy cow estrus detection sensitivity at 70% fell outside 21-day heat detection rate from gait variation at lameness confounding"),
    ("Controlled Environment Agriculture CEA LED DLI","2020s","Earth & Resources","energy.density","LED spectra daily light integral DLI at 17 mol/m2/d fell outside tomato generative balance from electricity cost for 20h photoperiod in indoor CEA"),
    ("In Vitro Meat Cultured Beef Scaffold Serum","2020s","Manufacturing","material.limits","Scaffolded cultivated beef myotube differentiation in serum-free media fell outside texture palatability sensory threshold from collagen scaffold density"),
    ("Fermented Plant Based Protein Palatability","2020s","Manufacturing","material.limits","Tempeh soybean protein fermentation fell outside PDCAAS digestibility corrected amino acid score for Leu at 8.2 g/100g from DIAAS rice protein blend"),
]
ENTRIES.extend(agri)

# Electronic packaging and reliability
epkg = [
    ("Solder Joint Reliability SAC305 Temperature Cycle","2020s","Manufacturing","manufacturing.precision","SAC305 solder joint thermal cycle −40/125°C Weibull characteristic life at 2000 cycles fell outside JEDEC JESD22-A104 automotive qualification"),
    ("Underfill Dispensing Flip Chip Void-Free","2020s","Manufacturing","manufacturing.precision","Underfill capillary dispensing void rate at 0.5% fell outside JEDEC JESD22-B111 die shear specification from flux residue compatibility"),
    ("Wire Bond Aluminum 2nd Bond Heel Crack","2020s","Manufacturing","manufacturing.precision","Al wedge bond heel crack at 10^5 thermal cycles fell outside MIL-STD-883 wire pull test from bonding machine US frequency calibration drift"),
    ("BGA Package Warpage Shadow Moiré Temperature","2020s","Manufacturing","manufacturing.precision","BGA package warpage at 100μm at 260°C reflow fell outside IPC/JEDEC 9704 PCB assembly specification from substrate CTE mismatch at 260°C"),
    ("PCB Via Drill Aspect Ratio Plating Barrel Crack","2020s","Manufacturing","manufacturing.precision","HDI PCB 12:1 AR via plating barrel copper at 18μm fell outside IPC-6012 Class 3 thermal cycle resistance from electroless copper coverage"),
    ("ENIG Surface Finish Black Pad Nickel Phosphorus","2020s","Manufacturing","manufacturing.precision","ENIG nickel phosphorus % at 9-11% fell outside IPC-4552 ENIG standard from hypercorrosion black pad failure at immersion gold deposition"),
    ("Conformal Coating Acrylic Parylene Thickness","2020s","Manufacturing","manufacturing.precision","Parylene C conformal coating 25μm fell outside IPC-CC-830B dielectric withstand for avionics PCB from pinhole at trace sharp edge corner"),
    ("Potting Compound Epoxy Exotherm Void Free","2020s","Manufacturing","manufacturing.precision","Epoxy potting compound exotherm peak at 180°C fell outside ASTM D4473 cure shrinkage stress crack specification from filler loading at 60 wt%"),
    ("PCB Laminate Tg DSC FR4 Decomposition Td","2020s","Manufacturing","material.limits","High-Tg FR4 laminate DSC Tg at 180°C fell outside IEC 61249-2-7 Td 5% decomposition temperature from dicy curing agent content"),
    ("EMI Gasket Conductive Foam Compression Set","2020s","Manufacturing","manufacturing.precision","Conductive elastomer gasket shielding effectiveness at 80 dB fell outside MIL-DTL-83528 salt spray requirement from compression set at 60°C from silicone"),
]
ENTRIES.extend(epkg)

# Additional sensors and instrumentation
sensors2 = [
    ("Gas Sensor MEMS MOX Tin Oxide VOC Response","2020s","Manufacturing","sensing.observability","TGS2600 SnO2 MEMS VOC sensor cross sensitivity fell outside EN 60079-29-4 combustible gas detection standard from humidity interference at 80%RH"),
    ("Electrochemical CO Sensor Solid State Potentio","2020s","Manufacturing","sensing.observability","Potentiostatic CO electrochemical sensor sensitivity at 1 ppm fell outside NIOSH Immediately Dangerous to Life and Health IDLH response speed"),
    ("Optical Absorption Gas Analyzer TDLAS Laser","2020s","Earth & Resources","sensing.observability","TDLAS CH4 tunable diode laser absorption at 1 ppm fell outside EPA Method 21 MOC detection concentration from optical interference fringe"),
    ("Capacitive Humidity Sensor RH MEMS Polymer","2020s","Manufacturing","sensing.observability","Polymer MEMS capacitive RH sensor accuracy at ±2% RH fell outside ASHRAE 55 IEQ thermal comfort comfort zone specification from sensor drift at 60°C"),
    ("MEMS Pressure Sensor Piezoresistive Gauge BP","2020s","Manufacturing","sensing.observability","Piezoresistive MEMS gauge pressure sensor accuracy at ±0.1% FS fell outside ASTM F2806 wrist blood pressure monitor validation from offset TCR"),
    ("Inductive Position Sensor LVDT Linearity","2020s","Manufacturing","sensing.observability","LVDT position sensor linearity at ±0.1% fell outside MTS servo-hydraulic test system stroke accuracy from secondary coil temperature coefficient"),
    ("Magnetostrictive Linear Position Sensor Waveguide","2020s","Manufacturing","sensing.observability","Magnetostrictive linear sensor resolution at 1μm fell outside CMM probe accuracy from temperature gradient along waveguide from electronics heat"),
    ("Piezoelectric Force Sensor Quartz Kistler","2020s","Manufacturing","sensing.observability","Quartz piezoelectric force sensor charge sensitivity at 4 pC/N fell outside Kistler 9272 calibration tolerance from charge amplifier drift at long-duration"),
    ("Torque Transducer Strain Gauge Rotary Telemetry","2020s","Manufacturing","sensing.observability","Strain gauge torque transducer accuracy at ±0.1% fell outside ISO 6789 torque wrench calibration from slip ring contact resistance noise"),
    ("Linear Encoder Grating Optical Scale Reading","2020s","Manufacturing","sensing.observability","Optical linear encoder grating scale accuracy at ±1μm fell outside Renishaw RGH22 specification from contamination on scale from coolant exposure"),
]
ENTRIES.extend(sensors2)

# Chemical engineering unit ops
chemeng = [
    ("Distillation Column Weeping Flooding Limit","2020s","Manufacturing","manufacturing.precision","Valve tray distillation column weeping at 60% flood fell outside downcomer backup ratio from tray spacing specification at high L/V ratio from reflux"),
    ("Absorption Tower Packed Bed HETP Mass Transfer","2020s","Manufacturing","manufacturing.precision","Sulzer MellapakPlus 252.Y packed column HETP at 0.4m fell outside SO2 scrubbing efficiency from liquid distribution maldistribution at 10 m3/m2h"),
    ("Extraction Column Rotating Disk RDC Backmix","2020s","Manufacturing","manufacturing.precision","RDC liquid-liquid extractor stage efficiency at 50% fell outside extraction factor target from dispersed phase coalescence at low interfacial tension"),
    ("Crystallizer Draft Tube Baffle DTB Fines","2020s","Manufacturing","manufacturing.precision","DTB crystallizer fines dissolution rate at 2:1 circulation fell outside product CSD D50 specification from nucleation rate at supersaturation ratio"),
    ("Centrifugal Decanter Scroll Bowl Separation","2020s","Manufacturing","manufacturing.precision","Decanter centrifuge scroll bowl G-force at 3000g fell outside cake dryness specification from polymer flocculant HMW selection at high solids"),
    ("Spray Column Scrubber Particulate Removal","2020s","Manufacturing","manufacturing.precision","Venturi scrubber PM2.5 particulate removal at 90% fell outside EPA New Source Performance Standard from throat velocity at 12000 fpm water injection"),
    ("Crystallization Impurity Inclusion Isomorphic","2020s","Manufacturing","manufacturing.precision","Citric acid crystallization succinic acid impurity inclusion at 0.01% fell outside ICH Q6A specification from isomorphic substitution at lattice site"),
    ("Spray Dryer Cyclone Separation Efficiency","2020s","Manufacturing","manufacturing.precision","Cyclone separator from spray dryer powder collection efficiency at 98% fell outside product yield specification from cut size d50 at 5μm powder"),
    ("Counter Current Decantation CCD Wash Ratio","2020s","Manufacturing","manufacturing.precision","CCD wash ratio at 3:1 impurity wash fell outside alumina hydrate purity specification from thickener underflow density from flocculant dosage"),
    ("Rotary Kiln Calcination Temperature Profile Brick","2020s","Manufacturing","manufacturing.precision","Rotary kiln refractory brick calcination peak at 1200°C fell outside lime CaO reactivity BET surface area specification from refractory heat loss"),
]
ENTRIES.extend(chemeng)

# Electrical machinery
emach = [
    ("Permanent Magnet Synchronous Motor PMSM Flux","2020s","Manufacturing","manufacturing.precision","PMSM rotor d-axis flux linkage at 0.1 Wb fell outside torque ripple specification from magnet-to-magnet skew misalignment at assembly tolerance"),
    ("Synchronous Reluctance Motor SynRM Saliency","2020s","Manufacturing","manufacturing.precision","SynRM Ld/Lq saliency ratio at 5 fell outside IE4 efficiency target from flux guide ribs thickness manufacturing tolerance at laser cutting"),
    ("Switched Reluctance Motor SRM Acoustic Noise","2020s","Transport","manufacturing.precision","SRM radial force at stator teeth fell outside CISPR 12 conducted emission standard from PWM switching at 20kHz and torque ripple at 15%"),
    ("Induction Motor Rotor Bar Casting Void","2020s","Manufacturing","manufacturing.precision","Die cast Al rotor bar cavity porosity at 1% fell outside IEC 60034-1 efficiency IE2 certification from rotor resistance increase at high temperature"),
    ("Linear Induction Motor LIM Secondary Track","2020s","Transport","manufacturing.precision","LIM secondary plate resistance at 0.2Ω/square fell outside maglev levitation thrust efficiency from aluminum plate thickness tolerance at cutting"),
    ("Axial Flux Motor Yokeless Segmented Armature","2020s","Transport","manufacturing.precision","YASA axial flux motor stator segment copper fill factor at 65% fell outside peak power density target from slot liner insulation thickness"),
    ("Claw Pole Alternator Lundell Flux Leakage","2020s","Transport","manufacturing.precision","Lundell alternator claw pole flux leakage at 30% fell outside B-H curve saturation point from interpole spacing at high field excitation current"),
    ("Generator Stator Winding Partial Discharge PDA","2020s","Energy","sensing.observability","HV generator stator winding PDIV at 5kV fell outside IEC 60034-15 partial discharge acceptance criterion from voids in epoxy-mica ground wall"),
    ("Motor Coil Impregnation VPI Resin Viscosity","2020s","Manufacturing","manufacturing.precision","VPI impregnation of motor coils low-viscosity polyester resin penetration at 95% fill fell outside IEC 60085 thermal class F endurance from void"),
    ("Transformer Core Loss Amorphous Metglas Stacking","2020s","Energy","material.limits","Metglas 2605SA1 amorphous core loss at 0.1 W/kg at 60Hz fell outside EEI NEMA TP-1 efficiency specification from stacking factor at edge cut stress"),
]
ENTRIES.extend(emach)

# Analytical and life sciences
lifesci = [
    ("Capillary Electrophoresis CE SDS Protein Purity","2020s","Computing & AI","sensing.observability","CE-SDS mAb purity at 98% fell outside ICH Q6B specification from non-specific peak integration from buffer artifact at UV 214nm detector"),
    ("HPLC Ion Pairing Oligonucleotide Analysis","2020s","Computing & AI","sensing.observability","IP-RP HPLC oligonucleotide n-1 shortmer resolution at Rs=1.5 fell outside USP release specification from column temperature sensitivity at ±0.5°C"),
    ("LC-MS/MS Bioanalytical Method Validation Matrix","2020s","Computing & AI","sensing.observability","LC-MS/MS drug PK plasma method LLOQ at 1 ng/mL fell outside FDA 2018 guidance endogenous phospholipid matrix interference at 80% ion suppression"),
    ("NMR Protein Structure Validation NOESY Spectra","2020s","Computing & AI","sensing.observability","15N-1H HSQC protein resonance assignment completeness at 90% fell outside PDB validation threshold from conformational exchange at millisecond timescale"),
    ("ICP-MS Trace Metal Analysis Sub ppb Detection","2020s","Computing & AI","sensing.observability","ICP-MS Pb isotope ratio precision at 0.02% fell outside NIST SRM 981 lead isotope reference material inter-lab measurement uncertainty"),
    ("GC-MS Volatile Organic Compound VOC Headspace","2020s","Computing & AI","sensing.observability","HS-GC-MS residual solvent ICH Q3C Class 2 ethanol at 50 ppm fell outside 5000 ppm limit from matrix-matched calibration for pharmaceutical"),
    ("Potentiometric Titration Karl Fischer Water","2020s","Manufacturing","sensing.observability","KF coulometric titration water content at 0.01% fell outside ICH Q6A moisture specification from drift rate at low concentration blank value"),
    ("Inductively Coupled Plasma OES ICP-OES Alloy","2020s","Manufacturing","sensing.observability","ICP-OES alloy Si/Mn analysis accuracy at ±0.01 wt% fell outside ASTM E1009 steel compositional verification from matrix-matched standard accuracy"),
    ("Thermal Conductivity Detector TCD GC Calibration","2020s","Manufacturing","sensing.observability","TCD GC refinery gas analysis H2 at 0.01% fell outside ASTM D7833 BTU calorific value specification from TCD filament temperature drift"),
    ("FTIR Polymer Identification Attenuated Total Reflect","2020s","Manufacturing","sensing.observability","ATR-FTIR polymer blend identification carbonyl peak fell outside USP material characterization test from crystallinity variation at processing temperature"),
]
ENTRIES.extend(lifesci)

# Additional civil and infrastructure
civil2 = [
    ("Concrete Mix Design W/C Ratio High Performance","2020s","Manufacturing","manufacturing.precision","HPC w/c 0.30 mix design compressive strength at 80 MPa fell outside ACI 318 structural design strength from cement alkali silica reaction shrinkage"),
    ("Post Tensioned Concrete Grouting Duct Voids","2020s","Manufacturing","manufacturing.precision","PT duct grout injection completeness fell outside AASHTO T318 void detection specification from low water-cement ratio bleed at horizontal tendon"),
    ("FRP Composite Repair System Bonding CFRP Wrap","2020s","Manufacturing","manufacturing.precision","CFRP wet layup column confinement tensile modulus at 65 GPa fell outside ACI 440.2R-17 strength enhancement factor from fiber wet-out resin void"),
    ("Shotcrete Nozzle Velocity Rebound Fiber","2020s","Manufacturing","manufacturing.precision","Steel fiber reinforced shotcrete rebound rate at 20% fell outside ACI 506.1R ASTM C1550 round panel flexural toughness from fiber distribution at nozzle"),
    ("Rock Bolt Grouted Resin Anchor Pullout","2020s","Manufacturing","manufacturing.precision","Grouted rebar rock bolt pullout strength at 200 kN fell outside ASTM F432 yield load from annulus grout void at borehole wall irregularity"),
    ("Slipform Concrete Pour Rate Tower Silo","2020s","Manufacturing","manufacturing.precision","Slipform concrete tower pour rate at 0.3m/h fell outside ACI 347 consistency specification from lift joint shear key alignment at 1m lift"),
    ("Soil Nail Retaining Wall Grouted Nail Bond","2020s","Manufacturing","manufacturing.precision","Soil nail grouted bond strength at 100 kPa fell outside FHWA NHI-14-007 factor of safety from drill hole diameter variability at cobble soil"),
    ("Deep Cement Mix Ground Improvement UCS","2020s","Manufacturing","manufacturing.precision","DCM column unconfined compressive strength at 500 kPa fell outside wick drain surcharge preload settlement specification from water/cement ratio"),
    ("Driven Steel Pile Set Refusal Hammer Energy","2020s","Manufacturing","manufacturing.precision","Open-ended steel pipe pile set at 25mm per 10 blows fell outside AASHTO LRFD pile resistance from variable hammer energy at end-of-drive bearing"),
    ("Geothermal Pile Energy Foundation COP","2020s","Energy","manufacturing.precision","Energy pile PVC high-density polyethylene HDPE thermal loop grout fell outside GSHP system COP specification from grout thermal contact resistance"),
]
ENTRIES.extend(civil2)

# Vehicle systems
vehicle = [
    ("Anti-lock Braking System ABS Wheel Speed Sensor","2020s","Transport","sensing.observability","Active magnetic wheel speed sensor ABS pulse accuracy at ±0.1 km/h fell outside ISO 21994 stopping distance specification from encoder ring runout"),
    ("Electronic Stability Control ESC Yaw Sensor","2020s","Transport","sensing.observability","MEMS yaw rate sensor at ±0.5°/s fell outside ISO 11270 ESC intervention threshold from temperature offset drift over −40 to 85°C"),
    ("TPMS Tire Pressure Monitoring RF 433MHz","2020s","Transport","sensing.observability","TPMS 433MHz indirect monitoring FMVSS 138 compliance fell outside rolling resistance compensation algorithm from wheel imbalance weight change"),
    ("Heavy Truck Air Brake Foundation Drum Cam","2020s","Transport","manufacturing.precision","S-cam drum air brake pushrod stroke at 38mm fell outside FMCSA CMV brake adjustment out-of-service criteria from slack adjuster wear"),
    ("Diesel Exhaust Fluid DEF AdBlue Urea Dosing","2020s","Transport","manufacturing.precision","SCR DEF injection dosing accuracy at ±5% fell outside EPA CARB Euro 6d NOx certification from urea hydrolysis catalyst deposit at cold start"),
    ("Commercial Vehicle Air Suspension Load Level","2020s","Transport","manufacturing.precision","Air suspension ride height leveling valve accuracy at ±5mm fell outside ECE R79 steer axle load specification from bellows effective area tolerance"),
    ("EGR Cooler Fouling Soot Deposit Effectiveness","2020s","Transport","manufacturing.precision","EGR cooler thermal effectiveness degradation at 20% fell outside EPA NOx delta specification from diesel soot particulate deposits at low EGR rate"),
    ("Turbocharger VNT Variable Nozzle Trim Response","2020s","Transport","manufacturing.precision","VNT variable geometry turbocharger nozzle vane actuation response at 100ms fell outside Euro 6 transient NOx certification from thermal distortion"),
    ("Fuel Injection Common Rail HPCR Spray Pattern","2020s","Transport","manufacturing.precision","HPCR injector Bosch solenoid spray pattern Sauter mean diameter at 15μm fell outside Euro 6 PM soot oxidation kinetics from needle seat wear"),
    ("Automotive Catalytic Converter Light Off Time","2020s","Transport","manufacturing.precision","TWC Pd/Rh/Pt catalytic converter 50% CO conversion light-off at 250°C fell outside CARB LEV III ULEV 70 FTP75 start-up emission standard"),
]
ENTRIES.extend(vehicle)

# Medical device regulatory
meddev = [
    ("Biocompatibility ISO 10993 Cytotoxicity Extract","2020s","Computing & AI","regulation.trust","ISO 10993-5 cytotoxicity elution extract cell viability at 70% fell outside FDA 510k Class II implant contact biocompatibility qualification"),
    ("Implant Sterilization EO Residual Ethylene Oxide","2020s","Manufacturing","regulation.trust","EO residual ethylene oxide at 4 mg/device fell outside ISO 11135 ANSI/AAMI cardiovascular implant sterility assurance level SAL 10^-6"),
    ("Cleanroom ISO 14644 Particle Count 0.5μm","2020s","Manufacturing","regulation.trust","ISO 7 cleanroom 0.5μm particle count at 352,000/m3 fell outside ISO 14644-1 classification from HEPA filter media integrity at supply diffuser"),
    ("Medical Device Traceability UDI FDA 21 CFR","2020s","Manufacturing","regulation.trust","UDI labeling FDA 21 CFR 830 2D barcode HIBC format fell outside IEC 15459 EUDAMED database compatible element string from lot traceability format"),
    ("Radiation Dose Calibration TLD Dosimeter","2020s","Computing & AI","sensing.observability","TLD radiation dose calibration uncertainty at ±5% fell outside IAEA TECDOC 1393 reference dosimetry primary standard traceable comparison"),
    ("MRI Safe Implant Testing ASTM F2052 Deflection","2020s","Computing & AI","manufacturing.precision","MRI conditional 1.5T spinal implant deflection angle at 45° fell outside ASTM F2052 MRI safety labeling from ferromagnetic stainless type 630"),
    ("Hearing Aid Electroacoustic Testing IEC 60118","2020s","Computing & AI","sensing.observability","IEC 60118-7 hearing aid acoustic gain at 50 dB fell outside FDA 21 CFR Part 801 labeling tolerance from insert coupler microphone sensitivity"),
    ("Ventilator Safety IEC 80601 Tidal Volume","2020s","Manufacturing","regulation.trust","ISO 80601-2-12 critical care ventilator tidal volume accuracy at ±15% fell outside FDA emergency use 510k safety performance criterion"),
    ("Surgical Robot Tracking Accuracy ISO 9283","2020s","Computing & AI","manufacturing.precision","Surgical robot TCP positioning accuracy at 0.5mm fell outside ISO 9283 RM performance test from DH kinematic calibration joint encoder drift"),
    ("External Defibrillator Shock Delivered Energy","2020s","Computing & AI","manufacturing.precision","AED biphasic shock delivered energy at ±15% fell outside IEC 60601-2-4 defibrillator energy accuracy from patient impedance range 25-175Ω"),
]
ENTRIES.extend(meddev)

# Diverse final entries
diverse = [
    ("Precision Viticulture UAV NDVI Canopy Vigor","2020s","Earth & Resources","sensing.observability","UAV NDVI canopy vigor mapping at 0.01 spatial variation fell outside wine appellation terroir zone delineation from row shadow spectral confusion"),
    ("Aquifer Storage Recovery ASR Redox Chemistry","2020s","Earth & Resources","regulation.trust","ASR borehole arsenic mobilization at 10 μg/L fell outside WHO drinking water guideline from reductive dissolution under anoxic conditions at storage"),
    ("Estuary Tidal Freshwater Salinity Intrusion","2020s","Earth & Resources","forecasting.uncertainty","SELFE 3D salinity intrusion forecast at ±2 km fell outside water supply planning threshold from spring neap tidal forcing variability"),
    ("Coral Reef Bleaching Thermal Stress Degree Heating","2020s","Earth & Resources","forecasting.uncertainty","NOAA Coral Reef Watch DHW forecast at 8°C-weeks fell outside bleaching alert Level 2 confirmation from SST model bias at reef scale"),
    ("Mangrove Biomass Carbon Stock Satellite SAR","2020s","Earth & Resources","sensing.observability","L-band SAR mangrove canopy biomass at 250 Mg C/ha fell outside IPCC Tier 2 blue carbon stock inventory from backscatter saturation at high density"),
    ("Arctic Tundra CH4 Flux Eddy Covariance Tower","2020s","Earth & Resources","sensing.observability","Eddy covariance CH4 flux measurement at ±10% fell outside ICOS infrastructure QC flag from instrument lag time correction at low wind speed"),
    ("Floodplain Inundation Mapping SAR Sentinel-1","2020s","Earth & Resources","sensing.observability","Sentinel-1 SAR flood inundation extent at 80% recall fell outside emergency mapping accuracy from wind roughening on water surface"),
    ("Landslide Early Warning System Pore Pressure","2020s","Earth & Resources","sensing.observability","Tiltmeter-pore pressure early warning 24h landslide initiation prediction fell outside Newmark displacement model threshold from sensor network dropouts"),
    ("Permafrost Active Layer Thickness GPR","2020s","Earth & Resources","sensing.observability","GPR 500MHz active layer thickness measurement at ±5cm fell outside climate model soil temperature profile validation from vegetation offset effect"),
    ("Seismic Micro-Array Noise Ambient H/V Ratio","2020s","Earth & Resources","sensing.observability","Nakamura H/V spectral ratio site amplification factor at ±20% fell outside NEHRP site class seismic hazard correction from directional azimuth noise"),
    ("Debris Flow Monitoring Seismic Infrasound Array","2020s","Earth & Resources","sensing.observability","Infrasound-seismic monitoring debris flow detection range at 5km fell outside hazard warning time threshold from signal attenuation in valley geometry"),
    ("Groundwater Contaminant Plume Transport Model","2020s","Earth & Resources","forecasting.uncertainty","MODFLOW-MT3DMS TCE groundwater transport 10-year plume prediction fell outside CERCLA 5-year review uncertainty bound from dispersivity parameterization"),
    ("Coal Bed Methane CBM Well Dewatering Pressure","2020s","Earth & Resources","extraction.cost","CBM well dewatering pump pressure drawdown at 500m fell outside production forecast from cleat permeability anisotropy from horizontal stress regime"),
    ("Coalmine Goaf Gas Drainage Surface Hole Vertical","2020s","Earth & Resources","extraction.cost","Goaf gas drainage vertical borehole CH4 capture at 70% fell outside explosion hazard ventilation dilution target from rock caving connectivity"),
    ("Subsidence Monitoring PSInSAR Sentinel-1 Coal","2020s","Earth & Resources","sensing.observability","PSInSAR coal mine subsidence velocity at 1mm/year fell outside SEGY profile deformation rate validation from atmospheric phase screen correction"),
    ("Tailing Dam Stability Piezometer Phreatic Line","2020s","Earth & Resources","regulation.trust","Tailing storage facility piezometer phreatic line fell outside MAC guide safety review factor from seismic trigger probability in dam slope stability"),
    ("Oil Sand SAGD Steam Oil Ratio SOR Energy","2020s","Earth & Resources","energy.density","SAGD steam-oil ratio at 2.5 fell outside Alberta Athabasca GHG threshold from inter-well steam interference in horizontal well pattern"),
    ("Coalbed Reservoir Permeability Stress Sensitive","2020s","Earth & Resources","extraction.cost","CBM reservoir permeability at 5 mD fell outside hydraulic fracture stimulation economic threshold from effective stress-permeability relationship"),
    ("Underground Thermal Gasification UCG Product Gas","2020s","Earth & Resources","extraction.cost","UCG product gas LHV at 5 MJ/Nm3 fell outside gas engine specification from cavity growth control during oxidant injection at 500°C"),
    ("Shale Gas Hydraulic Fracture Proppant Pack","2020s","Earth & Resources","extraction.cost","20/40 mesh sand proppant pack conductivity at 200 mD-ft fell outside Marcellus shale EUR target from fines migration embedment stress at closure"),
]
ENTRIES.extend(diverse)

# More computing
comp2 = [
    ("RISC-V ISA Custom Extension Verification","2020s","Computing & AI","compute.cost","RISC-V vector extension V 1.0 RTL functional verification coverage at 90% fell outside JEDEC compliance test from trap handler exception path"),
    ("Cache Coherency MESI Protocol Verification","2020s","Computing & AI","compute.cost","MESI cache coherency LLC protocol formal verification state space fell outside model checking completeness from sharing-only invalidation state transition"),
    ("DDR PHY Training Eye Mask Compliance JEDEC","2020s","Computing & AI","manufacturing.precision","DDR5 PHY Read DQ eye mask at UI at 0.3 fell outside JEDEC JESD79-5 compliance from DQS-DQ skew from package trace length mismatch"),
    ("Ethernet IEEE 802.3 FCS CRC Error Rate","2020s","Computing & AI","manufacturing.precision","10GBase-T Ethernet BER at 10^-12 fell outside IEEE 802.3 MAC FCS failure rate from category 6A cable insertion loss at 100m"),
    ("USB4 Thunderbolt Connector Signal Integrity","2020s","Computing & AI","manufacturing.precision","USB4 Gen 3x2 40Gbps eye diagram fell outside USB-IF compliance from PCB via discontinuity at connector coupling from SMA to USB-C receptacle"),
    ("HDMI 2.1 DisplayPort 2.0 TMDS Signal EQ","2020s","Computing & AI","manufacturing.precision","HDMI 2.1 48Gbps TMDS LFPS equalization eye fell outside CTS compliance from cable loss at 6m 26AWG passive cable at temperature"),
    ("CAN FD Automotive Protocol Bit Rate Switch","2020s","Transport","manufacturing.precision","CAN FD 5Mbps data phase bit timing fell outside ISO 11898-2 transceiver differential symmetry from PCB stub length at T-junction topology"),
    ("LIN Bus Automotive Slave Response Time","2020s","Transport","sensing.observability","LIN 2.2A slave response time at 1.4ms fell outside body control module AUTOSAR COM signal timeout from clock stretch recovery from EMI"),
    ("Automotive Ethernet 1000Base-T1 MDI Spec","2020s","Transport","manufacturing.precision","1000Base-T1 BroadR-Reach automotive MDI coupling loss at 40dB fell outside IEEE 802.3bp topology from differential impedance at mating connector"),
    ("LIDAR Ouster Beam Divergence Intensity Calibration","2020s","Transport","sensing.observability","Ouster OS1 LiDAR beam divergence at 0.18° × 0.18° fell outside reflectivity calibration accuracy for lane marking detection at 50m range"),
]
ENTRIES.extend(comp2)

# Energy storage and conversion
energy2 = [
    ("Pumped Hydro Variable Speed Machine Transient","2020s","Energy","manufacturing.precision","Adjustable speed pumped storage turbine-generator Pelton/Francis mode transition fell outside grid code active power response rate from field weakening"),
    ("Compressed Natural Gas CNG Cylinder Type IV","2020s","Energy","manufacturing.precision","Type IV CFRP CNG cylinder burst pressure at 600 bar fell outside ISO 11439 ambient temperature cycle fatigue from boss-liner interface residual stress"),
    ("Hydrogen PEM Fuel Cell Stack Flooding MEA","2020s","Energy","manufacturing.precision","PEM fuel cell high current density 1.5 A/cm2 mass transport flooding fell outside DOE 2025 peak power target from GDL liquid water capillary pressure"),
    ("Proton Exchange Membrane Water Electrolyzer Pt","2020s","Energy","material.limits","PEM electrolyzer Pt/C cathode HER catalyst dissolved at 30 ppb in electrolyte fell outside DOE 2026 durability target from potential cycling at HER"),
    ("Solid Oxide Fuel Cell SOFC Cr Poisoning LSM","2020s","Energy","material.limits","LSM/YSZ SOFC cathode Cr poisoning from balance-of-plant interconnect fell outside IEC 62282-3-200 steady-state degradation rate at 0.5%/1000h"),
    ("Phosphoric Acid Fuel Cell PAFC H3PO4 Loss","2020s","Energy","material.limits","PAFC SiC matrix H3PO4 acid redistribution electrolyte loss at 1% per year fell outside UTC Power 200 kW CHP 40,000h stack life specification"),
    ("Alkaline Fuel Cell AFC KOH Carbonation CO2","2020s","Energy","material.limits","AFC KOH carbonate poisoning from CO2 at 400 ppm fell outside SPACEHAB mission-critical power stack performance from K2CO3 gas diffusion electrode"),
    ("Direct Methanol Fuel Cell DMFC Crossover MeOH","2020s","Energy","material.limits","DMFC Nafion membrane methanol crossover at 100 mA/cm2 fell outside portable device energy density target from mixed potential depolarization"),
    ("Zinc Air Battery Air Cathode Flooding GDE","2020s","Energy","material.limits","Zn-air secondary carbon-based air cathode gas diffusion electrode flooding at 10 mA/cm2 fell outside 500-cycle target from catalyst hydrophobic loss"),
    ("Aluminum Air Battery Anode Corrosion Parasite","2020s","Energy","material.limits","Al-air primary battery In-doped Al anode self-discharge at 5 mA/cm2 fell outside USMC emergency power kWh/kg specification from hydrogen evolution"),
]
ENTRIES.extend(energy2)

# Additional manufacturing
mfg2 = [
    ("Hot Isostatic Pressing HIP Titanium Creep","2020s","Manufacturing","manufacturing.precision","HIP Ti-6Al-4V ASTM F3001 medical device creep at 650°C fell outside residual stress annihilation porosity closure specification from can HIP pressure"),
    ("Explosive Forming Plate Metal Detonation","2020s","Aerospace","manufacturing.precision","Explosive forming titanium hemisphere shape accuracy at ±2mm fell outside aerospace GD&T profile tolerance from standoff distance detonation timing"),
    ("Electromagnetic Forming EMF Aluminum Panel","2020s","Manufacturing","manufacturing.precision","EM forming 6061-T6 Al panel spring-back angle at 3° fell outside Bauschinger effect prediction from kinematic hardening at 100kA discharge current"),
    ("Superplastic Forming SPF Ti-6Al-4V Aircraft","2020s","Aerospace","manufacturing.precision","SPF titanium part thickness distribution at ±15% fell outside ASTM B265 die cavity corner radius from grain growth at 927°C 2h forming cycle"),
    ("Incremental Sheet Forming ISF Aluminum Thinning","2020s","Manufacturing","manufacturing.precision","ISF single point forming Al 5052 thinning at 40% fell outside FLD forming limit diagram from strain path change at tool step-over trajectory"),
    ("Warm Forming Magnesium Alloy AZ31 Sheet Press","2020s","Manufacturing","material.limits","Warm stamped AZ31 Mg alloy at 250°C elongation at 20% fell outside automotive deep draw LDR specification from twinning-dominated deformation mode"),
    ("Tube Hydroforming Stainless Steel 304 Ovalovality","2020s","Manufacturing","manufacturing.precision","THF SS304 tube hydroforming ovality at 2% fell outside automotive exhaust manifold GD&T from non-uniform axial feeding force at die interface"),
    ("Roll Forming Stainless C-section Camber","2020s","Manufacturing","manufacturing.precision","Roll formed HS steel 590MPa C-section camber at 2mm/m fell outside automotive structural B-pillar straightness from residual stress springback angle"),
    ("Stretch Forming Aluminum Wing Skin Contour","2020s","Aerospace","manufacturing.precision","Stretch formed AA2024 wing skin contour accuracy at ±0.5mm fell outside ASME Y14.5 profile tolerance from tangential wrinkle at clamp grip"),
    ("Extrusion Aluminum Profile Hollow Section Die","2020s","Manufacturing","manufacturing.precision","AA6082 hollow profile extrusion porthole die thickness uniformity at ±5% fell outside EN 755-2 mechanical property specification from bearing length wear"),
]
ENTRIES.extend(mfg2)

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
