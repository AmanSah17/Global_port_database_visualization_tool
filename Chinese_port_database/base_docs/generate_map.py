
import csv
import json
import os

# Configuration
CSV_FILE = 'china_ports_detailed.csv'
HTML_FILE = 'chinese_ports_map.html'

def get_function_labels(func_str):
    """
    Decodes the UN/LOCODE function string.
    """
    labels = []
    if not func_str or func_str == "--------":
        return ["Unknown"]
    
    mapping = {
        0: ("1", "Seaport"),
        1: ("2", "Rail Terminal"),
        2: ("3", "Road Terminal"),
        3: ("4", "Airport"),
        4: ("5", "Postal Exchange"),
        5: ("6", "Multimodal"),
        6: ("7", "Fixed Transport"),
        7: ("B", "Border Crossing")
    }
    
    for i, char in enumerate(func_str):
        if i in mapping:
            target_char, label = mapping[i]
            if char == target_char:
                labels.append(label)
    
    return labels

def get_icon_type(labels):
    """
    Returns an icon class based on the primary function.
    """
    if "Airport" in labels:
        return "plane", "blue"
    if "Seaport" in labels:
        return "anchor", "navy"
    if "Rail Terminal" in labels:
        return "train", "green"
    if "Road Terminal" in labels:
        return "truck", "orange"
    if "Border Crossing" in labels:
        return "flag", "red"
    return "map-marker", "gray"

