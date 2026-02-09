#!/usr/bin/env python3
"""
Script to clean Bangladesh Port Details CSV file.
Extracts numerical coordinates, cleans UN/LOCODE values, and adds source URL column.
"""

import pandas as pd
import re
import numpy as np

def extract_coordinates(coord_str):
    """
    Extract latitude and longitude from coordinate string.
    Examples:
    - "23.617°N, 90.506°E wikipedia​" -> (23.617, 90.506)
    - "23.6500°N, 90.4500°E (port wharfs...)" -> (23.6500, 90.4500)
    """
    if pd.isna(coord_str):
        return None, None
    
    coord_str = str(coord_str)
    
    # Pattern to match coordinates like "23.617°N, 90.506°E"
    pattern = r'([\d.]+)°?\s*N\s*,?\s*([\d.]+)°?\s*E'
    match = re.search(pattern, coord_str, re.IGNORECASE)
    
    if match:
        lat = float(match.group(1))
        lon = float(match.group(2))
        return lat, lon
    
    return None, None

def extract_un_locode(locode_str):
    """
    Extract clean UN/LOCODE from mixed text.
    Examples:
    - "BD DAC (Verified)" -> "BD DAC"
    - "None (Riverine/Inland). Nearest: BD NAR..." -> None
    """
    if pd.isna(locode_str):
        return None
    
    locode_str = str(locode_str).strip()
    
    # Check if it starts with "None"
    if locode_str.startswith('None'):
        return None
    
    # Extract BD XXX pattern
    pattern = r'(BD\s+[A-Z]{3})'
    match = re.search(pattern, locode_str)
    
    if match:
        return match.group(1)
    
    return None

def extract_nearest_locode(locode_str):
    """
    Extract nearest UN/LOCODE for ports without direct LOCODE.
    Example: "None (Riverine/Inland). Nearest: BD NAR (Narayanganj) at 5.4 km" -> "BD NAR"
    """
    if pd.isna(locode_str):
        return None
    
    locode_str = str(locode_str)
    
    # Look for "Nearest: BD XXX"
    pattern = r'Nearest:\s*(BD\s+[A-Z]{3})'
    match = re.search(pattern, locode_str)
    
    if match:
        return match.group(1)
    
    return None

def extract_distance_to_nearest(locode_str):
    """
    Extract distance to nearest port.
    Example: "Nearest: BD NAR (Narayanganj) at 5.4 km" -> 5.4
    """
    if pd.isna(locode_str):
        return None
    
    locode_str = str(locode_str)
    
    # Look for "at X.X km" or "at X km"
    pattern = r'at\s+([\d.]+)\s*km'
    match = re.search(pattern, locode_str)
    
    if match:
        return float(match.group(1))
    
    return None

def extract_source_urls(coord_str, notes_str):
    """
    Extract source URLs mentioned in coordinate and notes fields.
    """
    urls = []
    
    # Combine both fields for comprehensive extraction
    combined = f"{coord_str} {notes_str}" if not pd.isna(coord_str) and not pd.isna(notes_str) else ""
    
    # Look for common source mentions
    sources = ['wikipedia', 'thefreight', 'expouk', 'latlong', 'latitude', 'mapcarta', 
               'documents.worldbank', 'biwta.portal.gov', 'YouTube', 'thereport', 
               'tbsnews', 'thedailystar']
    
    found_sources = []
    for source in sources:
        if source.lower() in combined.lower():
            found_sources.append(source)
    
    # Remove duplicates and create URL list
    if found_sources:
        return '; '.join(set(found_sources))
    
    return None

