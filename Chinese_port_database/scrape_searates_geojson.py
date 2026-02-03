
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
LOG_FILE = 'scraping_log_detailed.txt'

def load_locode_map():
    """Loads Name -> UNLOCODE mapping from CSV."""
    mapping = {}
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = row.get('Name')
                locode = row.get('UNLOCODE')
                if name and locode:
                    key = name.strip().lower()
                    mapping[key] = locode.strip()
    return mapping

def to_en_url(url):
    return url.replace('/cn/', '/en/')

def clean_key(text):
    return re.sub(r'[^a-z0-9]', '_', text.lower()).strip('_')

def extract_field(soup, field_name, log_f):
    """Extract a single field from General Information section."""
    node = soup.find(string=lambda t: t and field_name == t)
    if node:
        try:
            row_text = node.parent.parent.get_text(" ", strip=True)
            val = row_text.replace(field_name, "").strip()
            if val and val != "-":
                log_f.write(f"  ✓ {field_name}: Found\n")
                return val
            else:
                log_f.write(f"  ○ {field_name}: Empty or '-'\n")
                return None
        except Exception as e:
            log_f.write(f"  ✗ {field_name}: Parse error - {e}\n")
            return None
    else:
        log_f.write(f"  ✗ {field_name}: Not found\n")
        return None

def extract_service_section(soup, section_name, log_f):
    """Extract items from a service section."""
    header = soup.find(string=lambda t: t and section_name in t)
    if header:
        try:
            container = header.parent.parent
            full_text = container.get_text("\n", strip=True)
            lines = [l.strip() for l in full_text.split('\n') if section_name not in l and l.strip()]
            if lines:
                log_f.write(f"  ✓ {section_name}: Found {len(lines)} items\n")
                return lines
            else:
                log_f.write(f"  ○ {section_name}: Header found but no items\n")
                return None
        except Exception as e:
            log_f.write(f"  ✗ {section_name}: Parse error - {e}\n")
            return None
    else:
        log_f.write(f"  ✗ {section_name}: Not found\n")
        return None

def scrape_port_to_geojson(port_entry, locode_map, log_f, feature_id):
    url_cn = port_entry.get('url')
    url_en = to_en_url(url_cn)
    name = port_entry.get('port_name')
    
    print(f"Scraping {name}")
    log_f.write(f"\n{'='*60}\n")
    log_f.write(f"PORT: {name}\n")
    log_f.write(f"URL: {url_en}\n")
    log_f.write(f"{'='*60}\n")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept-Language': 'en-US,en;q=0.9'
    }
    
    # Initialize all properties
    properties = {
        "name": name,
        "url": url_en,
        "features": None,
        "address": None,
        "telephone": None,
        "fax": None,
        "e_mail": None,
        "un_locode": None,
        "website": None,
        "terminal": None
    }
    
    geometry = None
    features_dict = {}

    try:
        log_f.write("\n[HTTP REQUEST]\n")
        response = requests.get(url_en, headers=headers, timeout=15)
        log_f.write(f"Status Code: {response.status_code}\n")
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 1. COORDINATES
            log_f.write("\n[COORDINATES]\n")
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
                    log_f.write(f"  ✓ Coordinates: [{lon}, {lat}]\n")
                except Exception as e:
                    log_f.write(f"  ✗ Coordinates: Parse error - {e}\n")
            else:
                log_f.write(f"  ✗ Coordinates: 'Decimal' label not found\n")
            
            # 2. GENERAL INFORMATION
            log_f.write("\n[GENERAL INFORMATION]\n")
            properties["address"] = extract_field(soup, "Address", log_f)
            properties["telephone"] = extract_field(soup, "Telephone", log_f)
            properties["fax"] = extract_field(soup, "Fax", log_f)
            properties["e_mail"] = extract_field(soup, "E-mail", log_f)
            properties["website"] = extract_field(soup, "Website", log_f)
            properties["terminal"] = extract_field(soup, "Terminal", log_f)
            
            extracted_locode = extract_field(soup, "UN/LOCODE", log_f)
            if extracted_locode:
                properties["un_locode"] = extracted_locode
            
            # 3. FEATURES/SERVICES
            log_f.write("\n[FEATURES & SERVICES]\n")
            service_sections = [
                "Piloting services",
                "Supplies", 
                "Lifts and cranes",
                "Loading and unloading",
                "Port services",
                "Repair",
                "Communication"
            ]
            
            for section in service_sections:
                items = extract_service_section(soup, section, log_f)
                if items:
                    features_dict[clean_key(section)] = items
            
            # Convert features dict to JSON string
            if features_dict:
                properties["features"] = json.dumps(features_dict)
            
        else:
            log_f.write(f"  ✗ HTTP Error: {response.status_code}\n")

    except requests.exceptions.Timeout:
        log_f.write(f"  ✗ REQUEST TIMEOUT\n")
    except Exception as e:
        log_f.write(f"  ✗ CRITICAL ERROR: {e}\n")
    
    # Fallback LOCODE lookup
    if not properties["un_locode"]:
        lookup_key = name.strip().lower()
        if lookup_key in locode_map:
            properties["un_locode"] = locode_map[lookup_key]
            log_f.write(f"\n[LOCODE LOOKUP]\n  ✓ Resolved from CSV: {properties['un_locode']}\n")
    
    # Create Feature
    feature = {
        "type": "Feature",
        "geometry": geometry,
        "properties": properties,
        "id": feature_id
    }
    
    # Wrap in FeatureCollection
    feature_collection = {
        "type": "FeatureCollection",
        "features": [feature]
    }
    
    log_f.write(f"\n[SUMMARY]\n")
    log_f.write(f"  Geometry: {'✓ Present' if geometry else '✗ Missing'}\n")
    log_f.write(f"  UN/LOCODE: {properties['un_locode'] or '✗ Missing'}\n")
    log_f.write(f"  Features: {len(features_dict)} sections extracted\n")
    
    return feature_collection

def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
    
    # Clear existing geojson files
    for f in os.listdir(OUTPUT_DIR):
        if f.endswith('.geojson'):
            os.remove(os.path.join(OUTPUT_DIR, f))
    
    locode_map = load_locode_map()
    print(f"Loaded {len(locode_map)} LOCODE mappings from CSV")
    
    with open(INPUT_FILE, 'r') as f:
        ports = json.load(f)
    
    print(f"Starting scrape for {len(ports)} ports...")
    
    with open(LOG_FILE, 'w', encoding='utf-8') as log_f:
        log_f.write("CHINESE PORTS SCRAPING LOG\n")
        log_f.write(f"Total Ports: {len(ports)}\n")
        log_f.write(f"{'='*60}\n")
        
        for i, port in enumerate(ports):
            name = port.get('port_name')
            
            # Determine feature ID
            lookup_key = name.strip().lower()
            if lookup_key in locode_map:
                feature_id = locode_map[lookup_key]
            else:
                feature_id = clean_key(name)
            
            feature_collection = scrape_port_to_geojson(port, locode_map, log_f, i)
            
            # Save with LOCODE filename
            filename = f"{OUTPUT_DIR}/{feature_id}.geojson"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(feature_collection, f, indent=2, ensure_ascii=False)
            
            if (i + 1) % 10 == 0:
                print(f"Processed {i+1}/{len(ports)}...")
            
            time.sleep(0.5)
    
    print(f"\n✓ Scraping complete! Check {LOG_FILE} for details.")

if __name__ == "__main__":
    main()
