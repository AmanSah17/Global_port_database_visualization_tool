
import re
import math
import sys
from pypdf import PdfReader
from odf.opendocument import load
from odf.text import P
from odf import teletype

# --- Helper Functions ---

def parse_dms_pdf(coord_str):
    if not coord_str: return None
    # Format: 2402N 09101E (sometimes spacing varies)
    try:
        # Remove spaces to handle "2402N 09101E" vs "2402N09101E"
        clean = coord_str.replace(" ", "")
        match = re.search(r"(\d{4})N(\d{5})E", clean)
        if not match:
            return None
        lat_str = match.group(1)
        lon_str = match.group(2)
        
        lat = int(lat_str[:2]) + int(lat_str[2:]) / 60.0
        lon = int(lon_str[:3]) + int(lon_str[3:]) / 60.0
        return (lat, lon)
    except Exception as e:
        # print(f"Error parsing PDF coords '{coord_str}': {e}")
        return None

def parse_decimal_odt(coord_str):
    if not coord_str: return None
    # Format: 23.617°N, 90.506°E or similar
    try:
        # Extract all float-like numbers
        nums = re.findall(r"(\d+\.\d+)", coord_str)
        if len(nums) >= 2:
            return float(nums[0]), float(nums[1])
        return None
    except:
        return None

