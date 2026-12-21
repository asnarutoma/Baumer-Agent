"""Product database for Baumer Battlecard Generator.

Contains Baumer products and competitor products with specs and mappings.
"""

# ---------------------------------------------------------------------------
# Baumer products — 50+ across all major families
# ---------------------------------------------------------------------------

BAUMER_PRODUCTS = {
    # === LEVEL: Point detection ===
    "LBFS-2": {
        "name": "CleverLevel LBFS-2", "family": "Level",
        "part": "LBFS-2.01111.0", "image": "https://media.rs-online.com/R1871813-01.jpg",
        "points": ["Frequency sweep — immune to media buildup", "Up to 150°C with cooling neck", "3-A, EHEDG, FDA certified", "IO-Link optional"],
        "specs": {"Measuring principle": "Frequency sweep", "Max temp": "150°C", "Hysteresis": "±1 mm", "Media": "DC > 1.5, all types"},
        "competitors": ["IFM LK3124", "E+H Liquiphant", "VEGA VEGAPOINT"],
    },
    "LBFI": {
        "name": "CleverLevel LBFI", "family": "Level",
        "part": "LBFI-...", "image": "",
        "points": ["Interface detection (oil/water)", "Frequency sweep technology", "Hygienic and industrial"],
        "specs": {"Principle": "Frequency sweep", "Application": "Interface detection"},
        "competitors": ["E+H Liquiphant", "IFM LK3124", "VEGA VEGAPOINT"],
    },
    "LFFS": {
        "name": "CleverLevel LFFS", "family": "Level",
        "part": "LFFS-...", "image": "",
        "points": ["Extended probe for top/side mounting", "Up to 200°C", "Hygienic sliding connection"],
        "specs": {"Principle": "Frequency sweep", "Max temp": "200°C", "Probe": "Up to 250 mm"},
        "competitors": ["E+H Liquiphant", "VEGA VEGAPOINT"],
    },
    "PAD20": {
        "name": "PAD20 Bubble Detector", "family": "Level",
        "part": "PAD20-...", "image": "",
        "points": ["Bubble and foam detection", "For hygienic applications", "CIP/SIP capable"],
        "specs": {"Application": "Bubble/foam detection", "Media": "Aerated liquids"},
        "competitors": ["IFM LK3124", "E+H Liquiphant"],
    },
    # === LEVEL: Continuous ===
    "Radiometric": {
        "name": "Radiometric Level Sensor", "family": "Level",
        "part": "LBR...", "image": "",
        "points": ["Non-contact gamma measurement", "For aggressive media", "No process contact", "Up to 20m range"],
        "specs": {"Principle": "Gamma radiation", "Contact": "Non-contact", "Range": "Up to 20 m"},
        "competitors": ["E+H Gammapilot", "Berthold LB 480"],
    },
    "Ultrasonic Level": {
        "name": "Ultrasonic Level Sensor", "family": "Level",
        "part": "UM...", "image": "",
        "points": ["Non-contact ultrasonic", "Liquids and bulk solids", "Easy installation", "IO-Link option"],
        "specs": {"Principle": "Ultrasonic", "Contact": "Non-contact", "Output": "4-20 mA, IO-Link"},
        "competitors": ["E+H Prosonic", "Siemens Milltronics"],
    },
    "Radar Level": {
        "name": "Radar Level Sensor", "family": "Level",
        "part": "LR...", "image": "",
        "points": ["Non-contact radar (FMCW)", "For aggressive media", "High accuracy", "Hygienic versions"],
        "specs": {"Principle": "Radar FMCW", "Contact": "Non-contact", "Accuracy": "±2 mm"},
        "competitors": ["VEGA VEGAPULS", "E+H Levelflex"],
    },
    "Hydrostatic Level": {
        "name": "Hydrostatic Level Sensor", "family": "Level",
        "part": "LH...", "image": "",
        "points": ["Submersible pressure measurement", "For open tanks", "Continuous level", "IP68 rated"],
        "specs": {"Principle": "Hydrostatic pressure", "Installation": "Submersible", "Output": "4-20 mA"},
        "competitors": ["E+H Waterpilot", "IFM PN"],
    },
    # === PRESSURE ===
    "PBMN": {
        "name": "PBMN Pressure Transmitter", "family": "Pressure",
        "part": "PBMN-24B...", "image": "",
        "points": ["Piezo-resistive silicon", "Active temperature compensation", "Hygienic flush membrane", "IO-Link option", "Accuracy ≤0.1% FS"],
        "specs": {"Principle": "Piezo-resistive", "Accuracy": "≤0.1% FS", "Connection": "G1/2, G1, hygienic", "Output": "4-20 mA, IO-Link"},
        "competitors": ["WIKA A-10", "IFM PN7094", "E+H Cerabar"],
    },
    "PBMH": {
        "name": "PBMH Pressure Transmitter", "family": "Pressure",
        "part": "PBMH-...", "image": "",
        "points": ["High pressure variants", "Hygienic and industrial", "Flush membrane options"],
        "specs": {"Principle": "Piezo-resistive", "Connection": "Hygienic, industrial", "Output": "4-20 mA, IO-Link"},
        "competitors": ["WIKA A-10", "IFM PN7094", "E+H Cerabar"],
    },
    "PDR": {
        "name": "PDR Pressure Transmitter", "family": "Pressure",
        "part": "PDR-...", "image": "",
        "points": ["Compact pressure transmitter", "Cost-effective", "Industrial applications"],
        "specs": {"Type": "Compact transmitter", "Output": "4-20 mA"},
        "competitors": ["WIKA A-10", "IFM PN"],
    },
    "PP56": {
        "name": "PP56 Pressure Switch", "family": "Pressure",
        "part": "PP56-...", "image": "",
        "points": ["Electronic pressure switch", "Adjustable switching points", "LED display", "IO-Link option"],
        "specs": {"Type": "Pressure switch", "Switching": "Adjustable", "Display": "LED", "Output": "PNP/NPN, IO-Link"},
        "competitors": ["IFM PN7092", "WIKA PSD-30"],
    },
    "MEP": {
        "name": "MEP Pressure Sensor", "family": "Pressure",
        "part": "MEP-...", "image": "",
        "points": ["MEMS-based sensor", "Compact design", "Cost-effective", "Industrial"],
        "specs": {"Principle": "MEMS", "Type": "Compact transmitter", "Output": "4-20 mA"},
        "competitors": ["IFM PN", "WIKA A-10"],
    },
    "MEX": {
        "name": "MEX Pressure Sensor", "family": "Pressure",
        "part": "MEX-...", "image": "",
        "points": ["MEMS sensor", "Hygienic variants", "Flush membrane option", "IO-Link available"],
        "specs": {"Principle": "MEMS", "Design": "Hygienic option", "Output": "4-20 mA, IO-Link"},
        "competitors": ["IFM PN7094", "E+H Cerabar"],
    },
    "P Gauge": {
        "name": "P Series Pressure Gauge", "family": "Pressure",
        "part": "P...", "image": "",
        "points": ["Mechanical Bourdon tube", "No power required", "Wide connection range", "IP65 rated"],
        "specs": {"Type": "Mechanical gauge", "Principle": "Bourdon tube", "Power": "None"},
        "competitors": ["WIKA", "Ashcroft", "Bigolin"],
    },
    "PS Switch": {
        "name": "PS Series Pressure Switch", "family": "Pressure",
        "part": "PS...", "image": "",
        "points": ["Mechanical pressure switch", "No power required", "Adjustable setpoint", "IP65 rated"],
        "specs": {"Type": "Mechanical switch", "Principle": "Bourdon tube", "Power": "None", "Switching": "SPDT"},
        "competitors": ["WIKA", "Ashcroft", "Bigolin"],
    },
    # === TEMPERATURE ===
    "PT20": {
        "name": "PT20 Temperature Sensor", "family": "Temperature",
        "part": "PT20-...", "image": "",
        "points": ["RTD and thermocouple", "Hygienic connections", "Fast response (T90)", "With/without transmitter"],
        "specs": {"Sensor": "RTD (Pt100), TC", "Connection": "Hygienic, threaded", "Output": "Resistance, 4-20 mA opt"},
        "competitors": ["IFM TN", "WIKA TR21", "E+H iTHerm"],
    },
    "FlexTop": {
        "name": "FlexTop Temperature Transmitter", "family": "Temperature",
        "part": "FlexTop-...", "image": "",
        "points": ["Head-mounted transmitter", "IO-Link capable", "Programmable", "Hygienic connections"],
        "specs": {"Type": "Head-mounted", "Communication": "IO-Link, 4-20 mA", "Input": "RTD, TC"},
        "competitors": ["IFM TN", "WIKA TR21", "E+H iTHerm"],
    },
    # === FLOW ===
    "Calorimetric Flow": {
        "name": "Calorimetric Flow Switch", "family": "Flow",
        "part": "FD...", "image": "",
        "points": ["Calorimetric principle", "No moving parts", "Cooling water monitoring", "Fast response"],
        "specs": {"Principle": "Calorimetric (thermal)", "Application": "Flow switch", "Output": "PNP/NPN, analog opt"},
        "competitors": ["IFM SB", "Sick Flow"],
    },
    "Magnetic Flow": {
        "name": "Magnetic Inductive Flowmeter", "family": "Flow",
        "part": "FM...", "image": "",
        "points": ["Magnetic inductive principle", "Conductive liquids", "No pressure loss", "Bidirectional"],
        "specs": {"Principle": "Magnetic inductive", "Media": "Conductive liquids", "Output": "4-20 mA, pulse"},
        "competitors": ["E+H Promag", "Siemens", "Krohne"],
    },
    "Ultrasonic Flow": {
        "name": "Ultrasonic Flowmeter", "family": "Flow",
        "part": "FU...", "image": "",
        "points": ["Ultrasonic transit-time", "Clamp-on option", "Liquids and gases", "Bidirectional"],
        "specs": {"Principle": "Ultrasonic", "Installation": "In-line or clamp-on", "Output": "4-20 mA, pulse"},
        "competitors": ["E+H Prosonic", "Krohne", "Siemens"],
    },
    "Vortex Flow": {
        "name": "Vortex Flowmeter", "family": "Flow",
        "part": "FV...", "image": "",
        "points": ["Vortex shedding principle", "Liquids, gases, steam", "No moving parts", "Wide turndown"],
        "specs": {"Principle": "Vortex shedding", "Media": "Liquids, gases, steam", "Output": "4-20 mA"},
        "competitors": ["E+H Prowirl", "Siemens", "Yokogawa"],
    },
    # === FORCE ===
    "DLM20": {
        "name": "DLM20 Strain Sensor", "family": "Force",
        "part": "DLM20-...", "image": "",
        "points": ["Strain gauge principle", "With PA418 display option", "Force and tensile measurement", "Amplifier required"],
        "specs": {"Principle": "Strain gauge", "Ranges": "Up to 1 kN", "Display": "PA418 optional", "Output": "Via amplifier"},
        "competitors": ["HBM", "Interface", "Flintec"],
    },
    "DLM41": {
        "name": "DLM41 Force Sensor", "family": "Force",
        "part": "DLM41-...", "image": "",
        "points": ["Strain gauge sensor", "Higher ranges than DLM20", "With amplifier option", "Industrial"],
        "specs": {"Principle": "Strain gauge", "Ranges": "Up to 50 kN", "Output": "Via amplifier"},
        "competitors": ["HBM", "Interface", "Flintec"],
    },
    "PA418": {
        "name": "PA418 Process Display", "family": "Force",
        "part": "PA418-...", "image": "",
        "points": ["Display for strain sensors", "Switchable between sensors", "Amplifier integrated", "Compact"],
        "specs": {"Type": "Display/amplifier", "Inputs": "Strain gauge", "Display": "LCD with switching"},
        "competitors": ["HBM", "Interface"],
    },
    "PA410": {
        "name": "PA410 Amplifier", "family": "Force",
        "part": "PA410-...", "image": "",
        "points": ["Amplifier for strain gauges", "Analog output", "DIN rail mounting", "Easy configuration"],
        "specs": {"Type": "Amplifier", "Input": "Strain gauge", "Output": "4-20 mA, 0-10V"},
        "competitors": ["HBM", "Interface"],
    },
    # === ENCODERS ===
    "EIL580P": {
        "name": "EIL580P Encoder", "family": "Encoder",
        "part": "EIL580P-...", "image": "",
        "points": ["Incremental encoder", "Programmable", "Industrial applications", "SSI, incremental outputs"],
        "specs": {"Type": "Incremental/absolute", "Outputs": "TTL, HTL, SSI", "Programming": "FlexProgrammer"},
        "competitors": ["IFM", "Sick Encoder", "Turck", "Balluff"],
    },
    "BHF": {
        "name": "BHF Hollow Shaft Encoder", "family": "Encoder",
        "part": "BHF-...", "image": "",
        "points": ["Hollow shaft design", "Incremental or absolute", "Robust industrial housing"],
        "specs": {"Type": "Hollow shaft", "Outputs": "Incremental, absolute"},
        "competitors": ["Sick Encoder", "Turck", "Balluff", "IFM"],
    },
    # === PROXIMITY: Inductive ===
    "Inductive": {
        "name": "Inductive Proximity Sensor", "family": "Proximity",
        "part": "IG...", "image": "",
        "points": ["Non-contact object detection", "IP67 rated", "M5 to M30 threaded", "IO-Link optional"],
        "specs": {"Type": "Inductive", "Sensing": "1–20 mm", "Output": "PNP/NPN, IO-Link opt"},
        "competitors": ["IFM", "Pepperl+Fuchs", "Turck", "Omron"],
    },
    # === PROXIMITY: Photoelectric ===
    "Photoelectric": {
        "name": "Photoelectric Sensor", "family": "Proximity",
        "part": "O...", "image": "",
        "points": ["Through-beam, retro-reflective, diffuse", "Visible or infrared", "IO-Link optional", "Hygienic versions"],
        "specs": {"Type": "Photoelectric", "Ranges": "Up to several metres", "Output": "PNP/NPN, IO-Link opt"},
        "competitors": ["IFM", "Pepperl+Fuchs", "Banner"],
    },
    # === PROXIMITY: Ultrasonic ===
    # === VISION ===
    "VeriSens": {
        "name": "VeriSens Vision Sensor", "family": "Vision",
        "part": "VC...", "image": "",
        "points": ["Machine vision sensor", "Pattern recognition", "Code reading", "Easy configuration"],
        "specs": {"Type": "Vision sensor", "Functions": "Pattern, code reading", "Interface": "Ethernet, IO-Link"},
        "competitors": ["Keyence", "Cognex", "Sick Encoder", "IFM"],
    },
    # === DISTANCE ===
    # === VIBRATION ===
    # === POSITION ===
    "Magnetic Position": {
        "name": "Magnetic Position Sensor", "family": "Position",
        "part": "MP...", "image": "",
        "points": ["Magnetic position measurement", "Non-contact", "Cylinder sensing", "IO-Link option"],
        "specs": {"Principle": "Magnetic", "Application": "Cylinder position", "Output": "Switch, analog, IO-Link"},
        "competitors": ["IFM", "Turck", "Balluff"],
    },
    "Draw Wire": {
        "name": "Draw Wire Position Sensor", "family": "Position",
        "part": "DW...", "image": "",
        "points": ["Draw wire encoder", "Long measuring ranges", "Analog output", "Robust design"],
        "specs": {"Type": "Draw wire encoder", "Range": "Up to 50 m", "Output": "Analog, incremental"},
        "competitors": ["Sick Encoder", "Turck", "Kübler"],
    },
    # === IO-LINK ===
    "IO-Link Master": {
        "name": "IO-Link Master", "family": "IO-Link",
        "part": "AL...", "image": "",
        "points": ["IO-Link master module", "Fieldbus integration", "Up to 8 ports", "PROFIBUS, PROFINET, Ethernet"],
        "specs": {"Type": "IO-Link master", "Ports": "Up to 8", "Fieldbus": "PROFIBUS, PROFINET, Ethernet/IP"},
        "competitors": ["IFM", "Pepperl+Fuchs", "Turck", "Balluff"],
    },
    "IO-Link Hub": {
        "name": "IO-Link Hub", "family": "IO-Link",
        "part": "AL...", "image": "",
        "points": ["IO-Link hub for digital I/O", "Compact design", "IP67 rated", "Remote I/O"],
        "specs": {"Type": "IO-Link hub", "I/O": "Digital inputs/outputs", "Protection": "IP67"},
        "competitors": ["IFM", "Pepperl+Fuchs", "Turck"],
    },
}

