#!/usr/bin/env python3
"""
Create interactive Folium map of Bangladesh ports with detailed popups.
"""

import pandas as pd
import folium
from folium import plugins
import os

def create_popup_html(row):
    """
    Create detailed HTML popup content for each port.
    """
    # Handle NaN values
    def format_value(value):
        if pd.isna(value):
            return '<span style="color: #999;">Not available</span>'
        return str(value)
    
    # Build the popup HTML with styling
    popup_html = f"""
    <div style="font-family: Arial, sans-serif; width: 400px; max-height: 500px; overflow-y: auto;">
        <h3 style="margin: 0 0 15px 0; padding: 10px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                   color: white; border-radius: 5px 5px 0 0; font-size: 16px;">
            🚢 {format_value(row['port_name'])}
        </h3>
        
        <div style="padding: 10px;">
            <table style="width: 100%; border-collapse: collapse; font-size: 13px;">
                <tr style="background-color: #f8f9fa;">
                    <td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #dee2e6; width: 40%;">
                        📋 Type
                    </td>
                    <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">
                        {format_value(row['type'])}
                    </td>
                </tr>
                
                <tr>
                    <td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #dee2e6;">
                        🏷️ UN/LOCODE
                    </td>
                    <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">
                        <strong style="color: #667eea;">{format_value(row['un_locode'])}</strong>
                    </td>
                </tr>
    """
    
    # Add nearest LOCODE if available
    if pd.notna(row['nearest_locode']):
        popup_html += f"""
                <tr style="background-color: #f8f9fa;">
                    <td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #dee2e6;">
                        🔗 Nearest Port
                    </td>
                    <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">
                        {format_value(row['nearest_locode'])}
                    </td>
                </tr>
                
                <tr>
                    <td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #dee2e6;">
                        📏 Distance
                    </td>
                    <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">
                        {format_value(row['distance_to_nearest_km'])} km
                    </td>
                </tr>
        """
    
    popup_html += f"""
                <tr style="background-color: #f8f9fa;">
                    <td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #dee2e6;">
                        📍 Coordinates
                    </td>
                    <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">
                        {format_value(row['latitude'])}°N, {format_value(row['longitude'])}°E
                    </td>
                </tr>
                
                <tr>
                    <td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #dee2e6;">
                        🏛️ District
                    </td>
                    <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">
                        {format_value(row['district'])}
                    </td>
                </tr>
    """
    
    # Add source URLs if available
    if pd.notna(row['source_urls']):
        popup_html += f"""
                <tr style="background-color: #f8f9fa;">
                    <td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #dee2e6;">
                        🌐 Sources
                    </td>
                    <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">
                        <small>{format_value(row['source_urls'])}</small>
                    </td>
                </tr>
        """
    
    # Add notes
    notes_text = format_value(row['notes'])
    if len(str(row['notes'])) > 200 and pd.notna(row['notes']):
        notes_text = str(row['notes'])[:200] + "..."
    
    popup_html += f"""
                <tr>
                    <td colspan="2" style="padding: 8px; border-bottom: 1px solid #dee2e6;">
                        <strong>📝 Notes:</strong><br>
                        <small style="color: #555;">{notes_text}</small>
                    </td>
                </tr>
            </table>
        </div>
    </div>
    """
    
    return popup_html