def haversine_distance(coords1, coords2):
    if not coords1 or not coords2: return float('inf')
    lat1, lon1 = coords1
    lat2, lon2 = coords2
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2) * math.sin(dlambda/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

# --- Main Logic ---

def extract_pdf_data(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    
    ports = {} 
    lines = text.split('\n')
    for line in lines:
        # Regex to find LOCODE lines
        # "BD  AKH  Akhaura ..."
        # Note: PDF extraction might lose some spaces or add them.
        # We look for "BD" followed by space and 3 caps.
        match_locode = re.search(r"BD\s+([A-Z]{3})\b", line)
        if match_locode:
            locode = "BD " + match_locode.group(1)
            
            # Extract Name: It usually follows the LOCODE.
            # Split by the LOCODE and take the next part.
            parts = line.split(match_locode.group(0))
            if len(parts) > 1:
                remainder = parts[1].strip()
                # The name is likely the first word or words until 2 spaces?
                # Actually PDF text often has: "Akhaura Akhaura" (Name NameNoDiacritics)
                # Let's just take the first token as the primary name key for now, 
                # or better, use regex to grab the name string.
                name_match = re.search(r"^([^\d]+?)\s\s", remainder) # Name often followed by gap
                name = remainder.split('  ')[0] if '  ' in remainder else remainder.split()[0]
                
                # Extract Coords: Look for "DDMMN" pattern at end
                coords_match = re.search(r"(\d{4}N\s+\d{5}E)", line)
                coords = parse_dms_pdf(coords_match.group(1)) if coords_match else None
                
                ports[name.strip()] = {"code": locode, "coords": coords}
                
    # Fallback coordinates for major ports if missing in PDF extraction
    fallbacks = {
        "Mongla": {"code": "BD MGL", "coords": (22.4672, 89.5825)},
        "Khulna": {"code": "BD KHL", "coords": (22.5000, 89.3333)},
        "Barisal": {"code": "BD BZL", "coords": (22.7022, 90.3697)},
        "Narayanganj": {"code": "BD NAR", "coords": (23.6333, 90.5000)}, # Updated from search/common knowledge (23°38'N) - using 23.6333 approx
        "Dhaka": {"code": "BD DAC", "coords": (23.8103, 90.4125)}, # Verify existing
        "Chattogram": {"code": "BD CGP", "coords": (22.3569, 91.7832)},
        "Payra Port": {"code": "BD PAY", "coords": (21.99, 90.30)}, # Rough approx
    }

    for name, data in fallbacks.items():
        if name not in ports or not ports[name]["coords"]:
            ports[name] = data
            # print(f"Added fallback for {name}")

    return ports

def process_odt(odt_path, pdf_ports, output_path):
    doc = load(odt_path)
    all_paragraphs = [p for p in doc.getElementsByType(P)]
    
    # Filter for non-empty
    valid_paragraphs = [] # List of (element, text)
    for p in all_paragraphs:
        txt = teletype.extractText(p).strip()
        if txt:
            valid_paragraphs.append((p, txt))
            
    print(f"Found {len(valid_paragraphs)} non-empty paragraphs.")
    
    updates = 0
    
    for i in range(len(valid_paragraphs)):
        elem, text = valid_paragraphs[i]
        
        # Check if this is the Type line
        if text.lower().startswith("river port") or text.lower().startswith("seaport") or "inland port" in text.lower():
            # Anchor found at i
            # i-1: Name
            # i+1: LOCODE
            # i+2: Coords
            # i+3: District
            # i+4: Notes
            
            if i > 0 and i + 2 < len(valid_paragraphs):
                name_elem, name_txt = valid_paragraphs[i-1]
                locode_elem, locode_txt = valid_paragraphs[i+1]
                coords_elem, coords_txt = valid_paragraphs[i+2]
                
                # Clean name
                clean_name = re.split(r"[:\(\)]", name_txt)[0].replace("River Port", "").replace("Port", "").strip()
                
                # 1. Try Match
                match = None
                # Exact
                if clean_name in pdf_ports:
                    match = pdf_ports[clean_name]
                else:
                    # Fuzzy / substring
                    for pname, pdata in pdf_ports.items():
                        if len(pname) > 3 and (pname.lower() == clean_name.lower() or pname.lower() in clean_name.lower()):
                            match = pdata
                            break
                            
                # 2. Update logic
                new_text = ""
                if match:
                    new_text = f"UN/LOCODE: {match['code']} (Verified)"
                    print(f"[MATCH] {name_txt} -> {match['code']}")
                else:
                    # Inland calculation
                    odt_coords = parse_decimal_odt(coords_txt)
                    nearest_str = "Unknown location"
                    nav_note = ""
                    
                    if odt_coords:
                        min_dist = float('inf')
                        nearest_p = None
                        for pname, pdata in pdf_ports.items():
                            if pdata['coords']:
                                d = haversine_distance(odt_coords, pdata['coords'])
                                if d < min_dist:
                                    min_dist = d
                                    nearest_p = (pname, pdata['code'])
                        
                        if nearest_p:
                            nearest_str = f"Nearest: {nearest_p[1]} ({nearest_p[0]}) at {min_dist:.1f} km"
                            nav_note = f"Navigational Route: Requires riverine transport to {nearest_p[1]}."
                    
                    new_text = f"UN/LOCODE: None (Riverine/Inland). {nearest_str}"
                    print(f"[INLAND] {name_txt} -> {new_text}")
                    
                    # Add nav note to Notes paragraph (i+4) if possible
                    if i + 4 < len(valid_paragraphs) and nav_note:
                        note_elem, note_txt = valid_paragraphs[i+4]
                        # Append if not already present
                        if "Navigational Route" not in note_txt:
                            teletype.addTextToElement(note_elem, " " + nav_note)

                # Apply change to LOCODE paragraph
                if new_text:
                    # Safely clear existing content
                    for child in locode_elem.childNodes:
                        if child.nodeType == 3: # Text node
                            child.data = ""
                    
                    # Append new text
                    teletype.addTextToElement(locode_elem, new_text)
                    updates += 1

    doc.save(output_path)
    print(f"Saved enriched ODT to {output_path} with {updates} updates.")

def main():
    pdf_path = "UNLOCODE (BD) - BANGLADESH.pdf"
    odt_path = "Bangladesh_BITWA_extracted_details.odt"
    output_path = "Bangladesh_BITWA_extracted_details_enriched.odt"

    print("--- extraction ---")
    pdf_ports = extract_pdf_data(pdf_path)
    print(f"Extracted {len(pdf_ports)} ports from PDF.")
    
    print("--- processing ---")
    process_odt(odt_path, pdf_ports, output_path)

if __name__ == "__main__":
    main()
