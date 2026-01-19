import { AISMessage } from './schema.js';

/**
 * Generates AIS messages along a LineString geometry based on speed and time step.
 * Uses Turf.js (assumed global 'turf') for geospatial calculations.
 */
export function generateTrajectory(geometry, options) {
    const {
        mmsi,
        speedKnots, // Speed in knots
        startTime, // ISO String or Date object
        intervalSeconds = 60
    } = options;

    if (geometry.type !== 'LineString') {
        throw new Error("Geometry must be a LineString");
    }

    const messages = [];
    let currentTime = new Date(startTime).getTime();

    // Convert knots to km/h (1 knot = 1.852 km/h) then to m/s
    const speedMs = (speedKnots * 1.852 * 1000) / 3600;

    // Total length in meters
    const line = turf.lineString(geometry.coordinates);
    const lengthKm = turf.length(line, { units: 'kilometers' });
    const lengthMeters = lengthKm * 1000;

    // Calculate total duration needed
    // time = distance / speed
    const totalDurationSeconds = lengthMeters / speedMs;

    // Number of steps
    // We can either slice by distance or slice by time. 
    // Slicing by distance ensures uniform geographic density, slicing by time ensures temporal uniformity.
    // AIS is usually time-based.

    const distanceStepMeters = speedMs * intervalSeconds;

    // Generate points
    // We iterate from 0 to length
    for (let traveled = 0; traveled <= lengthMeters; traveled += distanceStepMeters) {

        // Get point at distance
        const point = turf.along(line, traveled / 1000, { units: 'kilometers' });
        const coords = point.geometry.coordinates; // [lon, lat]

        // Calculate bearing (COG) to next point (or previous if end)
        // This is a simplification; for better COG we need lookahead
        let bearing = 0;
        if (traveled < lengthMeters) {
            const nextDist = Math.min(traveled + (distanceStepMeters / 2), lengthMeters);
            const nextPoint = turf.along(line, nextDist / 1000, { units: 'kilometers' });
            bearing = turf.bearing(point, nextPoint);
        } else if (messages.length > 0) {
            bearing = messages[messages.length - 1].cog;
        }

        // Normalize bearing 0-360
        if (bearing < 0) bearing += 360;

        const msg = new AISMessage({
            mmsi: mmsi,
            timestamp: new Date(currentTime).toISOString(),
            lat: coords[1],
            lon: coords[0],
            sog: speedKnots,
            cog: Number(bearing.toFixed(1)),
            heading: Number(bearing.toFixed(0))
        });

        messages.push(msg);
        currentTime += (intervalSeconds * 1000);
    }

    return messages;
}
