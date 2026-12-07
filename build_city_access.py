"""Build the checked-in airport-access table from pinned public datasets."""
import argparse
import csv
import io
import json
import math
from pathlib import Path
from urllib.request import urlopen

PLACES_URL = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
    "789c9904087846cc3361302857aa2e76b0ae71ff/geojson/ne_10m_populated_places.geojson"
)
PLACES_DATE = "2022-05-13"
AIRPORTS_URL = (
    "https://raw.githubusercontent.com/davidmegginson/ourairports-data/"
    "19a16f152d818cf3a7762f34d49106df89d1e629/airports.csv"
)
AIRPORTS_DATE = "2026-12-07"
RADIUS_KM = 100
CITIES = ("Bengaluru", "Chennai", "Delhi", "Hyderabad", "Kochi", "Kolkata", "Mumbai", "Pune")


def read_source(source, url):
    if source is not None:
        return source.read_text(encoding="utf-8-sig")
    with urlopen(url, timeout=90) as response:
        return response.read().decode("utf-8-sig")


def distance_km(city, airport):
    lat1, lon1, lat2, lon2 = map(math.radians, (*city, *airport))
    value = math.sin((lat2 - lat1) / 2) ** 2 + (
        math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * 6371.0088 * math.asin(min(1, math.sqrt(value)))


def build(places, airports):
    centers = {}
    for feature in json.loads(places)["features"]:
        props = feature["properties"]
        name = props.get("NAME")
        if props.get("ADM0NAME") == "India" and name in CITIES:
            if name in centers:
                raise ValueError(f"Ambiguous city center for {name}")
            lon, lat = feature["geometry"]["coordinates"]
            centers[name] = lat, lon

    eligible = [
        airport for airport in csv.DictReader(io.StringIO(airports, newline=""))
        if airport["iso_country"] == "IN" and airport["scheduled_service"] == "yes"
        and airport["type"] in {"medium_airport", "large_airport"} and airport["iata_code"]
    ]
    for city in CITIES:
        ranked = sorted(
            (
                distance_km(centers[city], (float(airport["latitude_deg"]), float(airport["longitude_deg"]))),
                airport["iata_code"], airport["name"],
            )
            for airport in eligible
        )
        distance, code, name = ranked[0]
        nearby = [iata for km, iata, _ in ranked if km <= RADIUS_KM]
        yield {
            "City": city,
            "Nearest scheduled airport": name,
            "IATA": code,
            "Straight-line distance (km)": round(distance, 1),
            "Scheduled airports within 100 km": len(nearby),
            "Nearby IATA codes": ", ".join(nearby),
            "Airport source snapshot": AIRPORTS_DATE,
            "Airport source URL": AIRPORTS_URL,
            "City center source snapshot": PLACES_DATE,
            "City center source URL": PLACES_URL,
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--places", type=Path, help="Use a local copy of the pinned GeoJSON.")
    parser.add_argument("--airports", type=Path, help="Use a local copy of the pinned CSV.")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "data" / "city-access.csv")
    args = parser.parse_args()
    rows = list(build(read_source(args.places, PLACES_URL), read_source(args.airports, AIRPORTS_URL)))
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
