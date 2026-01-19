import L from 'leaflet';

/**
 * Applies simplestyle-spec to Leaflet features.
 * Specs: https://github.com/mapbox/simplestyle-spec
 */
export function simpleStyle(feature) {
    const style = {};
    const props = feature.properties || {};

    // Defaults
    const defaultColor = '#555555';
    const defaultFill = '#555555';

    // Polyline & Polygon Styling
    if (feature.geometry.type !== 'Point' && feature.geometry.type !== 'MultiPoint') {
        style.stroke = true;
        style.color = props.stroke || defaultColor;
        style.weight = props['stroke-width'] || 2;
        style.opacity = props['stroke-opacity'] || 1.0;

        if (feature.geometry.type === 'Polygon' || feature.geometry.type === 'MultiPolygon') {
            style.fill = true;
            style.fillColor = props.fill || defaultFill;
            style.fillOpacity = props['fill-opacity'] || 0.5;
        }
    }

    return style;
}

export function pointToLayer(feature, latlng) {
    const props = feature.properties || {};
    // Determine size
    let size = 'medium';
    if (props['marker-size'] === 'small') size = 'small';
    if (props['marker-size'] === 'large') size = 'large';

    // For now, using standard circle markers for simplicity, 
    // or we could use L.icon if we have the assets.
    // User asked for "standard point features", often markers.
    // Let's use CircleMarker for better performance and styling control 
    // unless 'marker-symbol' is present, which suggests an icon.
    // Given "Create ICONS for all" requirement, we might stick to dynamic SVG or standard markers.

    // Using standard Leaflet marker for now, but we can colorize it if we use a DivIcon or special SVG.
    // Simplest approach for "marker-color" with standard marker is tricky without a plugin.
    // We will use CircleMarkers which are easier to colorize dynamically.

    return L.circleMarker(latlng, {
        radius: size === 'small' ? 4 : (size === 'large' ? 10 : 8),
        fillColor: props['marker-color'] || '#7e7e7e',
        color: '#fff',
        weight: 1,
        opacity: 1,
        fillOpacity: 0.8
    });
}
