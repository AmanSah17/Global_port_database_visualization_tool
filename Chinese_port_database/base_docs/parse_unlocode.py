
import re
import csv
import sys

def parse_unlocode(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    records = []
    current_record = None

    # Regex to identify the start of a new record
    # Looks for optional Change char, then CN, then 3-char code (or spaces), then Name...
    # Anchor on "Function" column which is very distinctive: e.g. "--3-----", "1-3--6--", "-------"
    # It constructs of 1-7, B, or - with length 8.
    
    # We will iterate lines and identify if a line contains the Function column.
    # If it does, it's a "Main Line" of a record.
    # If it doesn't, it's likely a continuation of the previous record (Name continuation or Coordinates).
    
    function_re = re.compile(r'\s([1-7\-B]{8})\s')
    
    # Header/Footer skip patterns
    skip_re = re.compile(r'(UNLOCODE \(CN\) - CHINA)|(Page \d+)|(^\s*$)')

    for line_idx, line in enumerate(lines):
        # Skip headers/footers
        if "UNLOCODE (CN) - CHINA" in line or re.search(r'\d+ of \d+\s+\d+/\d+/\d+', line):
            continue
        if not line.strip():
            continue
        if "Ch LOCODE" in line: # Header line
            continue

        # Check for Function column
        func_match = function_re.search(line)
        
        if func_match:
            # New Record Found
            if current_record:
                records.append(current_record)
            
            # Initialize new record
            current_record = {
                "Change": "",
                "Country": "CN",
                "LOCODE": "",
                "Name": "",
                "NameWoDiacritics": "",
                "SubDiv": "",
                "Function": "",
                "Status": "",
                "Date": "",
                "IATA": "",
                "Coordinates": "",
                "Remarks": ""
            }
            
            # Split line into Left (Names) and Right (Status, etc) part based on Function
            start, end = func_match.span()
            left_part = line[:start]
            function_str = func_match.group(1)
            right_part = line[end:]
            
            current_record["Function"] = function_str
            
            # Parse Left Part
            # Expected: [Indent] [Change] [CN] [LOC] [Name] [NameWo] [SubDiv]
            # But "CN" and "LOC" might be separated.
            # Let's find "CN".
            
            # Check for Change Indicator at start (optional)
            # e.g. "          = CN" or "            CN"
            # It seems "CN" is always there.
            
            cn_match = re.search(r'([+=¦#X]?)\s*(CN)', left_part)
            if cn_match:
                current_record["Change"] = cn_match.group(1).strip()
                # Text after CN is LOCODE + Names + SubDiv
                # find where CN match ends
                post_cn = left_part[cn_match.end():]
                
                # The LOCODE is usually the first 3 chars after CN (with space)
                # But sometimes it's empty (references)
                # Example: " ARS      Aershan..." -> LOCODE="ARS"
                # Example: "          Amoy..." -> LOCODE=""?
                
                # SubDiv is usually the last 2-3 chars of left_part
                # Let's strip spaces from post_cn
                # SubDiv is usually 2 chars non-space at the very end of left_part?
                # Wait, left_part includes everything up to Function. 
                # SubDiv is right before Function.
                
                # Regex for SubDiv at end of left string: \s([A-Z0-9]{2,3})\s*$
                subdiv_match = re.search(r'\s([A-Z0-9]{2,3})\s*$', post_cn)
                if subdiv_match:
                    current_record["SubDiv"] = subdiv_match.group(1)
                    # Remove SubDiv from post_cn
                    post_cn = post_cn[:subdiv_match.start()]
                
                # Now post_cn contains "   LOCODE   Name   NameWo"
                # LOCODE is usually first token.
                tokens = post_cn.strip().split()
                if not tokens:
                    pass # Empty info?
                else:
                    # Heuristic: First token is LOCODE if it is 3 chars?
                    # Or check spacing?
                    # In fixed width, LOCODE is cols 13-15 approx (0-indexed).
                    # Let's just assume first token is LOCODE if it looks like one (3 alphanumeric).
                    # But Names can be anything.
                    # Look at line 10: " ARS      Aershan"
                    # "ARS" is LOCODE.
                    # Look at line 20: "          Amoy"
                    # No LOCODE.
                    
                    # Determine if first token corresponds to LOCODE column.
                    # In the file, LOCODE is roughly indented.
                    # "CN" ends around idx 14?
                    # "LOCODE" starts around idx 16?
                    
                    # Using strict regex on the raw line might be safer if layout is reliable.
                    # Line 10: "            CN ARS      Aershan"
                    # indices: 012345678901234567890123456
                    # CN match ends at ...
                    
                    # Simple heuristic:
                    # If the first token is exactly 3 chars A-Z0-9 and followed by large space or next token?
                    # Actually, for "Amoy", the LOCODE column is empty.
                    # We can verify by checking if the first token starts "early" enough.
                    # But stripping makes us lose position.
                    
                    # Attempt: First token is LOCODE if (len==3) AND (input string has it at start).
                    first_token_match = re.search(r'^\s*([A-Z0-9]{3})\s+', post_cn)
                    if first_token_match:
                        # Capture as LOCODE
                        current_record["LOCODE"] = first_token_match.group(1)
                        # Remove from string
                        remaining = post_cn[first_token_match.end():]
                    else:
                        remaining = post_cn
                        
                    # Remaining is "Name    NameWo"
                    # They are usually separated by >= 2 spaces.
                    # Split by 2+ spaces
                    name_parts = re.split(r'\s{2,}', remaining.strip())
                    if len(name_parts) >= 2:
                        current_record["Name"] = name_parts[0]
                        current_record["NameWoDiacritics"] = name_parts[1]
                    elif len(name_parts) == 1:
                        current_record["Name"] = name_parts[0]
                        current_record["NameWoDiacritics"] = name_parts[0] # Fallback
            
            # Parse Right Part
            # Right part: "   AS   1401" or "   RL   2107      4752N"
            # Fields: Status (2-3 chars), Date (4 digits), IATA (3 chars), Coordinates, Remarks
            
            # Regex for Status, Date, IATA
            # Status: [A-Z]{2}\b ?
            # Date: \d{4}\b ?
            # IATA: [A-Z]{3}\b ? (check spacing or if it's there)
            # Coordinates: \d{4}[NS] \d{5}[EW] (might be split)
            
            # Let's just tokenize the right part lightly
            # Note: "Coordinates" can be "4752N" on this line.
            
            # Extract Coordinates from this line if present
            # Regex for coordinate part: \d{4}N|\d{4}S|\d{5}E|\d{5}W
            # Note: 3840N is 4 digits + N. 10701E is 5 digits + E.
            
            coord_matches = re.findall(r'\b(\d{4}[NS]|\d{5}[EW])\b', right_part)
            if coord_matches:
                current_record["Coordinates"] += " ".join(coord_matches)
                # Remove coords from right_part to parsing others easier?
                # Actually, Status and Date come first.
            
            # Status
            status_match = re.search(r'\b([A-Z]{2})\b', right_part)
            if status_match:
                 # Be careful not to match IATA code as Status if Status is missing?
                 # Status is usually first.
                 # Function column is immediately followed by Status (with spaces).
                 # Check partial string right after function.
                 current_record["Status"] = status_match.group(1)
            
            # Date
            date_match = re.search(r'\b(\d{4})\b', right_part)
            if date_match and "N" not in date_match.group(0): # Avoid coordinate confusion if any
                current_record["Date"] = date_match.group(1)
            
            # IATA
            # Usually 3 letters. Hard to distinguish from Status if Status is missing.
            # But Status is usually "AS", "RL", "RQ", "AA", "QA", "QQ".
            # IATA is usually 3 letters.
            
        else:
            # Continuation Line
            if current_record:
                # Check for Coordinates
                coord_matches = re.findall(r'\b(\d{4}[NS]|\d{5}[EW])\b', line)
                if coord_matches:
                    if current_record["Coordinates"]:
                         current_record["Coordinates"] += " " + " ".join(coord_matches)
                    else:
                         current_record["Coordinates"] = " ".join(coord_matches)
                
                # Check for Name continuation
                # If line is indented and has text that isn't coordinate?
                # "                    International Apt      International Apt"
                # This is common.
                # If we strip coords, remaining text might be name part.
                
                clean_line = line
                for c in coord_matches:
                    clean_line = clean_line.replace(c, "")
                
                clean_line = clean_line.strip()
                if clean_line:
                    # Append to Name / NameWoDiacritics?
                    # It's hard to know which column it belongs to without position.
                    # Usually "Name" and "NameWo" repeat the same text if duplicated.
                    # "International Apt" appears twice.
                    # Let's assume it appends to both or we just grab the first chunk as Name append.
                    
                    # Split by large space?
                    parts = re.split(r'\s{2,}', clean_line)
                    if len(parts) >= 2:
                        current_record["Name"] += " " + parts[0]
                        current_record["NameWoDiacritics"] += " " + parts[1]
                    elif len(parts) == 1:
                         # Append to Name only? Or both?
                         current_record["Name"] += " " + parts[0]
                         # Assume NameWo is same if columns look merged?
                         # Often valid.
                         current_record["NameWoDiacritics"] += " " + parts[0]

    if current_record:
        records.append(current_record)

    # Write CSV
    headers = ["Change", "Country", "LOCODE", "Name", "NameWoDiacritics", "SubDiv", "Function", "Status", "Date", "IATA", "Coordinates", "Remarks"]
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(records)

    print(f"Extracted {len(records)} records to {output_file}")

if __name__ == "__main__":
    parse_unlocode("UNLOCODE_CHINA.txt", "unlocode_china.csv")