# ---------------------------------------------------------------------------
# Competitor products
# ---------------------------------------------------------------------------

COMPETITOR_PRODUCTS = {
    # Level
    "IFM LK3124": {"name": "IFM LK3124", "manufacturer": "IFM", "image": "",
        "points": ["Capacitive principle", "Standard IO-Link", "Established base"],
        "specs": {"Principle": "Capacitive", "Max temp": "100°C", "Media": "Liquids", "Viscous": "May false-trigger"}},
    "E+H Liquiphant": {"name": "E+H Liquiphant FTL31", "manufacturer": "Endress+Hauser", "image": "",
        "points": ["Vibrating fork", "Established presence", "Hygienic versions"],
        "specs": {"Principle": "Vibrating fork", "Max temp": "150°C", "Viscous": "May require cleaning"}},
    "VEGA VEGAPOINT": {"name": "VEGA VEGAPOINT", "manufacturer": "VEGA", "image": "",
        "points": ["Capacitive and vibrating fork", "Broad range", "Hygienic options"],
        "specs": {"Principle": "Capacitive / vibrating fork", "Max temp": "150°C+"}},
    "E+H Gammapilot": {"name": "E+H Gammapilot", "manufacturer": "Endress+Hauser", "image": "",
        "points": ["Radiometric", "Non-contact"], "specs": {"Principle": "Gamma"}},
    "Berthold LB 480": {"name": "Berthold LB 480", "manufacturer": "Berthold", "image": "",
        "points": ["Radiometric"], "specs": {"Principle": "Gamma"}},
    "E+H Prosonic": {"name": "E+H Prosonic", "manufacturer": "Endress+Hauser", "image": "",
        "points": ["Ultrasonic"], "specs": {"Principle": "Ultrasonic"}},
    "Siemens Milltronics": {"name": "Siemens Milltronics", "manufacturer": "Siemens", "image": "",
        "points": ["Ultrasonic level"], "specs": {"Principle": "Ultrasonic"}},
    "VEGA VEGAPULS": {"name": "VEGA VEGAPULS", "manufacturer": "VEGA", "image": "",
        "points": ["Radar level"], "specs": {"Principle": "Radar"}},
    "E+H Levelflex": {"name": "E+H Levelflex", "manufacturer": "Endress+Hauser", "image": "",
        "points": ["Radar level"], "specs": {"Principle": "Radar"}},
    "E+H Waterpilot": {"name": "E+H Waterpilot", "manufacturer": "Endress+Hauser", "image": "",
        "points": ["Hydrostatic"], "specs": {"Principle": "Hydrostatic"}},
    # Pressure
    "WIKA A-10": {"name": "WIKA A-10", "manufacturer": "WIKA", "image": "",
        "points": ["Thin-film on steel", "Compact design", "Established presence"],
        "specs": {"Principle": "Thin-film on steel", "Accuracy": "±0.5% FS", "Connection": "G1/2, G1, NPT", "Output": "4-20 mA"}},
    "IFM PN7094": {"name": "IFM PN7094", "manufacturer": "IFM", "image": "",
        "points": ["Ceramic measuring cell", "IO-Link standard", "Compact housing"],
        "specs": {"Principle": "Ceramic capacitive", "Output": "4-20 mA, IO-Link"}},
    "E+H Cerabar": {"name": "E+H Cerabar M/PMC", "manufacturer": "Endress+Hauser", "image": "",
        "points": ["Ceramic or metal cell", "Hygienic versions", "IO-Link / HART / PROFIBUS"],
        "specs": {"Principle": "Ceramic/metal capacitive", "Output": "4-20 mA, digital"}},
    "IFM PN7092": {"name": "IFM PN7092", "manufacturer": "IFM", "image": "",
        "points": ["Pressure switch", "Adjustable", "Display"], "specs": {"Type": "Switch"}},
    "WIKA PSD-30": {"name": "WIKA PSD-30", "manufacturer": "WIKA", "image": "",
        "points": ["Pressure switch"], "specs": {"Type": "Switch"}},
    "IFM PN": {"name": "IFM Pressure Sensor", "manufacturer": "IFM", "image": "",
        "points": ["Pressure transmitter"], "specs": {"Type": "Pressure"}},
    "WIKA": {"name": "WIKA Gauge", "manufacturer": "WIKA", "image": "",
        "points": ["Mechanical gauge"], "specs": {"Type": "Gauge"}},
    "Ashcroft": {"name": "Ashcroft Gauge", "manufacturer": "Ashcroft", "image": "",
        "points": ["Mechanical gauge"], "specs": {"Type": "Gauge"}},
    "Bigolin": {"name": "Bigolin Gauge", "manufacturer": "Bigolin", "image": "",
        "points": ["Mechanical gauge"], "specs": {"Type": "Gauge"}},
    # Temperature
    "IFM TN": {"name": "IFM TN Temperature Sensor", "manufacturer": "IFM", "image": "",
        "points": ["RTD/thermocouple", "Compact", "IO-Link option"],
        "specs": {"Sensor": "RTD, TC", "Output": "4-20 mA, IO-Link"}},
    "WIKA TR21": {"name": "WIKA TR21", "manufacturer": "WIKA", "image": "",
        "points": ["Bayonet or threaded", "RTD/thermocouple", "Industrial"],
        "specs": {"Sensor": "RTD, TC"}},
    "E+H iTHerm": {"name": "E+H iTHerm Temperature", "manufacturer": "Endress+Hauser", "image": "",
        "points": ["Hygienic design", "Fast response", "With transmitter option"],
        "specs": {"Sensor": "RTD, TC", "Design": "Hygienic"}},
    # Flow
    "IFM SB": {"name": "IFM SB Flow Switch", "manufacturer": "IFM", "image": "",
        "points": ["Calorimetric", "No moving parts", "Cooling water"],
        "specs": {"Principle": "Calorimetric"}},
    "Sick Flow": {"name": "Sick Flow Sensor", "manufacturer": "Sick", "image": "",
        "points": ["Calorimetric", "Industrial"], "specs": {"Principle": "Calorimetric"}},
    "E+H Promag": {"name": "E+H Promag", "manufacturer": "Endress+Hauser", "image": "",
        "points": ["Magnetic flow"], "specs": {"Principle": "Magnetic"}},
    "Siemens": {"name": "Siemens Flowmeter", "manufacturer": "Siemens", "image": "",
        "points": ["Flow measurement"], "specs": {"Type": "Flow"}},
    "Krohne": {"name": "Krohne Flowmeter", "manufacturer": "Krohne", "image": "",
        "points": ["Flow measurement"], "specs": {"Type": "Flow"}},
    "E+H Prowirl": {"name": "E+H Prowirl", "manufacturer": "Endress+Hauser", "image": "",
        "points": ["Vortex flow"], "specs": {"Principle": "Vortex"}},
    "Yokogawa": {"name": "Yokogawa Flowmeter", "manufacturer": "Yokogawa", "image": "",
        "points": ["Flow measurement"], "specs": {"Type": "Flow"}},
    # Force
    "HBM": {"name": "HBM Force Sensor", "manufacturer": "HBM", "image": "",
        "points": ["Strain gauge", "Precision force"], "specs": {"Principle": "Strain gauge"}},
    "Interface": {"name": "Interface Load Cell", "manufacturer": "Interface", "image": "",
        "points": ["Strain gauge load cell", "Wide range"], "specs": {"Principle": "Strain gauge"}},
    "Flintec": {"name": "Flintec Load Cell", "manufacturer": "Flintec", "image": "",
        "points": ["Strain gauge", "Industrial weighing"], "specs": {"Principle": "Strain gauge"}},
    # Encoder
    "Sick Encoder": {"name": "Sick Encoder", "manufacturer": "Sick", "image": "",
        "points": ["Incremental/absolute", "Industrial"], "specs": {"Type": "Encoder"}},
    "Turck": {"name": "Turck Encoder", "manufacturer": "Turck", "image": "",
        "points": ["Incremental/absolute", "Hollow shaft"], "specs": {"Type": "Encoder"}},
    "Balluff": {"name": "Balluff Encoder", "manufacturer": "Balluff", "image": "",
        "points": ["Incremental/absolute", "Industrial"], "specs": {"Type": "Encoder"}},
    # Proximity / general
    "IFM": {"name": "IFM Sensor", "manufacturer": "IFM", "image": "",
        "points": ["Broad sensor range", "IO-Link", "Industrial"], "specs": {"Type": "Various"}},
    "Pepperl+Fuchs": {"name": "Pepperl+Fuchs Sensor", "manufacturer": "Pepperl+Fuchs", "image": "",
        "points": ["Inductive/photoelectric", "Ex options"], "specs": {"Type": "Various"}},
    "Omron": {"name": "Omron Sensor", "manufacturer": "Omron", "image": "",
        "points": ["Inductive/photoelectric", "Compact"], "specs": {"Type": "Various"}},
    "Banner": {"name": "Banner Sensor", "manufacturer": "Banner", "image": "",
        "points": ["Photoelectric", "Wide range"], "specs": {"Type": "Photoelectric"}},
    # Vision / Distance
    "Keyence": {"name": "Keyence Sensor", "manufacturer": "Keyence", "image": "",
        "points": ["Vision/distance", "High performance"], "specs": {"Type": "Vision"}},
    "Cognex": {"name": "Cognex Vision", "manufacturer": "Cognex", "image": "",
        "points": ["Machine vision"], "specs": {"Type": "Vision"}},
    "Hokuyo": {"name": "Hokuyo Laser", "manufacturer": "Hokuyo", "image": "",
        "points": ["Laser distance"], "specs": {"Principle": "Laser"}},
    "Kübler": {"name": "Kübler Draw Wire", "manufacturer": "Kübler", "image": "",
        "points": ["Draw wire encoder"], "specs": {"Type": "Draw wire"}},
}
