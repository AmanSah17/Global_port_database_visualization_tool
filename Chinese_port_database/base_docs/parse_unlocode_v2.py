
import re
import csv

def dms_to_decimal(coord_str):
    """
    Converts coordinate string like '2149N' or '10701E' to decimal degrees.
    """
    if not coord_str:
        return None
    
    # Latitude: 4 digits + N/S (e.g., 2149N)
    # Longitude: 5 digits + E/W (e.g., 10701E or 07540E)
    
    match = re.match(r'^(\d+)([NSEW])$', coord_str)
    if not match:
        return None
    
    digits = match.group(1)
    direction = match.group(2)
    
    # Last 2 digits are minutes
    minutes = int(digits[-2:])
    degrees = int(digits[:-2])
    
    decimal = degrees + (minutes / 60.0)
    
    if direction in ['S', 'W']:
        decimal = -decimal
        
    return round(decimal, 6)

def parse_unlocode_v2(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    records = []
    current_record = None

    # Regex patterns
    # Start of record: Optional change char, then CN, then word boundary
    start_re = re.compile(r'^\s{0,30}([+=¦#X]?)\s*(CN)\b')
    
    # Function column: 8 chars of [1-7\-B]
    function_re = re.compile(r'\s([1-7\-B]{8})\s')
    
    # Coordinates part: 4 digits+Time or 5 digits+Time
    coord_part_re = re.compile(r'\b(\d{4}[NS]|\d{5}[EW])\b')

    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue
        # Skip headers
        if "UNLOCODE (CN)" in line or "Page" in line or "Ch LOCODE" in line:
            continue
        if re.search(r'\d+ of \d+\s+\d+/\d+/\d+', line):
            continue

        start_match = start_re.match(line)

        if start_match:
            # Save previous record
            if current_record:
                records.append(current_record)
            
            current_record = {
                "Change": start_match.group(1).strip(),
                "Country": "CN",
                "LOCODE": "",
                "Name": "",
                "NameWoDiacritics": "",
                "SubDiv": "",
                "Function": "",
                "Status": "",
                "Date": "",
                "IATA": "",
                "CoordinatesRaw": "",
                "Latitude": "",
                "Longitude": "",
                "Remarks": ""
            }

            # Analysis of the line
            func_match = function_re.search(line)
            
            if func_match:
                # Standard Record
                start_func, end_func = func_match.span()
                left_part = line[:start_func]
                current_record["Function"] = func_match.group(1)
                right_part = line[end_func:]
                
                # Parse Left (Name, LOCODE, SubDiv)
                # CN match is in left_part
                cn_match = re.search(r'CN', left_part)
                if cn_match:
                    post_cn = left_part[cn_match.end():]
                    
                    # SubDiv is at the end of left_part?
                    # Usually yes, e.g., " ... Name   NameWo  NM"
                    subdiv_match = re.search(r'\s([A-Z0-9]{2,3})\s*$', post_cn)
                    if subdiv_match:
                        current_record["SubDiv"] = subdiv_match.group(1)
                        post_cn = post_cn[:subdiv_match.start()]
                    
                    # LOCODE
                    locode_match = re.search(r'^\s*([A-Z0-9]{3})\s+', post_cn)
                    if locode_match:
                        current_record["LOCODE"] = locode_match.group(1)
                        names_part = post_cn[locode_match.end():]
                    else:
                        names_part = post_cn
                    
                    # Names
                    # Split by multiple spaces
                    name_tokens = re.split(r'\s{2,}', names_part.strip())
                    if len(name_tokens) >= 2:
                        current_record["Name"] = name_tokens[0]
                        current_record["NameWoDiacritics"] = name_tokens[1]
                    elif len(name_tokens) == 1:
                        current_record["Name"] = name_tokens[0]
                        current_record["NameWoDiacritics"] = name_tokens[0]

                # Parse Right (Status, Date, IATA, Coords)
                # Extract Coords first to clean string
                c_matches = coord_part_re.findall(right_part)
                if c_matches:
                    current_record["CoordinatesRaw"] = " ".join(c_matches)
                    # Try to separate Lat and Lon
                    for c in c_matches:
                        if 'N' in c or 'S' in c:
                            current_record["Latitude"] = dms_to_decimal(c)
                        if 'E' in c or 'W' in c:
                            current_record["Longitude"] = dms_to_decimal(c)
                
                # Status (2 chars uppercase word boundary)
                # Be careful not to match IATA if Status is missing.
                # Status usually follows Function immediately.
                # Pattern: Function + Space + Status
                # Let's inspect right_part closer.
                # "   AS   1401      2149N"
                # "AS" is Status. "1401" is Date.
                
                tokens_right = right_part.split()
                # Filter out pure coords
                tokens_right_no_coords = [t for t in tokens_right if not coord_part_re.match(t)]
                
                if tokens_right_no_coords:
                    # Heuristics
                    # Token 0 is likely Status (2 chars)
                    if len(tokens_right_no_coords[0]) == 2 and tokens_right_no_coords[0].isalpha():
                        current_record["Status"] = tokens_right_no_coords[0]
                        tokens_right_no_coords.pop(0)
                        
                    # Next might be Date (4 digits)
                    if tokens_right_no_coords and len(tokens_right_no_coords[0]) == 4 and tokens_right_no_coords[0].isdigit():
                        current_record["Date"] = tokens_right_no_coords[0]
                        tokens_right_no_coords.pop(0)
                        
                    # Next might be IATA (3 chars)
                    if tokens_right_no_coords and len(tokens_right_no_coords[0]) == 3 and tokens_right_no_coords[0].isalpha():
                         current_record["IATA"] = tokens_right_no_coords[0]
            
            else:
                # Cross Reference or partial record
                # e.g. "= CN          Amoy = Xiamen Gaoqi    Amoy = Xiamen Gaoqi"
                raw = line[start_match.end():].strip()
                # If starts with LOCODE
                locode_match = re.match(r'^([A-Z0-9]{3})\s+', raw)
                if locode_match:
                    current_record["LOCODE"] = locode_match.group(1)
                    current_record["Name"] = raw[locode_match.end():].strip()
                else:
                    current_record["Name"] = raw
                current_record["NameWoDiacritics"] = current_record["Name"]
                
        else:
            # Continuation line
            if current_record:
                # Check for Coords
                c_matches = coord_part_re.findall(line)
                clean_line = line
                if c_matches:
                    current_record["CoordinatesRaw"] += " " + " ".join(c_matches)
                    for c in c_matches:
                        clean_line = clean_line.replace(c, "")
                        if 'N' in c or 'S' in c:
                            current_record["Latitude"] = dms_to_decimal(c)
                        if 'E' in c or 'W' in c:
                            current_record["Longitude"] = dms_to_decimal(c)
                
                # Check for Name continuation
                clean_line = clean_line.strip()
                if clean_line:
                    # Append to Name
                    # Usually duplicated for Name/NameWo
                    parts = re.split(r'\s{2,}', clean_line)
                    if len(parts) >= 2:
                        current_record["Name"] += " " + parts[0]
                        current_record["NameWoDiacritics"] += " " + parts[1]
                    elif len(parts) == 1:
                        current_record["Name"] += " " + parts[0]
                        # Partial heuristic
                        if current_record["NameWoDiacritics"]:
                            current_record["NameWoDiacritics"] += " " + parts[0]

    if current_record:
        records.append(current_record)

    # Post-processing: Full UNLOCODE
    for r in records:
        if r["LOCODE"]:
            r["UNLOCODE"] = f"{r['Country']}{r['LOCODE']}"
        else:
            r["UNLOCODE"] = ""

    keys = ["Change", "Country", "LOCODE", "UNLOCODE", "Name", "NameWoDiacritics", "SubDiv", "Function", "Status", "Date", "IATA", "CoordinatesRaw", "Latitude", "Longitude", "Remarks"]
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(records)

    print(f"Parsed {len(records)} records.")

if __name__ == "__main__":
    parse_unlocode_v2("UNLOCODE_CHINA.txt", "china_ports_detailed.csv")
