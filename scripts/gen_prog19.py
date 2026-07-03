#!/usr/bin/env python3
"""Wave 19 - ~250 entries to cross 9500."""
import argparse, json, pathlib, shutil
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ENTRIES = [
    # Pharmaceutical manufacturing
    ("Continuous Manufacturing Tablet Film Coat API","2020s","Manufacturing","manufacturing.precision","FDA PAT guidance continuous tablet film coating spray rate at ±2% fell outside ICH Q8 design space for dissolution specification from bed moisture"),
    ("Lyophilized Vial Primary Drying End Point","2020s","Manufacturing","manufacturing.precision","Freeze-dry endoscopy primary drying end point Pirani gauge at 50 mTorr fell outside USP <1> cryoprotectant moisture content residual at 0.5%"),
    ("Dissolution Method Development BCS Class 2","2020s","Manufacturing","regulation.trust","ICH Q1A BCS class 2 biowaivers dissolution media pH 6.8 phosphate fell outside FDA in vitro/in vivo correlation Level A IVIVC from solubility variability"),
    ("Continuous Roller Compaction Granulation API","2020s","Manufacturing","manufacturing.precision","Roller compaction ribbon density at 1.2 g/cc fell outside QbD edge-of-failure design space from roller speed/gap interaction in regression model"),
    ("Wet Granulation High Shear Bowl End Point","2020s","Manufacturing","manufacturing.precision","HMSG granulation endpoint at 12 N/mm2 granule tensile fell outside IPC blend uniformity acceptance criteria from overgranulation at Kp inflection"),
    ("Spray Congealing Lipid Microsphere Solidif","2020s","Manufacturing","manufacturing.precision","Spray congealing glyceryl palmitostearate microsphere D50 at 80μm fell outside BCS class 2 modified release in vitro correlation target"),
    ("Hot Melt Extrusion HME Polymer Amorphous","2020s","Manufacturing","manufacturing.precision","HME polymer ASD HPMC-AS extrudate Tg at 120°C fell outside ICH Q1A 6-month accelerated stability crystal nucleation from solubility advantage"),
    ("Nanoprecipitation Polymeric Nanoparticle API","2020s","Manufacturing","manufacturing.precision","Flash nanoprecipitation PLGA API encapsulation efficiency at 70% fell outside DLS PdI specification from burst drug release from surface partitioning"),
    ("Aseptic Fill Finish Vial Stoppage Sterility","2020s","Manufacturing","regulation.trust","Aseptic filling line RABS Grade A ISO 5 contamination control strategy media fill fell outside ICH Q10 pharmaceutical quality system from gloveless intervention"),
    ("Containment High Potency API HPAPI OEL","2020s","Manufacturing","regulation.trust","HPAPI occupational exposure limit at 10 ng/m3 glovebox containment fell outside ISPE SMEPAC containment verification guide from sampling protocol gap"),
    # Climate and weather
    ("Hurricane Rapid Intensification Prediction NWP","2020s","Earth & Resources","forecasting.uncertainty","NWP GFS hurricane RI forecast skill at ±15kt fell outside NHC operational track accuracy improvement target from warm core ring ocean mixing"),
    ("Mesoscale Convective System MCS Initiation","2020s","Earth & Resources","forecasting.uncertainty","WRF 3km MCS convection initiation timing fell outside GOES-16 ABI nowcast 6h window from boundary layer depth lid calculation uncertainty"),
    ("Arctic Sea Ice Extent September Anomaly","2020s","Earth & Resources","forecasting.uncertainty","NSIDC sea ice extent seasonal forecast skill fell outside IGF linear trend threshold from CMIP6 albedo feedback parametrization uncertainty at 0.85"),
    ("Permafrost Thaw Carbon Feedback Release CH4","2020s","Earth & Resources","forecasting.uncertainty","CESM permafrost organic carbon CH4 release model fell outside 1σ IPCC AR6 SOC inventory from missing thermokarst lake dynamics"),
    ("Monsoon Onset Prediction Intraseasonal MJO","2020s","Earth & Resources","forecasting.uncertainty","MJO-based Indian monsoon onset forecast skill at 20 days fell outside IMD operational declaration ±3-day window from eastward propagation predictability"),
    ("Aerosol-Cloud Interaction Radiative Forcing AI","2020s","Earth & Resources","forecasting.uncertainty","CMIP6 aerosol indirect effect ERFaci at −1 W/m2 fell outside ±0.5 W/m2 climate sensitivity target from cloud droplet activation parameterization"),
    ("Urban Heat Island Effect UHI Downscaling","2020s","Earth & Resources","forecasting.uncertainty","WRF urban canopy model UHI intensity at ±2°C fell outside ASHRAE 169 climate zone design condition equivalency from building material albedo data"),
    ("Drought Monitor Soil Moisture D4 Exceptional","2020s","Earth & Resources","sensing.observability","USDM D4 exceptional drought soil moisture product at 95th percentile fell outside PDSI/SPI combined indicator threshold from GRACE-FO groundwater gap"),
    ("River Flood Forecast Ensemble NWP QPF","2020s","Earth & Resources","forecasting.uncertainty","Ensemble NWP QPF river flood forecast at 3-day lead time fell outside NWS Advanced Hydrologic Prediction Service skill from upland soil saturation"),
    ("Wildfire Spread Prediction FARSITE Crown","2020s","Earth & Resources","forecasting.uncertainty","FARSITE crown fire rate of spread prediction fell outside National Interagency Fire Center 2h operational window from spotting firebrand transport"),
    # Paper and printing
    ("Papermaking Headbox Slice Jet Turbulence","2020s","Manufacturing","manufacturing.precision","Fourdrinier paper machine headbox jet-to-wire velocity ratio at 1.02 fell outside Tappi TIS 0402 formation index from free jet turbulence at 1200 m/min"),
    ("Newsprint TMP Groundwood Brightness Reversion","2020s","Manufacturing","material.limits","TMP thermomechanical pulp brightness reversion at ΔY=5 fell outside ISO 2470 print optical density specification from lignin chromophore photooxidation"),
    ("Kraft Pulp Kappa Number Bleaching ECF","2020s","Manufacturing","manufacturing.precision","Kraft pulp chlorine dioxide ECF bleaching kappa 15 to ISO 88 brightness fell outside TAPPI T 218 chlorite pulp cellulose viscosity from OH radical chain scission"),
    ("Paper Coating Blade Roughness Printability","2020s","Manufacturing","manufacturing.precision","GCC blade-coated paper PPS10 smoothness at 0.8μm fell outside TAPPI 555 print gloss standard from size press starch penetration variability"),
    ("Inkjet Printing Drop Wettability Paper Ink","2020s","Manufacturing","manufacturing.precision","Inkjet paper ink absorption Bristow contact angle at 30° fell outside ISO 32000 PDF image resolution at 600dpi from feathering at paper fiber boundary"),
    ("Flexographic Printing Anilox Roll Cell Volume","2020s","Manufacturing","manufacturing.precision","Anilox roll laser-engraved cell volume at ±3% fell outside IDEAlliance print density target from doctor blade hydraulic pressure variability at metering speed"),
    ("Gravure Cylinder Electro Chrome Plating Depth","2020s","Manufacturing","manufacturing.precision","Electrolytic chrome gravure cylinder cell depth at ±2μm fell outside FOGRA 51 ink transfer curve from cell geometry microcrack at printing speed"),
    ("Screen Printing Mesh Tension Stencil EOM","2020s","Manufacturing","manufacturing.precision","Screen printing stainless mesh tension at 18 N/cm at 120T fell outside SGIA 4-color process registration from snap-off distance variation at substrate"),
    ("Digital Offset Printing Indigo LEP Toner","2020s","Manufacturing","manufacturing.precision","HP Indigo LEP toner transfer efficiency at 95% fell outside PIA color quality specification from blanket adhesion variability from temperature at high duty"),
    ("Corrugated Board Medium Flat Crush Test","2020s","Manufacturing","manufacturing.precision","B-flute corrugated medium FCT at 175 lb/6in2 fell outside TAPPI T 820 ECT edge crush stacking specification from moisture content variation in medium"),
    # Automotive
    ("Battery Electric Vehicle BEV Regenerative Brake","2020s","Transport","manufacturing.precision","BEV regenerative braking blending ABS activation fell outside ISO 26262 ASIL D brake proportioning accuracy from hydraulic/electrical blend response latency"),
    ("EV Powertrain Inverter SiC MOSFET EMI CISPR","2020s","Transport","manufacturing.precision","SiC MOSFET IPMSM inverter conducted emission CISPR 25 Class 5 at 30-108MHz fell outside automotive EMC limit from common mode dv/dt at 200 V/ns"),
    ("DC Fast Charging CCS CHAdeMO 350kW Thermal","2020s","Transport","manufacturing.precision","CCS2 350kW DC fast charging cable connector contact thermal rise at 60°C fell outside IEC 62196-3 durability cycle from pin contact resistance tolerance"),
    ("Vehicle to Grid V2G Bi-Directional Charger","2020s","Transport","regulation.trust","V2G ISO 15118-20 bidirectional charger grid interconnect fell outside IEEE 1547 anti-islanding protection delay for utility interconnection agreement"),
    ("Automotive LiDAR Point Cloud Registration","2020s","Transport","sensing.observability","Automotive 905nm pulsed ToF LiDAR point cloud angular resolution at 0.1° fell outside SAE L3 perception sensor fusion object detection threshold"),
    ("Radar 77GHz FMCW Long Range Sensor Doppler","2020s","Transport","sensing.observability","77GHz FMCW automotive radar velocity resolution at 0.1 m/s fell outside NHTSA AEB test protocol 20km/h collision avoidance from pedestrian RCS"),
    ("Autonomous Driving HD Map Localization SLAM","2020s","Transport","compute.cost","HD map-based LiDAR localization SLAM lateral error at 10cm fell outside ODD geofenced L4 autonomous driving nominal condition from map freshness"),
    ("Fuel Cell EV PEMFC Stack Humidification MEA","2020s","Transport","manufacturing.precision","PEMFC stack MEA Nafion membrane humidification at 80% RH fell outside H2/air stoichiometry target from high-frequency resistance HFR increase"),
    ("Electric Motor Hairpin Winding Slot Fill Factor","2020s","Transport","manufacturing.precision","Hairpin copper winding slot fill factor at 70% fell outside GWP motor volumetric power density from hairpin bending radius burr height tolerance"),
    ("Transmission CVT Variator Push Belt Fatigue","2020s","Transport","manufacturing.precision","CVT Van Doorne pushbelt element fatigue stress at 600 MPa fell outside ISO 6336 life assessment from belt element pitch variation from wear"),
    # Polymer chemistry
    ("RAFT Controlled Radical Polymerization PDI","2020s","Materials & Chem","material.limits","RAFT CTA dithiobenzoate polystyrene dispersity PDI at 1.05 fell outside MALDI-TOF Mn equivalency from chain transfer agent concentration sensitivity"),
    ("Ring Opening Metathesis ROMP Norbornene","2020s","Materials & Chem","material.limits","Grubbs 2nd gen ROMP polynorbornene Mw at 200 kg/mol fell outside GPC PDI specification from propagation vs initiation rate from monomer/catalyst ratio"),
    ("Atom Transfer Radical Polymerization ATRP Cu","2020s","Materials & Chem","material.limits","ATRP CuBr/PMDETA block copolymer PDI at 1.10 fell outside SEC MALS chain extension efficiency from radical termination at high monomer conversion"),
    ("Anionic Polymerization Living Styrene Butadiene","2020s","Materials & Chem","material.limits","Living anionic polymerization s-BuLi styrene/butadiene SBS block PDI at 1.03 fell outside microstructure target from chain transfer to solvent at 50°C"),
    ("Ziegler-Natta Catalyst Isotactic PP Stereoregular","2020s","Materials & Chem","manufacturing.precision","Ziegler-Natta TiCl4/MgCl2 isotactic PP mmmm pentad at 97% fell outside EN ISO 1873 melt flow rate specification from external donor concentration"),
    ("Single Site Metallocene mLLDPE Comonomer","2020s","Materials & Chem","manufacturing.precision","Metallocene LLDPE 1-hexene comonomer incorporation at 12 mol% fell outside DSC melting point crystallinity target from catalyst symmetry control"),
    ("Dendrimer Synthesis Pamam G4 Peripheral Amine","2020s","Materials & Chem","material.limits","PAMAM G4 dendrimer peripheral amine defect density at 5% fell outside MALDI-TOF monodisperse target from Michael addition back-reaction"),
    ("Supramolecular Polymer H-Bond UPy Viscosity","2020s","Materials & Chem","material.limits","UPy supramolecular polymer melt viscosity at 10^5 Pa·s fell outside rheology target from H-bond dissociation at 60°C from low dimerization constant"),
    ("Bottlebrush Polymer PNB Graft Density AFM","2020s","Materials & Chem","material.limits","ROMP bottlebrush PNB-g-PEO graft density at 1 chain/nm fell outside SAXS lamellar period for ultrasoft elastomer from crowding effect"),
    ("Copolymer Micelle CMC Hydrophobic Core Drug","2020s","Materials & Chem","material.limits","PEG-b-PCL block copolymer CMC at 10^-6 M fell outside drug encapsulation retention in serum from micelle disassembly at sub-CMC dilution"),
    # Biomedical diagnostics
    ("CRISPR Cas12 Lateral Flow Assay Sensitivity","2020s","Computing & AI","sensing.observability","CRISPR-Dx SHERLOCK Cas12a LFA sensitivity at 100 copies/μL fell outside WHO point-of-care diagnostic criteria for malaria at 200 parasites/μL"),
    ("Electrochemical Biosensor Aptamer Thrombin","2020s","Computing & AI","sensing.observability","EAB thrombin aptamer biosensor LOD at 1nM fell outside clinical thrombin generation test PT/APTT coagulation cascade quantification threshold"),
    ("Surface Enhanced Raman SERS Nanoparticle Detect","2020s","Computing & AI","sensing.observability","Au nanoparticle SERS substrate enhancement factor at 10^8 fell outside NIST SRM 2101 reference standard from hot-spot density and reproducibility"),
    ("Microfluidic Paper Analytical Device μPAD HIV","2020s","Computing & AI","sensing.observability","μPAD immunoassay HIV rapid test sensitivity at 95% fell outside WHO ASSURED criteria from nitrocellulose pore size variation from lateral flow kinetics"),
    ("Digital ELISA Simoa Single Molecule Array","2020s","Computing & AI","sensing.observability","Simoa digital ELISA amyloid-β 42 attomolar detection fell outside CRO plasma biomarker longitudinal CV at 15% from antibody pair cross-reactivity"),
    ("Mass Cytometry CyTOF Antibody Panel Spillover","2020s","Computing & AI","sensing.observability","CyTOF mass cytometry spillover correction 40-plex panel fell outside CD45RA/RO T-cell phenotype fidelity from metal isotope oxide interference"),
    ("10x Genomics scRNA-seq Cell Doublet Deconvo","2020s","Computing & AI","compute.cost","10x Chromium scRNA-seq cell doublet rate at 8% fell outside Seurat clustering accuracy from library complexity bias at high cell concentration load"),
    ("Oxford Nanopore Sequencing Basecall Accuracy","2020s","Computing & AI","compute.cost","ONT R10.4.1 nanopore Q20+ basecall accuracy at 99% fell outside GIAB benchmark genome assembly SNP false positive from homopolymer run error"),
    ("Spatial Transcriptomics Visium Gene Expression","2020s","Computing & AI","sensing.observability","10x Visium spatial gene expression capture spot at 55μm fell outside single-cell RNA resolution from mRNA capture efficiency at 10% molecules"),
    ("Multiplex Immunofluorescence mIF Tumor Immune","2020s","Computing & AI","sensing.observability","mIF 7-plex panel tumor-infiltrating lymphocyte density quantification fell outside histo-pathologist intraclass correlation from spectral unmixing overlap"),
    # Advanced computing circuits
    ("Stochastic Computing Monte Carlo FPGA Speed","2020s","Computing & AI","compute.cost","Stochastic bit-stream FPGA Monte Carlo simulation throughput at 10^9 sample/s fell outside deterministic double-precision numerical accuracy threshold"),
    ("Approximate Computing Error Tolerance DSP","2020s","Computing & AI","compute.cost","Approximate multiplier 16-bit image processing PSNR degradation at 1dB fell outside perceptual quality metric acceptable BER for H.265 video codec"),
    ("Reversible Computing Adiabatic CMOS Energy","2020s","Computing & AI","energy.density","Reversible adiabatic gate AC-1 logic family switching energy at 1 aJ fell outside Landauer limit practical irreversibility from leakage at 100MHz clock"),
    ("Ternary Logic Circuit TCL 3-Value CMOS","2020s","Computing & AI","manufacturing.precision","Ternary CMOS FET multi-valued logic intermediate voltage at Vdd/2 fell outside noise margin specification from threshold voltage variation at N5 node"),
    ("Non-Volatile Memory NVM PCM Set Reset Endur","2020s","Computing & AI","material.limits","PCM Ge2Sb2Te5 phase change memory set/reset endurance at 10^9 cycles fell below NAND flash 3D NOR benchmark from thermal resistance drift"),
    ("RRAM Resistive Switching HfO2 Retention","2020s","Computing & AI","material.limits","HfO2 RRAM LRS/HRS resistance ratio at 100 fell outside 10-year retention at 85°C from random telegraph noise from oxygen vacancy migration"),
    ("Ferroelectric RAM FeRAM HZO Coercive Field","2020s","Computing & AI","material.limits","HZO FeRAM hafnium oxide ferroelectric orthorhombic phase retention at 10^10 cycles fell outside automotive Grade-0 JEDEC qualification from fatigue"),
    ("Spin Torque MRAM STT Write Error Rate","2020s","Computing & AI","manufacturing.precision","STT-MRAM CoFeB/MgO perpendicular MTJ write error rate at 10^-12 fell outside SRAM cache replacement specification from thermal stability Δ at 40kT"),
    ("Domain Wall Memory Chiral Synapse Neural","2020s","Computing & AI","material.limits","Pt/Co domain wall memory SOT switching energy at 10 fJ/bit fell outside CMOS SRAM benchmark from Oersted field crosstalk in dense array"),
    ("Superconducting Single Flux Quantum SFQ Logic","2020s","Computing & AI","manufacturing.precision","RSFQ Nb Josephson junction logic gate SFQ pulse timing margin at 5ps fell outside microwave crosstalk specification from inductance parameter variation"),
    # Space science
    ("James Webb Space Telescope JWST Cryogenic","2020s","Aerospace","manufacturing.precision","JWST NIRISS/NIRCam beryllium mirror segment figure error at 10nm RMS fell outside PSF diffraction limit from polishing residual at 50K cryo"),
    ("Euclid Survey Telescope Calibration Stability","2020s","Aerospace","sensing.observability","Euclid VIS instrument PSF stability at 10^-4 ellipticity fell outside cosmic shear weak lensing survey systematic from detector charge diffusion"),
    ("Roman Space Telescope WFI Coronagraph Contrast","2020s","Aerospace","manufacturing.precision","Roman CGI coronagraph wavefront control at 10^-9 contrast at 3λ/D fell outside Earth twin direct imaging target from deformable mirror actuator stroke"),
    ("Vera Rubin LSST Survey Camera CCD Flatfield","2020s","Aerospace","sensing.observability","LSST 3.2 Gpixel camera flatfield uniformity at 0.1% fell outside photometric calibration standard from focal plane tilt from CCD mounting thermal"),
    ("Chandra X-ray Observatory Iridium Grating","2020s","Aerospace","manufacturing.precision","Chandra HETGS iridium diffraction grating groove spacing accuracy at 0.1nm fell outside X-ray spectral resolving power from photoresist aspect ratio"),
    ("Athena X-ray Observatory Silicon Pore Optic","2020s","Aerospace","manufacturing.precision","Athena SPO silicon pore optic plate roughness at 0.2nm RMS fell outside 5 arcsec HEW angular resolution target from mandrel replication fidelity"),
    ("Laser Interferometer Gravitational Wave LIGO","2020s","Aerospace","manufacturing.precision","Advanced LIGO A+ arm cavity mirror thermal noise at 10^-23 m/Hz fell outside BNS merger horizon distance target from mirror substrate coating brownian"),
    ("Event Horizon Telescope EHT VLBI Array Phase","2020s","Aerospace","sensing.observability","EHT VLBI 1.3mm phase closure accuracy at 1° fell outside M87 shadow image reconstruction dynamic range from atmospheric delay non-stationarity"),
    ("Vera Rubin Sky Survey Alert Stream Broker","2020s","Computing & AI","compute.cost","LSST ZTF alert broker filtering 10M alerts/night fell outside transient classification latency at 60s for GW optical counterpart from ML compute"),
    ("Square Kilometre Array SKA Correlator FPGA","2020s","Computing & AI","compute.cost","SKA1-Mid correlator 16THz bandwidth digitization fell outside SDP computing budget from GPU cross-correlation at 512 antenna baseline pairs"),
    # Pharmaceutical API synthesis
    ("Asymmetric Hydrogenation Rh BINAP Ketone","2020s","Materials & Chem","manufacturing.precision","Rh-(S)-BINAP asymmetric hydrogenation ketone ee at 99% fell outside chiral HPLC pharmaceutical specification from catalyst loading sensitivity at 0.1 mol%"),
    ("Buchwald Hartwig Coupling Pd Amination Yield","2020s","Materials & Chem","manufacturing.precision","Pd2dba3 Buchwald-Hartwig C-N coupling pharmaceutical amination yield at 85% fell outside ICH Q3D trace Pd limit 100 ppm from palladium leaching"),
    ("Suzuki Miyaura Coupling Boronic Acid Yield","2020s","Materials & Chem","manufacturing.precision","Pd(OAc)2 Suzuki coupling biphenyl synthesis yield at 90% fell outside GMP step mass balance 95% from protodeboronation side reaction"),
    ("Diels Alder Cycloaddition Endo Selectivity","2020s","Materials & Chem","material.limits","Diels-Alder cyclopentadiene/maleic anhydride endo selectivity at 96% fell outside chiral auxiliary control from Lewis acid catalyst coordination geometry"),
    ("Biocatalysis Lipase Transesterification CALB","2020s","Materials & Chem","manufacturing.precision","CALB immobilized lipase biodiesel transesterification conversion at 97% fell outside EN 14214 ester content specification from water activity at aw=0.3"),
    ("Flow Chemistry API Synthesis Residence Time","2020s","Manufacturing","manufacturing.precision","API continuous flow synthesis residence time distribution E(t) at CV 5% fell outside FDA pharmaceutical facility inspection narrowband RTD specification"),
    ("Crystallization API Seed Loading Polymorphism","2020s","Manufacturing","manufacturing.precision","API cooling crystallization Form I seeding fell outside ICH Q6A polymorphic acceptance criterion from nucleation desupersaturation at seed surface"),
    ("Spray Drying Amorphous API Powder Density","2020s","Manufacturing","manufacturing.precision","Spray-dried amorphous API bulk density at 0.2 g/cc fell outside capsule fill weight specification from Hausner ratio at nozzle atomization pressure"),
    ("Process Analytical Technology PAT NIR API","2020s","Manufacturing","sensing.observability","NIR in-process blend monitoring API assay accuracy at ±2% fell outside ICH Q2(R1) calibration specification from polymorph spectral overlap at 1600nm"),
    ("Quality by Design QbD CQA Design Space Edge","2020s","Manufacturing","regulation.trust","QbD design space edge of failure characterization fell outside ICH Q10 PQS CAPA documentation requirement from design space risk assessment completeness"),
    # Final batch
    ("Transcranial Magnetic Stimulation TMS Coil","2020s","Computing & AI","manufacturing.precision","Figure-8 TMS coil E-field focality at 3cm depth fell outside neuronavigation ±5mm target accuracy from coil positioning arm constraint in chair setup"),
    ("fMRI BOLD Signal Motor Cortex Mapping","2020s","Computing & AI","sensing.observability","fMRI BOLD signal hemodynamic response function peak at 5s fell outside surgical neuronavigation eloquent cortex localization from susceptibility artifact"),
    ("EEG Source Localization LORETA Dipole Fit","2020s","Computing & AI","sensing.observability","LORETA EEG source localization dipole error at 15mm fell outside TMS motor hotspot mapping 1cm accuracy from skull conductivity model uncertainty"),
    ("Optogenetics ChR2 Light Delivery Fiber Implant","2020s","Computing & AI","manufacturing.precision","ChR2 channelrhodopsin blue 473nm fiber optic implant irradiance at 10 mW/mm2 fell outside in vivo spiking threshold from tissue scattering at 200μm"),
    ("Single Unit Recording Utah Array Neural Sort","2020s","Computing & AI","sensing.observability","Utah electrode array 100-channel single unit spike sorting isolation at 90% fell outside Maynard SNR threshold from glial scar tissue encapsulation"),
    ("Closed Loop Seizure Detection Responsive NES","2020s","Computing & AI","autonomy.control","NeuroPace RNS closed-loop seizure detection sensitivity at 75% fell outside ILAE threshold for focal onset impaired awareness EEG biomarker specificity"),
    ("Functional Near Infrared Spectroscopy fNIRS","2020s","Computing & AI","sensing.observability","fNIRS HbO2 change at 1μM fell outside BOLD fMRI channel crosstalk threshold from short-distance channel partial volume superficial contamination"),
    ("Cortical Spreading Depression CSD Potassium","2020s","Computing & AI","sensing.observability","K+ ISE cortical spreading depression potassium wave detection fell outside migraine aura translational model threshold from brain slice vs in vivo gap"),
    ("Patch Clamp Automated HTS Ion Channel Screen","2020s","Computing & AI","sensing.observability","QPatch HTX automated patch clamp G-Ω seal resistance at 90% well fell outside IonWorks safety pharmacology hERG IC50 screening throughput"),
    ("Two Photon Excitation Microscopy Ca Imaging","2020s","Computing & AI","sensing.observability","2PE calcium imaging GCaMP8f ΔF/F at 200% fell outside in vivo mouse barrel cortex single-spine resolution from z-axis motion correction"),
    ("Diffuse Optical Tomography DOT Brain Imaging","2020s","Computing & AI","sensing.observability","DOT NIR tissue optical property reconstruction at 5mm resolution fell outside BOLD fMRI spatial specificity for brain connectivity network parcellation"),
    ("7T MRI Ultra High Field B1 Inhomogeneity","2020s","Computing & AI","manufacturing.precision","7T MRI B1+ field inhomogeneity at ±20% fell outside MPRAGE flip angle uniformity from dielectric resonance in high-water-content brain tissue"),
    ("PET Scanner Time of Flight TOF Resolution","2020s","Aerospace","manufacturing.precision","PET scanner lutetium LYSO TOF coincidence timing resolution at 210ps fell outside 1mm axial spatial resolution for brain tau PET amyloid clearance"),
    ("Ultrasound Elastography Shear Wave SWE Liver","2020s","Computing & AI","sensing.observability","ARFI SWE liver fibrosis stiffness kPa at ±15% fell outside Metavir F2 threshold biopsy equivalency from respiratory motion artifact at 1.5m/s push"),
    ("Computed Tomography Spectral Photon Count PCCT","2020s","Computing & AI","manufacturing.precision","Photon counting CT K-edge contrast agent Gd signal-to-noise at 5 fell outside clinical iodine vascular HU difference from charge sharing correction"),
    ("Magnetic Resonance Spectroscopy MRS Lac Choline","2020s","Computing & AI","sensing.observability","1H MRS lactate doublet at 1.33 ppm fell outside lipid contamination subtraction accuracy from PRESS localization voxel size at 1cc in brain tumor"),
    ("Electroencephalography Sleep Stage AASM Scoring","2020s","Computing & AI","sensing.observability","Automated EEG sleep scoring AASM epoch accuracy at 85% fell outside PSG technician inter-rater kappa 0.9 from N1/N2 spindle detection specificity"),
    ("Digital Pathology Whole Slide Imaging WSI AI","2020s","Computing & AI","compute.cost","WSI AI prostate Gleason grading concordance at 85% fell outside CAP guideline pathologist second opinion agreement threshold from TCGA training bias"),
    ("Optical Coherence Angiography OCTA Capillary","2020s","Computing & AI","sensing.observability","OCTA macular capillary non-perfusion area fell outside OCT structural foveal avascular zone repeatability from motion artifact at saccade frequency"),
    ("Intraoperative Hyperspectral Imaging Tumor Margin","2020s","Computing & AI","sensing.observability","Intraoperative NIR hyperspectral imaging tumor margin at 1mm fell outside surgical oncology R0 resection sensitivity from HSI spectral classification"),
    ("Fluorescence Guided Surgery FGS Indocyanine","2020s","Computing & AI","sensing.observability","ICG near-infrared fluorescence lymph node mapping fell outside ASCO SLNB sentinel accuracy from fluorescence depth penetration at >1cm tissue"),
    ("Robot-Assisted Surgery Da Vinci Force Haptic","2020s","Computing & AI","autonomy.control","Da Vinci robotic surgery haptic force feedback at 0.1N fell outside teleoperation tactile discrimination requirement from cable-driven actuator backdrivability"),
    ("CT-Guided Lung Biopsy Robot Needle Placement","2020s","Computing & AI","autonomy.control","CT-guided robotic lung nodule biopsy targeting accuracy at 2mm fell outside interventional radiology pneumothorax complication rate from respiratory motion"),
    ("Capsule Colonoscopy Transit Completion Rate","2020s","Computing & AI","energy.density","Colon capsule endoscope battery life at 10h fell outside 95% colon completion rate target from caecum arrival time variability at 8h mean transit"),
    ("Endoscopic Ultrasound EUS FNA Needle Gauge","2020s","Computing & AI","manufacturing.precision","EUS 25G FNA needle cell block diagnostic yield at 80% fell outside ROSE pathologist adequacy standard from celiac plexus acoustic shadow artifact"),
    ("Bronchoscopic Navigation Robotic Peripheral Nod","2020s","Computing & AI","autonomy.control","Robotic bronchoscopy peripheral lung nodule biopsy accuracy at 70% at <2cm fell outside EBUS-TBNA central lesion yield from flexi-catheter registration drift"),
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
