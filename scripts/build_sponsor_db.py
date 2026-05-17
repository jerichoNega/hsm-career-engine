import pandas as pd
import json
import os

def build_sponsor_db():
    xlsx_path = 'hsm-job-hunter/data/sponsors.xlsx'
    json_path = 'hsm-job-hunter/data/sponsors.json'
    
    if not os.path.exists(xlsx_path):
        print(f"Error: {xlsx_path} not found.")
        return

    print(f"Processing {xlsx_path}...")
    df = pd.read_excel(xlsx_path)
    
    # KMatch Excel has 'Organisation' and 'KVK number'
    # Official IND PDF usually has 'Organisation' and 'Town' or 'KvK'
    
    sponsors_db = {
        "metadata": {
            "source": "KMatch (IND Public Register)",
            "last_updated": "2025-04-03", # Based on filename
            "count": len(df)
        },
        "companies": {}
    }
    
    def clean_legal_name(name):
        n = name.lower().strip()
        suffixes = [" b.v.", " b.v", " bv", " n.v.", " n.v", " nv", " holding", " group", " b. v."]
        for s in suffixes:
            if n.endswith(s):
                n = n.rsplit(s, 1)[0].strip()
        # Remove common punctuation
        n = n.replace('"', '').replace("'", '').replace(',', '').strip()
        return n

    for _, row in df.iterrows():
        name = str(row['Organisation']).strip()
        kvk = str(row['KVK number']).strip() if 'KVK number' in row else "N/A"
        
        full_name_lower = name.lower().strip()
        short_name = clean_legal_name(name)
        
        # Store both full name and short name for matching
        entry = {
            "name": name,
            "kvk": kvk
        }
        sponsors_db["companies"][full_name_lower] = entry
        if short_name != full_name_lower:
            sponsors_db["companies"][short_name] = entry
    
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(sponsors_db, f, ensure_ascii=False, indent=2)
    
    print(f"Sponsor database created with {len(df)} companies.")

if __name__ == "__main__":
    build_sponsor_db()
