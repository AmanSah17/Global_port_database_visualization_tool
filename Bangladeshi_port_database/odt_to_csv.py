
import csv
import re
from odf.opendocument import load
from odf.text import P
from odf import teletype

def clean_field(text, prefix=""):
    """Removes prefix and extra whitespace."""
    if prefix and text.startswith(prefix):
        text = text[len(prefix):]
    return text.strip()

def extract_to_csv(odt_path, csv_path):
    doc = load(odt_path)
    all_paragraphs = [p for p in doc.getElementsByType(P)]
    
    # Filter for non-empty like before
    valid_paragraphs = []
    for p in all_paragraphs:
        txt = teletype.extractText(p).strip()
        if txt:
            valid_paragraphs.append(txt)
            
    print(f"Found {len(valid_paragraphs)} non-empty paragraphs.")
    
    rows = []
    
    for i in range(len(valid_paragraphs)):
        text = valid_paragraphs[i]
        
        # Anchor: Type line
        if text.lower().startswith("river port") or text.lower().startswith("seaport") or "inland port" in text.lower():
            if i > 0 and i + 4 < len(valid_paragraphs):
                # Extract raw text
                name_raw = valid_paragraphs[i-1]
                type_raw = valid_paragraphs[i]
                locode_raw = valid_paragraphs[i+1]
                coords_raw = valid_paragraphs[i+2]
                district_raw = valid_paragraphs[i+3]
                notes_raw = valid_paragraphs[i+4]
                
                # Clean fields
                row = {
                    "Port Name": name_raw,
                    "Type": type_raw,
                    "UN/LOCODE": clean_field(locode_raw, "UN/LOCODE: "),
                    "Coordinates": coords_raw,
                    "District": clean_field(district_raw, "District: "),
                    "Notes": clean_field(notes_raw, "Key Notes & Notifications: ") # Prefix might vary, just use raw for notes usually
                }
                
                # Refine specific cleanups
                # Remove "Port Name" label if it somehow got in? No, previous logic assumes raw lines are values.
                # Actually headers might be in the file at the top?
                # "13: Port Name" -> The file has headers repeated?
                # Let's Skip if Name is "Port Name"
                if "Port Name" in name_raw and len(name_raw) < 15: 
                    continue

                rows.append(row)

    # Write CSV
    if rows:
        headers = ["Port Name", "Type", "UN/LOCODE", "Coordinates", "District", "Notes"]
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)
        print(f"Successfully wrote {len(rows)} ports to {csv_path}")
    else:
        print("No ports found to write.")

def main():
    odt_path = "Bangladesh_BITWA_extracted_details_enriched.odt"
    csv_path = "Bangladesh_Port_Details.csv"
    extract_to_csv(odt_path, csv_path)

if __name__ == "__main__":
    main()
