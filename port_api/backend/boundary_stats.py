import math
from typing import Dict, Any, List, Tuple

EARTH_RADIUS_M = 6371008.8  # Mean Earth radius in meters
METERS_PER_NM = 1852.0


def haversine_nm(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute great-circle distance between two (lat, lon) points in nautical miles."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return (EARTH_RADIUS_M * c) / METERS_PER_NM


def _ring_perimeter_nm(ring: List[List[float]]) -> float:
    """Compute total perimeter of a GeoJSON [lon, lat] ring in nautical miles."""
    if len(ring) < 2:
        return 0.0
    total = 0.0
    for i in range(len(ring) - 1):
        lon1, lat1 = ring[i][0], ring[i][1]
        lon2, lat2 = ring[i + 1][0], ring[i + 1][1]
        total += haversine_nm(lat1, lon1, lat2, lon2)
    # Close ring if not already closed
    if ring[0] != ring[-1]:
        total += haversine_nm(ring[-1][1], ring[-1][0], ring[0][1], ring[0][0])
    return total


def _ring_geodesic_area_m2(ring: List[List[float]]) -> float:
    """
    Compute spherical excess geodesic area in square meters for a [lon, lat] ring.
    """
    if len(ring) < 3:
        return 0.0
    pts = list(ring)
    if pts[0] != pts[-1]:
        pts.append(pts[0])

    total = 0.0
    for i in range(len(pts) - 1):
        lon1, lat1 = math.radians(pts[i][0]), math.radians(pts[i][1])
        lon2, lat2 = math.radians(pts[i + 1][0]), math.radians(pts[i + 1][1])
        total += (lon2 - lon1) * (2.0 + math.sin(lat1) + math.sin(lat2))

    return abs(total * (EARTH_RADIUS_M ** 2) / 2.0)


def compute_polygon_statistics(geojson: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract polygon geometry from a GeoJSON Feature/FeatureCollection/Geometry
    and compute area (NM^2, km^2), perimeter (NM), vertex count, centroid, and bbox.
    """
    geom = geojson
    if geojson.get("type") == "FeatureCollection":
        features = geojson.get("features") or []
        if not features:
            raise ValueError("GeoJSON FeatureCollection has no features")
        geom = features[0].get("geometry") or {}
    elif geojson.get("type") == "Feature":
        geom = geojson.get("geometry") or {}

    geom_type = geom.get("type")
    coords = geom.get("coordinates")
    if geom_type == "Polygon" and coords:
        rings = coords
    elif geom_type == "MultiPolygon" and coords:
        rings = coords[0]
    else:
        raise ValueError(f"Unsupported geometry type for boundary area: {geom_type}")

    outer_ring = rings[0]
    if len(outer_ring) < 3:
        raise ValueError("Polygon must have at least 3 vertices")

    # Exclude closing duplicate vertex if present for vertex count
    unique_pts = outer_ring[:-1] if outer_ring[0] == outer_ring[-1] else outer_ring
    vertex_count = len(unique_pts)

    area_m2 = _ring_geodesic_area_m2(outer_ring)
    for hole in rings[1:]:
        area_m2 = max(0.0, area_m2 - _ring_geodesic_area_m2(hole))

    area_sq_km = area_m2 / 1_000_000.0
    area_sq_nm = area_m2 / (METERS_PER_NM ** 2)
    perimeter_nm = _ring_perimeter_nm(outer_ring)

    lons = [p[0] for p in unique_pts]
    lats = [p[1] for p in unique_pts]
    centroid_lon = sum(lons) / len(lons)
    centroid_lat = sum(lats) / len(lats)
    bbox = [min(lons), min(lats), max(lons), max(lats)]

    return {
        "area_sq_nm": round(area_sq_nm, 4),
        "area_sq_km": round(area_sq_km, 4),
        "perimeter_nm": round(perimeter_nm, 4),
        "vertex_count": vertex_count,
        "centroid_lat": round(centroid_lat, 6),
        "centroid_lon": round(centroid_lon, 6),
        "bbox": [round(v, 6) for v in bbox],
    }
