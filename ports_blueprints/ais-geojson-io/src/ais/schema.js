export const AIS_SCHEMA = {
    mmsi: { type: 'number', default: 123456789 },
    vesselName: { type: 'string', default: "Test Vessel" },
    vesselType: { type: 'number', default: 70 }, // Cargo
    sog: { type: 'number', default: 10.0 }, // Knots
    cog: { type: 'number', default: 0.0 }, // Degrees
    heading: { type: 'number', default: 0 },
    navStatus: { type: 'number', default: 0 }, // Underway using engine
    timestamp: { type: 'string', default: () => new Date().toISOString() }
};

export class AISMessage {
    constructor(data = {}) {
        this.mmsi = data.mmsi || AIS_SCHEMA.mmsi.default;
        this.timestamp = data.timestamp || new Date().toISOString();
        this.lat = data.lat || 0.0;
        this.lon = data.lon || 0.0;
        this.sog = data.sog || 0.0;
        this.cog = data.cog || 0.0;
        this.heading = data.heading || 0.0;
    }

    toCSV() {
        return `${this.timestamp},${this.mmsi},${this.lat.toFixed(6)},${this.lon.toFixed(6)},${this.sog},${this.cog},${this.heading}`;
    }
}
