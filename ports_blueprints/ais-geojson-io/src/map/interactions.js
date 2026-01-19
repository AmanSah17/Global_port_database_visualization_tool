import * as toGeoJSON from '@mapbox/togeojson';
import * as csv2geojson from 'csv2geojson';
import L from 'leaflet';

export function setupDragDrop(map, layerGroup, onDataLoaded) {
    const container = map.getContainer();

    // Prevent default browser behavior
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        container.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    // Highlight drop zone
    ['dragenter', 'dragover'].forEach(eventName => {
        container.addEventListener(eventName, highlight, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        container.addEventListener(eventName, unhighlight, false);
    });

    function highlight(e) {
        container.classList.add('ring-4', 'ring-blue-500', 'ring-opacity-50');
    }

    function unhighlight(e) {
        container.classList.remove('ring-4', 'ring-blue-500', 'ring-opacity-50');
    }

    container.addEventListener('drop', handleDrop, false);

    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;

        handleFiles(files);
    }

    function handleFiles(files) {
        ([...files]).forEach(file => {
            const reader = new FileReader();

            // Determine type by extension
            const name = file.name.toLowerCase();

            if (name.endsWith('.kml')) {
                reader.onload = (e) => {
                    const kml = new DOMParser().parseFromString(e.target.result, 'text/xml');
                    const geojson = toGeoJSON.kml(kml);
                    addGeoJSON(geojson);
                };
                reader.readAsText(file);
            } else if (name.endsWith('.csv')) {
                reader.onload = (e) => {
                    csv2geojson.csv2geojson(e.target.result, (err, geojson) => {
                        if (err) {
                            alert("Error Parsing CSV: " + err);
                            return;
                        }
                        addGeoJSON(geojson);
                    });
                };
                reader.readAsText(file);
            } else if (name.endsWith('.json') || name.endsWith('.geojson')) {
                reader.onload = (e) => {
                    try {
                        const geojson = JSON.parse(e.target.result);
                        addGeoJSON(geojson);
                    } catch (err) {
                        alert("Invalid JSON: " + err);
                    }
                };
                reader.readAsText(file);
            } else {
                alert("Unsupported file format: " + name);
            }
        });
    }

    function addGeoJSON(data) {
        L.geoJSON(data, {
            onEachFeature: (feature, layer) => {
                layerGroup.addLayer(layer);
                // Also trigger app logic update if passed
                if (onDataLoaded) onDataLoaded(layer);
            }
        });

        // Zoom to extent
        const tempLayer = L.geoJSON(data);
        if (tempLayer.getBounds().isValid()) {
            map.fitBounds(tempLayer.getBounds());
        }
    }
}
