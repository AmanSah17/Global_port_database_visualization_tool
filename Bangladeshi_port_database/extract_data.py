
from pypdf import PdfReader
from odf.opendocument import load
from odf.text import P

def debug_pdf_extraction(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    # Extract first 3 pages to see structure
    for i in range(min(3, len(reader.pages))):
        text += f"--- Page {i+1} ---\n"
        text += reader.pages[i].extract_text() + "\n"
    return text

def debug_odt_structure(odt_path):
    doc = load(odt_path)
    content = []
    current_port = []
    
    # Try to identify port blocks. 
    # From previous output: "13: Port Name", "14: Type", "15: UN/LOCODE"
    # This suggests a table or a repeated list structure.
    
    for element in doc.getElementsByType(P):
        text = str(element).strip()
        if text:
            content.append(text)
            
    return content

def main():
    pdf_path = "UNLOCODE (BD) - BANGLADESH.pdf"
    odt_path = "Bangladesh_BITWA_extracted_details.odt"

    print("=== PDF RAW TEXT PREVIEW ===")
    pdf_debug = debug_pdf_extraction(pdf_path)
    print(pdf_debug)
    
    print("\n=== ODT STRUCTURE PREVIEW ===")
    odt_content = debug_odt_structure(odt_path)
    # Print a chunk that likely contains port details
    start_index = 0
    for i, line in enumerate(odt_content):
        if "Port Name" in line:
            start_index = i
            break
            
    print(f"Found 'Port Name' at index {start_index}")
    for i in range(start_index, min(start_index + 50, len(odt_content))):
        print(f"{i}: {odt_content[i]}")

if __name__ == "__main__":
    main()
