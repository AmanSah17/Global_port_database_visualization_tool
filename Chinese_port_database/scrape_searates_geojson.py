
import json
import requests
from bs4 import BeautifulSoup
import os
import time
import csv
import re

INPUT_FILE = 'web_scraping_chinese_ports/china_ports_searates.json'
CSV_FILE = 'base_docs/china_ports_detailed.csv'
OUTPUT_DIR = 'searates_port_details_geojson'
LOG_FILE = 'scraping_log.txt'

def load_locode_map():
    """
    Loads Name -> UNLOCODE mapping from CSV.
    """
    mapping = {}
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = row.get('Name')
                locode = row.get('UNLOCODE')
                if name and locode:
                    # Normalize name for lookup
                    key = name.strip().lower()
                    mapping[key] = locode.strip()
    else:
        print(f"WARNING: CSV file {CSV_FILE} not found. UN/LOCODE lookup will be limited to scraping.")
    return mapping

def to_en_url(url):
    return url.replace('/cn/', '/en/')

def clean_key(text):
    return re.sub(r'[^a-z0-9]', '_', text.lower()).strip('_')

def scrape_port_to_geojson(port_entry, locode_map, log_f):
    url_cn = port_entry.get('url')
    url_en = to_en_url(url_cn)
    name = port_entry.get('port_name')
    
    print(f"Scraping {name}")
    log_f.write(f"\n--- Processing {name} ({url_en}) ---\n")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept-Language': 'en-US,en;q=0.9'
    }
    
    geometry = None
    properties = {
        "name": name,
        "url": url_en,
        "features": {}
    }
    
    extracted_locode = None

    try:
        response = requests.get(url_en, headers=headers, timeout=10) # 10s timeout
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 1. Decimal Coordinates
            decimal_node = soup.find(string=lambda t: t and "Decimal" in t)
            if decimal_node:
                try:
                    row_text = decimal_node.parent.parent.get_text(" ", strip=True)
                    val_text = row_text.replace("Decimal", "").strip()
                    parts = val_text.split(',')
                    lat = float(parts[0].strip())
                    lon = float(parts[1].strip())
                    geometry = {
                        "type": "Point",
                        "coordinates": [lon, lat]
                    }
                    log_f.write(f"SUCCESS: Coords {lat}, {lon}\n")
                except:
                    log_f.write("ERROR: Parsing coords failed\n")
            
            # 2. General Info
            keys = ["Address", "Telephone", "Fax", "E-mail", "UN/LOCODE", "Website", "Terminal"]
            for key in keys:
                node = soup.find(string=lambda t: t and key == t)
                if node:
                    row_text = node.parent.parent.get_text(" ", strip=True)
                    val = row_text.replace(key, "").strip()
                    if val and val != "-":
                        prop_key = key.lower().replace("/", "_")
                        properties[prop_key] = val
                        if key == "UN/LOCODE":
                            extracted_locode = val
            
            # 3. Features
            service_sections = [
                "Piloting services", "Supplies", "Lifts and cranes", "Loading and unloading", 
                "Port services", "Repair", "Communication"
            ]
            for section in service_sections:
                header = soup.find(string=lambda t: t and section in t)
                if header:
                    container = header.parent.parent
                    full_text = container.get_text("\n", strip=True)
                    lines = [l.strip() for l in full_text.split('\n') if section not in l and l.strip()]
                    if lines:
                        properties["features"][clean_key(section)] = lines
                        
        else:
            log_f.write(f"HTTP ERROR: {response.status_code}\n")

    except Exception as e:
        log_f.write(f"EXCEPTION: {e}\n")
        
    # Determine Final LOCODE
    final_locode = extracted_locode
    if not final_locode:
        # Try lookup
        lookup_key = name.strip().lower()
        if lookup_key in locode_map:
            final_locode = locode_map[lookup_key]
            properties['un_locode'] = final_locode # Backfill property
            log_f.write(f"INFO: Resolved LOCODE from CSV: {final_locode}\n")
        else:
            log_f.write("WARN: LOCODE not found in Page or CSV.\n")
            
    # Add ID
    if final_locode:
        feature_id = final_locode
    else:
        feature_id = clean_key(name)
        
    feature = {
        "type": "Feature",
        "id": feature_id,
        "geometry": geometry,
        "properties": properties
    }
    
    return feature, feature_id

def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    locode_map = load_locode_map()
        
    with open(INPUT_FILE, 'r') as f:
        ports = json.load(f)
        
    # Scale: Process ALL ports
    target_ports = ports
    print(f"Starting scrape for {len(target_ports)} ports...")
    
    with open(LOG_FILE, 'a', encoding='utf-8') as log_f: # Append mode
        log_f.write("\n\n--- Starting Full Scale Scrape ---\n")
        
        for i, port in enumerate(target_ports):
            feature, feature_id = scrape_port_to_geojson(port, locode_map, log_f)
            
            # Filename: ID.geojson (e.g., CNAQG.geojson)
            filename = f"{OUTPUT_DIR}/{feature_id}.geojson"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(feature, f, indent=2, ensure_ascii=False)
                
            if i % 10 == 0:
                print(f"Processed {i+1}/{len(target_ports)}...")
            
            # Modest sleep to avoid rate limits
            time.sleep(0.5)

if __name__ == "__main__":
    main()
