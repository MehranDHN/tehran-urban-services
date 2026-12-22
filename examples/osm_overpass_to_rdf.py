#!/usr/bin/env python3
"""
Example: Fetch OSM data for Tehran District 5 via Overpass API
using the official relation ID, and map a subset to the Tehran Urban Services (tus:) ontology.

This demonstrates:
- Syncing public OSM/VGI data for a precise administrative area (District 5)
- Mapping to domain ontology as schema
- Separation of public (OSM) vs private (municipal) data that can be merged
  via common ontology concepts (GeoSPARQL features, etc.)

Requires: requests, rdflib (pip install requests rdflib)
"""

import requests
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, RDFS, OWL

# Namespaces
TUS = Namespace("http://data.example.org/ontology/tehran-urban-services#")
GEO = Namespace("http://www.opengis.net/ont/geosparql#")
OSM = Namespace("https://www.openstreetmap.org/")

# Official OSM relation ID for District 5, Tehran
DISTRICT5_RELATION_ID = 6729507
# Area ID = 3600000000 + relation ID
DISTRICT5_AREA_ID = 3600000000 + DISTRICT5_RELATION_ID

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

def fetch_osm_features():
    """Query Overpass for relevant urban services features inside District 5 relation."""
    query = f"""
    [out:json][timeout:90];
    rel({DISTRICT5_RELATION_ID});
    map_to_area -> .district5;
    (
      node["amenity"~"waste_basket|waste_disposal|recycling"](area.district5);
      way["highway"](area.district5);
      node["barrier"](area.district5);
      way["barrier"](area.district5);
    );
    out body;
    >;
    out skel qt;
    """
    response = requests.post(OVERPASS_URL, data={"data": query})
    response.raise_for_status()
    return response.json()

def osm_to_rdf(osm_data, output_ttl="examples/district5-osm-sample.ttl"):
    """Convert a sample of OSM elements to Turtle RDF aligned with tus: ontology."""
    g = Graph()
    g.bind("tus", TUS)
    g.bind("geo", GEO)
    g.bind("osm", OSM)

    g.add((URIRef("http://data.example.org/ontology/tehran-urban-services"), RDF.type, OWL.Ontology))

    count = 0
    for element in osm_data.get("elements", []):
        if count >= 25:  # Limit sample size for the example
            break
        etype = element.get("type")
        eid = element.get("id")
        tags = element.get("tags", {})
        uri = URIRef(f"https://www.openstreetmap.org/{etype}/{eid}")

        # Map to domain classes based on tags
        mapped = False
        if "amenity" in tags and tags["amenity"] in ("waste_basket", "waste_disposal", "recycling"):
            g.add((uri, RDF.type, TUS.WasteBin))
            g.add((uri, RDFS.label, Literal(tags.get("name", f"Waste bin {eid}"), lang="en")))
            mapped = True
        elif "highway" in tags:
            g.add((uri, RDF.type, TUS.RoadSegment))
            g.add((uri, RDFS.label, Literal(tags.get("name", f"Road {eid}"), lang="en")))
            mapped = True
        elif "barrier" in tags:
            g.add((uri, RDF.type, TUS.Barrier))
            g.add((uri, RDFS.label, Literal(tags.get("name", f"Barrier {eid}"), lang="en")))
            mapped = True

        if not mapped:
            continue

        count += 1

        # Geometry (simple point for nodes)
        if etype == "node" and "lat" in element and "lon" in element:
            wkt = f"POINT({element['lon']} {element['lat']})"
            geom = URIRef(f"{uri}/geom")
            g.add((uri, TUS.hasGeometry, geom))
            g.add((geom, RDF.type, GEO.Geometry))
            g.add((geom, GEO.asWKT, Literal(wkt, datatype=GEO.wktLiteral)))

        # Provenance
        g.add((uri, TUS.sourceSystem, Literal("OpenStreetMap via Overpass API (District 5 relation)")))

    g.serialize(destination=output_ttl, format="turtle")
    print(f"Wrote sample RDF ({count} features) to {output_ttl}")
    return g

def main():
    print(f"Fetching OSM data for District 5 (relation {DISTRICT5_RELATION_ID})...")
    try:
        data = fetch_osm_features()
        print(f"Retrieved {len(data.get('elements', []))} elements.")
        osm_to_rdf(data)
        print("\nExample complete. The resulting RDF can be loaded into a triple store")
        print("alongside private municipal data and queried via the shared tus: ontology.")
    except Exception as e:
        print(f"Error: {e}")
        print("Note: Overpass may rate-limit or the area may not be precomputed; try again later or use a local OSM extract.")

if __name__ == "__main__":
    main()
