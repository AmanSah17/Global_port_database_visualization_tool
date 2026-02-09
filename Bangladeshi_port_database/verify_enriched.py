
from odf.opendocument import load
from odf.text import P
from odf import teletype

def verify(odt_path):
    doc = load(odt_path)
    count = 0
    for p in doc.getElementsByType(P):
        text = teletype.extractText(p).strip()
        if "UN/LOCODE:" in text:
            print(text)
            count += 1
            if count > 20: break

if __name__ == "__main__":
    verify("Bangladesh_BITWA_extracted_details_enriched.odt")
