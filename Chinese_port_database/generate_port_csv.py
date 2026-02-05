#!/usr/bin/env python3
"""
Generate CSV file with port information from GeoJSON files
"""
import json
import csv
from pathlib import Path

def extract_port_info(geojson_path):
    """Extract port information from a GeoJSON file."""
    try:
        with open(geojson_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if data.get('type') != 'FeatureCollection' or not data.get('features'):
            return None
        
        feature = data['features'][0]
        props = feature.get('properties', {})
        
        # Extract basic info
        port_name = props.get('name', geojson_path.stem)
        un_locode = props.get('un_locode', geojson_path.stem)
        
        # Extract coordinates
        geometry = feature.get('geometry')
        if geometry and geometry is not None:
            coords = geometry.get('coordinates')
            if coords and coords is not None and len(coords) >= 2:
                longitude = coords[0]
                latitude = coords[1]
                coordinates = f"{latitude}, {longitude}"
            else:
                coordinates = "Not Available"
        else:
            coordinates = "Not Available"
        
        return {
            'port_name': port_name,
            'un_locode': un_locode,
            'coordinates': coordinates,
            'latitude': latitude if coordinates != "Not Available" else "N/A",
            'longitude': longitude if coordinates != "Not Available" else "N/A"
        }
    
    except Exception as e:
        print(f"Error processing {geojson_path}: {e}")
        return None

def main():
    # Define paths
    input_dir = Path('searates_port_details_geojson')
    output_csv = Path('port_coordinates_list.csv')
    
    # Collect port information
    ports_info = []
    
    print("Processing GeoJSON files...")
    for geojson_file in sorted(input_dir.glob('*.geojson')):
        port_info = extract_port_info(geojson_file)
        if port_info:
            ports_info.append(port_info)
    
    # Write to CSV
    print(f"\nWriting {len(ports_info)} ports to CSV file...")
    with open(output_csv, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['port_name', 'un_locode', 'latitude', 'longitude', 'coordinates']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for port in ports_info:
            writer.writerow(port)
    
    # Print statistics
    total_ports = len(ports_info)
    ports_with_coords = sum(1 for p in ports_info if p['coordinates'] != 'Not Available')
    ports_without_coords = total_ports - ports_with_coords
    
    print(f"\n✅ CSV file created: {output_csv}")
    print(f"\n📊 Statistics:")
    print(f"   Total Ports: {total_ports}")
    print(f"   With Coordinates: {ports_with_coords} ({ports_with_coords/total_ports*100:.1f}%)")
    print(f"   Without Coordinates: {ports_without_coords} ({ports_without_coords/total_ports*100:.1f}%)")
    
    # Show first few examples
    print(f"\n📋 Sample entries:")
    for i, port in enumerate(ports_info[:5], 1):
        coord_status = "✓" if port['coordinates'] != 'Not Available' else "✗"
        print(f"   {i}. {port['port_name']} [{port['un_locode']}] - {coord_status} {port['coordinates']}")

if __name__ == '__main__':
    main()