def main():
    print("=" * 80)
    print("CREATING BANGLADESH PORTS INTERACTIVE MAP")
    print("=" * 80)
    
    # Load the cleaned CSV
    csv_file = 'Bangladesh_Port_Details_Cleaned.csv'
    print(f"\n📂 Loading data from: {csv_file}")
    df = pd.read_csv(csv_file)
    
    # Remove ports without coordinates
    df_with_coords = df[df['latitude'].notna() & df['longitude'].notna()].copy()
    
    print(f"✓ Loaded {len(df)} ports")
    print(f"✓ {len(df_with_coords)} ports have valid coordinates")
    
    # Calculate center of map (mean of all coordinates)
    center_lat = df_with_coords['latitude'].mean()
    center_lon = df_with_coords['longitude'].mean()
    
    print(f"\n📍 Map center: {center_lat:.4f}°N, {center_lon:.4f}°E")
    
    # Create the map
    print("\n🗺️  Creating Folium map...")
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=7,
        tiles='OpenStreetMap',
        control_scale=True
    )
    
    # Add additional tile layers
    folium.TileLayer('CartoDB positron', name='Light Map').add_to(m)
    folium.TileLayer('CartoDB dark_matter', name='Dark Map').add_to(m)
    
    # Create marker clusters for better performance
    marker_cluster = plugins.MarkerCluster(
        name="Port Clusters",
        overlay=True,
        control=True
    ).add_to(m)
    
    # Create separate feature groups for ports with/without UN/LOCODE
    ports_with_locode = folium.FeatureGroup(name="Ports with UN/LOCODE", show=True)
    ports_without_locode = folium.FeatureGroup(name="Ports without UN/LOCODE", show=True)
    
    print("\n📌 Adding port markers...")
    
    # Counters
    with_locode_count = 0
    without_locode_count = 0
    
    # Add markers for each port
    for idx, row in df_with_coords.iterrows():
        # Create popup
        popup_html = create_popup_html(row)
        popup = folium.Popup(popup_html, max_width=450)
        
        # Determine icon color based on UN/LOCODE availability
        if pd.notna(row['un_locode']):
            icon_color = 'blue'
            icon = 'anchor'
            marker_group = ports_with_locode
            with_locode_count += 1
        else:
            icon_color = 'orange'
            icon = 'ship'
            marker_group = ports_without_locode
            without_locode_count += 1
        
        # Create marker
        folium.Marker(
            location=[row['latitude'], row['longitude']],
            popup=popup,
            tooltip=row['port_name'],
            icon=folium.Icon(color=icon_color, icon=icon, prefix='fa')
        ).add_to(marker_cluster)
        
        # Also add to the appropriate feature group (without cluster)
        folium.CircleMarker(
            location=[row['latitude'], row['longitude']],
            radius=6,
            popup=popup,
            tooltip=row['port_name'],
            color=icon_color,
            fill=True,
            fillColor=icon_color,
            fillOpacity=0.7
        ).add_to(marker_group)
    
    # Add feature groups to map
    ports_with_locode.add_to(m)
    ports_without_locode.add_to(m)
    
    print(f"  ✓ Added {with_locode_count} ports with UN/LOCODE (blue markers)")
    print(f"  ✓ Added {without_locode_count} ports without UN/LOCODE (orange markers)")
    
    # Add layer control
    folium.LayerControl(collapsed=False).add_to(m)
    
    # Add fullscreen button
    plugins.Fullscreen(
        position='topright',
        title='Fullscreen',
        title_cancel='Exit Fullscreen',
        force_separate_button=True
    ).add_to(m)
    
    # Add locate control
    plugins.LocateControl(auto_start=False).add_to(m)
    
    # Add measure control
    plugins.MeasureControl(
        position='topleft',
        primary_length_unit='kilometers',
        secondary_length_unit='miles',
        primary_area_unit='sqkilometers',
        secondary_area_unit='acres'
    ).add_to(m)
    
    # Add custom legend
    legend_html = '''
    <div style="position: fixed; 
                bottom: 50px; right: 50px; 
                width: 250px; height: auto; 
                background-color: white; 
                border: 2px solid grey; 
                border-radius: 5px;
                z-index: 9999; 
                font-size: 14px;
                padding: 10px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
        <h4 style="margin: 0 0 10px 0; color: #333;">Bangladesh Ports Legend</h4>
        <p style="margin: 5px 0;">
            <i class="fa fa-anchor" style="color: blue;"></i> 
            <strong style="color: blue;">Blue:</strong> Ports with UN/LOCODE
        </p>
        <p style="margin: 5px 0;">
            <i class="fa fa-ship" style="color: orange;"></i> 
            <strong style="color: orange;">Orange:</strong> Ports without UN/LOCODE
        </p>
        <hr style="margin: 10px 0;">
        <p style="margin: 5px 0; font-size: 12px;">
            <strong>Total Ports:</strong> ''' + str(len(df_with_coords)) + '''<br>
            <strong>With LOCODE:</strong> ''' + str(with_locode_count) + '''<br>
            <strong>Without LOCODE:</strong> ''' + str(without_locode_count) + '''
        </p>
    </div>
    '''
    m.get_root().html.add_child(folium.Element(legend_html))
    
    # Save the map
    output_file = 'Bangladesh_Ports_Map.html'
    m.save(output_file)
    
    print(f"\n✅ Map saved to: {output_file}")
    print(f"📊 Map includes {len(df_with_coords)} ports with coordinates")
    print(f"\n🌐 Open the HTML file in your browser to view the interactive map!")
    
    # Get absolute path
    abs_path = os.path.abspath(output_file)
    print(f"\n📁 Full path: {abs_path}")
    
    print("\n" + "=" * 80)
    print("✅ MAP CREATION COMPLETE!")
    print("=" * 80)
    
    return abs_path

if __name__ == '__main__':
    main()
