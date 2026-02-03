
import json
import requests
from bs4 import BeautifulSoup
import os
import time

INPUT_FILE = 'web_scraping_chinese_ports/china_ports_searates.json'
OUTPUT_DIR = 'searates_port_details'

def parse_dms(dms_str):
    """
    Parses string like "30º 30' 41'' N, 117º 3' 12'' E" to decimal.
    """
    # Simply return the string for now, parsing DMS is complex without regex
    return dms_str.strip()

def scrape_port(port_entry):
    url = port_entry.get('url')
    name = port_entry.get('port_name')
    print(f"Scraping {name}: {url}")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    data = port_entry.copy()
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 1. Extract UN/LOCODE
        # Look for the span containing 5 uppercase chars or labeled "UN/LOCODE"
        # From test: <span class='incoterms-block__text'>CNAQG</span>
        # We can look for the text pattern.
        # Logic: Find 'incoterms-block__text' spans and check if they look like a LOCODE (5 chars, usually starting with CN)
        locode = None
        spans = soup.find_all('span', class_='incoterms-block__text')
        for s in spans:
            text = s.text.strip()
            if len(text) == 5 and text.isupper() and text.startswith('CN'):
                locode = text
                break
        
        if locode:
            data['unlocode'] = locode
            
        # 2. Extract Coordinates
        # Look for "坐标" or "Coordinates"
        coords_raw = None
        coord_label = soup.find(string=lambda t: t and ("坐标" in t or "Coordinates" in t))
        if coord_label:
            # Parent is usually <p class="incoterms-block__item">
            parent = coord_label.parent.parent # The label is in a span, so parent is span, parent.parent is p?
            # Wait, test output said:
            # Label Parent: <span class='incoterms-block__text ...'>
            # Wrapper: <p class='incoterms-block__item'>
            # So coord_label.parent IS the span. Wrapper is coord_label.parent.parent.
            wrapper = coord_label.parent.parent
            if wrapper.name == 'p':
                # content is wrapper text minus label text
                full_text = wrapper.get_text(" ", strip=True) 
                # e.g. "坐标 30º ..."
                coords_raw = full_text.replace("坐标", "").replace("Coordinates", "").strip()
        
        if coords_raw:
            data['coordinates_raw'] = coords_raw
            
        # 3. Extract Description?
        # Maybe title
        h1 = soup.find('h1')
        if h1:
            data['title'] = h1.text.strip()
            
        data['status'] = 'success'
        
    except Exception as e:
        print(f"Failed to scrape {name}: {e}")
        data['status'] = 'error'
        data['error_message'] = str(e)
        
    return data

def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    with open(INPUT_FILE, 'r') as f:
        ports = json.load(f)
        
    # Process first 5 ports
    target_ports = ports[:5]
    
    for i, port in enumerate(target_ports):
        result = scrape_port(port)
        
        # Save to file
        safe_name = port['port_name'].replace(" ", "_").replace("'", "").lower()
        filename = f"{OUTPUT_DIR}/{safe_name}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
            
        print(f"Saved {filename}")
        time.sleep(2) # Be polite

if __name__ == "__main__":
    main()