def generate_html_map():
    mapped_ports = []
    unmapped_ports = []
    
    # Read CSV
    with open(CSV_FILE, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            lat = row.get('Latitude')
            lon = row.get('Longitude')
            name = row.get('Name', 'Unknown')
            
            # Create a display object
            func_labels = get_function_labels(row.get('Function', ''))
            icon, color = get_icon_type(func_labels)
            
            port_data = {
                "name": name,
                "unlocode": row.get('UNLOCODE', ''),
                "locode": row.get('LOCODE', ''),
                "subdiv": row.get('SubDiv', ''),
                "function_raw": row.get('Function', ''),
                "functions": ", ".join(func_labels),
                "status": row.get('Status', ''),
                "remarks": row.get('Remarks', ''),
                "icon": icon,
                "color": color
            }
            
            if lat and lon:
                try:
                    port_data["lat"] = float(lat)
                    port_data["lng"] = float(lon)
                    mapped_ports.append(port_data)
                except ValueError:
                    unmapped_ports.append(port_data)
            else:
                unmapped_ports.append(port_data)

    # HTML Template
    html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Chinese Ports Map (UN/LOCODE)</title>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    
    <!-- Leaflet CSS -->
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <!-- FontAwesome for Icons -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" />
    
    <style>
        body {{ margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
        #map {{ height: 100vh; width: 100%; }}
        
        .info-panel {{
            position: absolute;
            top: 10px;
            right: 10px;
            width: 300px;
            max-height: 90vh;
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 0 15px rgba(0,0,0,0.2);
            z-index: 1000;
            overflow-y: auto;
        }}
        
        .info-panel h2 {{ margin-top: 0; color: #333; font-size: 1.2rem; }}
        
        .stat-box {{
            display: flex;
            justify_content: space-between;
            margin-bottom: 10px;
            padding: 10px;
            background: #f8f9fa;
            border-radius: 4px;
        }}
        
        .unmapped-list {{
            margin-top: 15px;
            border-top: 1px solid #eee;
            padding-top: 10px;
        }}
        
        .unmapped-item {{
            padding: 5px 0;
            border-bottom: 1px solid #f0f0f0;
            font-size: 0.9rem;
        }}
        
        .legend {{
            margin-top: 15px;
        }}
        
        .legend-item {{
            display: flex;
            align-items: center;
            margin-bottom: 5px;
            font-size: 0.9rem;
        }}
        
        .legend-icon {{
            width: 20px;
            text-align: center;
            margin-right: 8px;
        }}
        
        /* Custom Marker Styles */
        .custom-div-icon {{
            background: transparent;
            border: none;
        }}
        
        .marker-pin {{
            width: 30px;
            height: 30px;
            border-radius: 50% 50% 50% 0;
            background: #307bea;
            position: absolute;
            transform: rotate(-45deg);
            left: 50%;
            top: 50%;
            margin: -15px 0 0 -15px;
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 3px 5px rgba(0,0,0,0.3);
        }}
        
        .marker-pin::after {{
            content: '';
            width: 24px;
            height: 24px;
            margin: 3px 0 0 3px;
            background: #fff;
            position: absolute;
            border-radius: 50%;
        }}
        
        .marker-icon {{
            position: absolute;
            width: 22px;
            font-size: 14px;
            left: 0;
            right: 0;
            margin: 8px auto;
            text-align: center;
            z-index: 10;
            color: #333;
            transform: rotate(45deg); /* Counteract pin rotation */
        }}

        /* Dynamic colors for pins */
        .pin-navy {{ background: #001f3f; }}
        .pin-blue {{ background: #0074D9; }}
        .pin-green {{ background: #2ECC40; }}
        .pin-orange {{ background: #FF851B; }}
        .pin-red {{ background: #FF4136; }}
        .pin-gray {{ background: #AAAAAA; }}

    </style>
</head>
<body>

    <div id="map"></div>
    
    <div class="info-panel">
        <h2>China Port Database</h2>
        <div class="stat-box">
            <div>
                <strong>Mapped:</strong><br>{len(mapped_ports)}
            </div>
            <div>
                <strong>Unmapped:</strong><br>{len(unmapped_ports)}
            </div>
        </div>
        
        <div class="legend">
            <strong>Legend</strong>
            <div class="legend-item"><div class="legend-icon"><i class="fa fa-anchor" style="color: #001f3f"></i></div>Seaport</div>
            <div class="legend-item"><div class="legend-icon"><i class="fa fa-plane" style="color: #0074D9"></i></div>Airport</div>
            <div class="legend-item"><div class="legend-icon"><i class="fa fa-train" style="color: #2ECC40"></i></div>Rail Terminal</div>
            <div class="legend-item"><div class="legend-icon"><i class="fa fa-truck" style="color: #FF851B"></i></div>Road Terminal</div>
            <div class="legend-item"><div class="legend-icon"><i class="fa fa-flag" style="color: #FF4136"></i></div>Border Crossing</div>
        </div>

        <div class="unmapped-list">
            <strong>Unmapped Locations (No Coords)</strong>
            <div style="max-height: 300px; overflow-y: auto;">
                {''.join([f'<div class="unmapped-item"><b>{p["name"]}</b> ({p["unlocode"]})<br><small>{p["functions"]}</small></div>' for p in unmapped_ports])}
            </div>
        </div>
    </div>

    <!-- Leaflet JS -->
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    
    <script>
        // --- 1. Google Streets (English Labels) ---
        // lyrs=m (Standard Roadmap)
        var googleStreets = L.tileLayer('https://mt1.google.com/vt/lyrs=m&x={{x}}&y={{y}}&z={{z}}&hl=en', {{
            maxZoom: 20,
            attribution: 'Google Maps'
        }});

        // --- 2. Google Hybrid (Satellite + English Labels) ---
        // lyrs=y (Satellite + Hybrid Labels)
        var googleHybrid = L.tileLayer('https://mt1.google.com/vt/lyrs=y&x={{x}}&y={{y}}&z={{z}}&hl=en', {{
            maxZoom: 20,
            attribution: 'Google Maps'
        }});

        // --- 3. Google Terrain (Physical) ---
        // lyrs=p (Terrain)
        var googleTerrain = L.tileLayer('https://mt1.google.com/vt/lyrs=p&x={{x}}&y={{y}}&z={{z}}&hl=en', {{
            maxZoom: 20,
            attribution: 'Google Maps'
        }});

        // --- 4. Esri World Imagery (High Res Satellite) ---
        // Pure Satellite, no labels. Good backup if Google fails.
        var esriSatellite = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
            attribution: 'Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community'
        }});

        // Initialize Map
        // Defaulting to Google Hybrid (Satellite + English Labels) per user preference for Satellite + English.
        var map = L.map('map', {{
            center: [35.8617, 104.1954],
            zoom: 4,
            layers: [googleHybrid] 
        }});

        // Layer Control
        var baseMaps = {{
            "Satellite + Labels (Google English)": googleHybrid,
            "Pure Satellite (Esri)": esriSatellite,
            "Street Map (Google English)": googleStreets,
            "Terrain (Google English)": googleTerrain
        }};

        L.control.layers(baseMaps).addTo(map);
        
        // Port Data
        var ports = {json.dumps(mapped_ports)};
        
        // Marker Logic
        ports.forEach(function(port) {{
            
            var iconClass = "pin-" + port.color;
            
            var customIcon = L.divIcon({{
                className: 'custom-div-icon',
                html: `<div class="marker-pin ${{iconClass}}"><i class="fa fa-${{port.icon}} marker-icon"></i></div>`,
                iconSize: [30, 42],
                iconAnchor: [15, 42],
                popupAnchor: [0, -35]
            }});

            var popupContent = `
                <div style="font-family: sans-serif; min-width: 200px;">
                    <h3 style="margin: 0 0 5px 0; border-bottom: 2px solid #ddd; padding-bottom: 5px;">${{port.name}}</h3>
                    <table style="width: 100%; border-collapse: collapse; font-size: 0.9rem;">
                        <tr><td style="color: #666;">UN/LOCODE:</td><td><strong>${{port.unlocode}}</strong></td></tr>
                        <tr><td style="color: #666;">Subdivision:</td><td>${{port.subdiv}}</td></tr>
                        <tr><td style="color: #666;">Functions:</td><td>${{port.functions}}</td></tr>
                        <tr><td style="color: #666;">Status:</td><td>${{port.status}}</td></tr>
                        <tr><td style="color: #666;">Coords:</td><td>${{port.lat}}, ${{port.lng}}</td></tr>
                    </table>
                    ${{port.remarks ? '<p style="font-size: 0.8rem; color: #888; font-style: italic;">' + port.remarks + '</p>' : ''}}
                </div>
            `;

            L.marker([port.lat, port.lng], {{icon: customIcon}})
                .bindPopup(popupContent)
                .addTo(map);
        }});
        
    </script>
</body>
</html>
    """
    
    with open(HTML_FILE, 'w', encoding='utf-8') as f:
        f.write(html_content)
        
    print(f"Map generated at {HTML_FILE}")

if __name__ == "__main__":
    generate_html_map()
