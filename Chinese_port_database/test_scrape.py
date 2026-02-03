
import requests
from bs4 import BeautifulSoup

def test_scrape_english():
    # Switch to /en/ for Bao'an
    url = "https://www.searates.com/en/port/baoan_cn"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept-Language': 'en-US,en;q=0.9'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        print(f"URL: {url} | Status: {response.status_code}")
        soup = BeautifulSoup(response.text, 'html.parser')

        # 1. Look for "Decimal" key
        decimal_node = soup.find(string=lambda t: t and "Decimal" in t)
        if decimal_node:
            print(f"FOUND 'Decimal': {decimal_node}")
            wrapper = decimal_node.parent.parent
            print(f"Wrapper Text: {wrapper.get_text(separator='|', strip=True)}")
        else:
            print("'Decimal' not found in English page.")

        # 2. Look for "General Information"
        gen_info = soup.find(string=lambda t: t and "General Information" in t)
        if gen_info:
            print(f"FOUND 'General Information'")
            
        # 3. Look for "Piloting services" (from Baimajing or others)
        # Use Baimajing English URL for services check
        url2 = "https://www.searates.com/en/port/baimajing_cn"
        resp2 = requests.get(url2, headers=headers, timeout=30)
        soup2 = BeautifulSoup(resp2.text, 'html.parser')
        
        pilot_node = soup2.find(string=lambda t: t and "Piloting services" in t)
        if pilot_node:
             print(f"\nFOUND 'Piloting services' in Baimajing")
             # Try to find the list items
             # It's likely a column layout
             col = pilot_node.parent.parent
             print(f"Column content sample: {col.get_text(separator='|', strip=True)[:200]}")
        else:
             print("\n'Piloting services' not found in Baimajing (English).")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_scrape_english()
