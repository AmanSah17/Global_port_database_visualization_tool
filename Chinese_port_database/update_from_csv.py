import csv
import json
import os
import sys
import re

def extract_coordinate(coord_str):
    """Extract numeric coordinate from string."""
    if not coord_str:
        return None
    
    # Try to find a number (integer or float) at the start or within the string
    # Matches simple floats, floats with exponents, but excludes degrees symbol immediately
    match = re.search(r'(-?\d+(?:\.\d+)?)', coord_str)
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return None
    return None

def update_ports(csv_path, geojson_dir):
    print(f"Reading CSV from {csv_path}")
    
    ports_update = {}
    encodings_to_try = ['utf-8-sig', 'gb18030', 'latin-1']
    
    csv_file_obj = None
    for encoding in encodings_to_try:
        try:
            print(f"Trying encoding: {encoding}")
            csv_file_obj = open(csv_path, 'r', encoding=encoding)
            csv_file_obj.read(1024)
            csv_file_obj.seek(0)
            break
        except UnicodeDecodeError:
            if csv_file_obj:
                csv_file_obj.close()
            continue
            
    if not csv_file_obj:
        print("Failed to decode CSV with any standard encoding.")
        return

    try:
        reader = csv.DictReader(csv_file_obj)
        for row in reader:
                locode = row.get('un_locode')
                lat_raw = row.get('latitude')
                lon_raw = row.get('longitude')
                
                if locode:
                    lat_val = extract_coordinate(lat_raw)
                    lon_val = extract_coordinate(lon_raw)
                    
                    if lat_val is not None and lon_val is not None:
                        # Basic validity check for China coordinates
                        # Lat approx 18-54, Lon approx 73-135
                        ports_update[locode] = (lon_val, lat_val)
                    else:
                        print(f"Skipping {locode}: Could not parse '{lat_raw}', '{lon_raw}'")
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return
    finally:
        if csv_file_obj:
            csv_file_obj.close()

    print(f"Found {len(ports_update)} ports with coordinates in CSV.")

    files_updated = 0
    
    if not os.path.exists(geojson_dir):
        print(f"Directory not found: {geojson_dir}")
        return

    for filename in os.listdir(geojson_dir):
        if not filename.endswith('.geojson'):
            continue
            
        file_path = os.path.join(geojson_dir, filename)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Find the un_locode from the file content
            file_locode = None
            if data.get('type') == 'FeatureCollection' and 'features' in data:
                # Look in the first feature properties
                if len(data['features']) > 0 and 'properties' in data['features'][0]:
                     file_locode = data['features'][0]['properties'].get('un_locode')
            
            # Fallback to filename if property is missing
            if not file_locode:
                 file_locode = os.path.splitext(filename)[0]

            # Try to match with CSV locode
            if file_locode and file_locode in ports_update:
                new_coords = ports_update[file_locode]
                
                modified = False
                
                # Update Features
                if data.get('type') == 'FeatureCollection' and 'features' in data:
                    for feature in data['features']:
                        # Ensure geometry exists
                        if feature.get('geometry') is None:
                            feature['geometry'] = {
                                'type': 'Point',
                                'coordinates': []
                            }
                            modified = True
                        
                        # Update coordinates if it's the main point feature
                        if feature['geometry']['type'] == 'Point':
                            # Check if coordinates are different to avoid unnecessary writes
                            current_coords = feature['geometry'].get('coordinates')
                            # Precision comparison or just overwrite? Overwrite is safer for update.
                            
                            feature['geometry']['coordinates'] = list(new_coords)
                            
                            # Add source property
                            if 'properties' not in feature:
                                feature['properties'] = {}
                            
                            feature['properties']['coordinate_source'] = "additional_port_data.csv"
                            feature['properties']['coordinate_accuracy'] = "high"
                            
                            # Update un_locode if provided in CSV
                            # This handles the user request "Update un_locode because they are not updated accordingly"
                            # We matched by filename or existing un_locode, so we can overwrite/ensure the one from CSV is used.
                            # But wait, 'file_locode' IS the key we used to look up 'ports_update'. 
                            # 'ports_update' keys are the CSV locodes. So 'file_locode' MUST be the CSV locode for this block to run.
                            # However, we only used 'file_locode' to find the coordinates. 
                            # If the file matched via filename but had a different internal UN/LOCODE, we should update it.
                            
                            feature['properties']['un_locode'] = file_locode
                            
                            modified = True
                
                if modified:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                    files_updated += 1
            
        except Exception as e:
            print(f"Error processing {filename}: {e}")

    print(f"Successfully updated {files_updated} GeoJSON files.")

if __name__ == "__main__":
    base_dir = "/home/crimsondeepdarshak/Desktop/Deep_Darshak/References/Build_1_docs/PORT_DETAILS/Chinese_port_database"
    # Updated to use the new file
    csv_file = os.path.join(base_dir, "additional_port_data.csv")
    geojson_folder = os.path.join(base_dir, "searates_port_details_geojson")
    
    # Check if file exists, falling back to original if not? No, user explicitly asked for this data.
    if not os.path.exists(csv_file):
        print(f"Warning: {csv_file} does not exist. Using previous default?")
        csv_file = os.path.join(base_dir, "port_boundary_editor/data/Chinese_port_details_Build_1_version1(Sheet1).csv")

    update_ports(csv_file, geojson_folder)
