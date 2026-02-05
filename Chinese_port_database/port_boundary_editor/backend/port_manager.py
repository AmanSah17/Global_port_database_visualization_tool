"""
Port Manager - Handles port GeoJSON file operations
"""
import json
import os
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime


class PortManager:
    """Manages port GeoJSON files - loading, listing, and saving with boundaries."""
    
    def __init__(self, input_dir: str, output_dir: str):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def list_ports(self) -> List[Dict[str, str]]:
        """List all available port GeoJSON files."""
        ports = []
        
        for file_path in self.input_dir.glob("*.geojson"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                # Extract port info from FeatureCollection
                if data.get('type') == 'FeatureCollection' and data.get('features'):
                    feature = data['features'][0]
                    props = feature.get('properties', {})
                    
                    # Check if geometry and coordinates are valid
                    has_valid_coords = False
                    geometry = feature.get('geometry')
                    if geometry and geometry is not None:
                        coords = geometry.get('coordinates')
                        if coords and coords is not None:
                            has_valid_coords = True
                    
                    ports.append({
                        'locode': file_path.stem,
                        'name': props.get('name', file_path.stem),
                        'un_locode': props.get('un_locode', ''),
                        'has_boundary': self._has_boundary_saved(file_path.stem),
                        'has_coordinates': has_valid_coords
                    })
            except Exception as e:
                print(f"Error reading {file_path}: {e}")
                continue
        
        # Sort by name
        ports.sort(key=lambda x: x['name'])
        return ports
    
    def get_port(self, locode: str) -> Optional[Dict]:
        """Load a specific port GeoJSON file."""
        # Try input directory first
        file_path = self.input_dir / f"{locode}.geojson"
        
        if not file_path.exists():
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Check if output version exists (with boundary or moved coordinates)
            output_path = self.output_dir / f"{locode}.geojson"
            if output_path.exists():
                with open(output_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            
            return data
        except Exception as e:
            print(f"Error loading port {locode}: {e}")
            return None
    
    def save_port_with_boundary(self, locode: str, geojson_data: Dict) -> bool:
        """Save port GeoJSON with boundary to output directory."""
        try:
            output_path = self.output_dir / f"{locode}.geojson"
            
            # Add metadata
            if 'features' in geojson_data:
                for feature in geojson_data['features']:
                    if 'properties' not in feature:
                        feature['properties'] = {}
                    
                    # Mark boundary features
                    geometry = feature.get('geometry')
                    if geometry and geometry.get('type') == 'Polygon':
                        if 'boundary_created' not in feature['properties']:
                            feature['properties']['boundary_created'] = datetime.now().isoformat()
                            feature['properties']['boundary_type'] = 'port_boundary'
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(geojson_data, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"Error saving port {locode}: {e}")
            return False
    
    def _has_boundary_saved(self, locode: str) -> bool:
        """Check if port has a saved boundary in output directory."""
        output_path = self.output_dir / f"{locode}.geojson"
        
        if not output_path.exists():
            return False
        
        try:
            with open(output_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Check if there's a polygon feature (boundary)
            for feature in data.get('features', []):
                if feature.get('geometry', {}).get('type') == 'Polygon':
                    return True
            
            return False
        except:
            return False