def main():
    print("Loading Bangladesh Port Details CSV...")
    
    # Read the CSV
    df = pd.read_csv('Bangladesh_Port_Details.csv')
    
    print(f"Original shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}\n")
    
    # Remove completely empty rows
    df = df.dropna(how='all')
    
    # Remove row 14 which appears to be malformed (duplicate data)
    # It has "Narsingdi" as Port Name which is a duplicate
    if len(df) > 13:
        # Check if row index 13 (row 14 in 1-indexed) looks malformed
        if pd.notna(df.iloc[13]['Port Name']) and df.iloc[13]['Port Name'] == 'Narsingdi':
            print(f"Removing malformed row 14: {df.iloc[13]['Port Name']}")
            df = df.drop(df.index[13])
    
    # Reset index after dropping
    df = df.reset_index(drop=True)
    
    print(f"After cleaning empty/malformed rows: {df.shape}\n")
    
    # Extract coordinates
    print("Extracting coordinates...")
    coords = df['Coordinates'].apply(extract_coordinates)
    df['latitude'] = coords.apply(lambda x: x[0] if x else None)
    df['longitude'] = coords.apply(lambda x: x[1] if x else None)
    
    # Extract UN/LOCODE
    print("Extracting UN/LOCODE...")
    df['un_locode'] = df['UN/LOCODE'].apply(extract_un_locode)
    df['nearest_locode'] = df['UN/LOCODE'].apply(extract_nearest_locode)
    df['distance_to_nearest_km'] = df['UN/LOCODE'].apply(extract_distance_to_nearest)
    
    # Extract source URLs
    print("Extracting source URLs...")
    df['source_urls'] = df.apply(lambda row: extract_source_urls(row['Coordinates'], row['Notes']), axis=1)
    
    # Clean the Port Name - remove extra whitespace
    df['Port Name'] = df['Port Name'].str.strip()
    
    # Clean the Type field
    df['Type'] = df['Type'].str.strip()
    
    # Clean the District field
    df['District'] = df['District'].str.strip()
    
    # Create final cleaned dataframe with desired columns
    cleaned_df = pd.DataFrame({
        'port_name': df['Port Name'],
        'type': df['Type'],
        'un_locode': df['un_locode'],
        'nearest_locode': df['nearest_locode'],
        'distance_to_nearest_km': df['distance_to_nearest_km'],
        'latitude': df['latitude'],
        'longitude': df['longitude'],
        'district': df['District'],
        'notes': df['Notes'],
        'source_urls': df['source_urls']
    })
    
    # Save to new CSV
    output_file = 'Bangladesh_Port_Details_Cleaned.csv'
    cleaned_df.to_csv(output_file, index=False)
    
    print(f"\n✓ Cleaned CSV saved to: {output_file}")
    print(f"Final shape: {cleaned_df.shape}")
    print(f"\nColumn summary:")
    print(f"- port_name: {cleaned_df['port_name'].notna().sum()} non-null")
    print(f"- type: {cleaned_df['type'].notna().sum()} non-null")
    print(f"- un_locode: {cleaned_df['un_locode'].notna().sum()} non-null")
    print(f"- nearest_locode: {cleaned_df['nearest_locode'].notna().sum()} non-null")
    print(f"- distance_to_nearest_km: {cleaned_df['distance_to_nearest_km'].notna().sum()} non-null")
    print(f"- latitude: {cleaned_df['latitude'].notna().sum()} non-null")
    print(f"- longitude: {cleaned_df['longitude'].notna().sum()} non-null")
    print(f"- district: {cleaned_df['district'].notna().sum()} non-null")
    print(f"- source_urls: {cleaned_df['source_urls'].notna().sum()} non-null")
    
    print("\n✓ Sample of cleaned data:")
    print(cleaned_df.head(10).to_string())
    
    # Show ports with UN/LOCODE
    print(f"\n✓ Ports with direct UN/LOCODE: {cleaned_df['un_locode'].notna().sum()}")
    print(cleaned_df[cleaned_df['un_locode'].notna()][['port_name', 'un_locode']].to_string())
    
    # Show ports without UN/LOCODE but with nearest
    print(f"\n✓ Ports without UN/LOCODE (with nearest reference): {cleaned_df['nearest_locode'].notna().sum()}")
    print(cleaned_df[cleaned_df['nearest_locode'].notna()][['port_name', 'nearest_locode', 'distance_to_nearest_km']].head(10).to_string())

if __name__ == '__main__':
    main()
