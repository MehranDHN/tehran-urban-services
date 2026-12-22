# Assessment Report: Workflow- and Modular-Ontology-Based Pipeline for Tehran Municipality Urban Services Deputy

**A Proposal for Creating and Extending an OWL-based Ontology Supporting GIS-centric Urban Services Management, Legacy Data Integration, VGI (OSM), Knowledge Graphs, AI Agents, and Graph RAG**

---

**Version:** 1.0  
**Date:** 2026-12-22  
**Status:** Assessment / Feasibility Proposal  
**License:** CC-BY-4.0 (for this document and samples)  
**Target Repository:** Standalone public Git repository (e.g., for Tehran Municipality Urban Services or open digital urban infrastructure)

---

## Executive Summary

This assessment evaluates the feasibility and design of a **modular, workflow-driven OWL ontology pipeline** tailored to the Deputy Minister of Urban Services and Environment (معاونت خدمات شهری و محیط زیست) of Tehran Municipality. The deputy oversees critical city maintenance functions including waste management, street cleaning and sanitation, road/barrier maintenance, green spaces, beautification, public safety coordination, and related urban economy/business activities. Almost all processes are inherently **GIS-based**.

The proposed solution addresses key challenges of integrating heterogeneous **legacy data** (real-time sensor/IoT streams and static reports/databases) with **Volunteered Geographic Information (VGI)** such as OpenStreetMap (OSM). It emphasizes a modular OWL ontology containing abstract core concepts that can be extended, a flexible ETL/transformation/enrichment pipeline, and native support for **AI agents** and **Graph RAG** methods to build and query Knowledge Graphs (KGs) while generating map-based visualizations.

Benefits include improved semantic interoperability, better decision support for city maintenance, FAIR/LOUD principles for urban data, and future-proofing for smart city applications.

## 1. Scope and Domain Overview

The Deputy of Urban Services and Environment is one of the oldest and most operational arms of Tehran Municipality. Core responsibilities include:

- **Waste Management** (سازمان مدیریت پسماند): collection, transportation, processing, recycling, disposal.
- **Street Cleaning & Sanitation** (رفت‌وروب, لایروبی انهار, شست‌وشوی معابر).
- **Road and Barrier Maintenance**: improving roads, managing temporary/permanent barriers (سد معبر), snow/ice removal, surface water management.
- **Green Spaces & Parks** (بوستان‌ها و فضای سبز).
- **Beautification** (زیباسازی).
- **Public Safety & Emergency Coordination** (related to firefighting, crisis response).
- **Urban Business/Occupations**: regulation of street-related commercial activities, fruit & vegetable markets, etc.
- Environmental monitoring and pollution reduction.

**Key characteristic**: Nearly all operational processes are spatially referenced and GIS-dependent. Decision-making relies on maps, locations of bins, trucks, barriers, cleaning routes, green areas, etc.

## 2. Key Challenges: Legacy Data Gathering and Integration

| Challenge | Description | Impact |
|-----------|-------------|--------|
| Heterogeneous sources | Real-time (GPS on waste trucks, sensor fill-levels on bins, weather) vs. static (daily reports, Excel, legacy DBs, paper/PDF) | Difficulty in unified view |
| Update frequency & latency | Continuous streams vs. batch reports | Inconsistent freshness |
| Format & schema diversity | Proprietary systems, unstructured reports, varying attribute names | High transformation cost |
| Quality & provenance | Incomplete records, missing spatial attributes, varying accuracy | Reasoning and trust issues |
| GIS silos | Multiple layers (official cadastral, operational, OSM) not semantically linked | Limited cross-analysis |
| Scalability | City-scale (22 districts, large population) | Performance of integration & query |

**Opportunity**: VGI approaches (especially OSM as base map and information layers) can fill gaps in official data, provide community updates, and serve as a common spatial reference.

## 3. Proposed Modular Ontology Approach

### Design Principles
- **Modular**: Core abstract concepts + domain modules (easily extensible).
- **Standards-aligned**: GeoSPARQL (spatial), SOSA/SSN (observations/sensors), OWL-Time, PROV-O (provenance), SKOS for controlled vocabularies.
- **VGI-friendly**: Explicit alignment/mapping to OSM tags and LinkedGeoData patterns.
- **Abstract & Core first**: Start with reusable entities (UrbanFeature, ServiceProcess, Observation, Agent, Organization) before deep specialization.
- **GIS-native**: Every relevant entity can have geometry (geo:asWKT, geo:hasGeometry).

### Core Abstract Concepts (High-Level Classes)

- `tus:UrbanFeature` ⊑ `geo:Feature` — Any spatial urban object (bin, road segment, barrier, park, etc.).
- `tus:ServiceProcess` — Operational process (collection, cleaning, maintenance, inspection).
- `tus:Observation` ⊑ `sosa:Observation` — Real-time or static measurement/report.
- `tus:Agent` / `tus:Organization` — Actors (contractors, municipal units, citizens).
- `tus:LegacyRecord` — Wrapper for source data with provenance.
- Spatial: Use `geo:Feature` and geometries.

### Suggested Modules
1. **Core** (`tus-core`) — Abstract entities, spatial, temporal, provenance. **Includes bilingual (English/Persian) labels on classes and properties.**
2. **WasteManagement** — Bins, collection routes, trucks, processing plants, waste types.
3. **RoadAndBarrier** — Road segments, cleaning status, barriers (temporary/permanent), surface condition.
4. **WeatherLogistics** (`weather-logistics.ttl`) — **Sample extension** for logistical readiness under rainy and snowy conditions: water accumulation (آبگرفتگی), snow accumulation, snow removal (برف‌روبی), water drainage processes, equipment, and readiness states.
5. **GreenSpace** — Parks, trees, irrigation.
6. **Environmental** — Pollution sensors, air/water quality.
7. **BusinessOccupations** — Street vendors, markets, related regulations.

Modules import the Core and can be developed independently then integrated. All core and sample modules provide Persian translations for entities and object properties to support local use.

## 4. Pipeline Architecture

The pipeline is designed to be **workflow-oriented** (can be orchestrated with tools like Apache Airflow, Prefect, or custom Python) and **modular** (ontology modules map to data domains).

```mermaid
graph TD
    subgraph Sources
        RT[Real-time Sources<br/>GPS, IoT Sensors, APIs, Overpass API]
        ST[Static Sources<br/>Reports, Excel, Legacy DBs, PDFs]
        VGI[VGI / OSM<br/>Base Maps & Layers]
        OFF[Official GIS Layers]
    end

    subgraph Ingestion & Transformation
        ING[Ingestion Layer<br/>Connectors / Listeners]
        TRANS[Transformation & Enrichment<br/>Mapping, Geocoding, Entity Resolution<br/>AI-assisted Alignment]
        PROV[Provenance Capture<br/>PROV-O]
    end

    subgraph Ontology & KG
        OWL[Modular OWL Ontology<br/>Core + Domain Modules]
        MAP[R2RML / Direct Mapping / LLM Mapping]
        KG[Knowledge Graph<br/>RDF Triple Store<br/>e.g. GraphDB, Stardog, RDF4J]
    end

    subgraph Consumption
        SPARQL[SPARQL / GeoSPARQL Endpoint]
        AGENTS[AI Agents]
        GRAG[Graph RAG]
        VIZ[Map-based Visualizations<br/>Leaflet / MapLibre + GeoJSON]
    end

    RT --> ING
    ST --> ING
    VGI --> ING
    OFF --> ING
    ING --> TRANS
    TRANS --> PROV
    TRANS --> MAP
    OWL --> MAP
    MAP --> KG
    KG --> SPARQL
    SPARQL --> AGENTS
    SPARQL --> GRAG
    SPARQL --> VIZ
```

### Pipeline Stages
1. **Ingestion**: Connectors for real-time (Kafka/MQTT/APIs) and batch (files, DB dumps).
2. **Transformation & Enrichment**: Schema mapping, spatial enrichment (geocoding, snapping to OSM), entity resolution, quality scoring. AI agents can assist in ambiguous mappings.
3. **Ontology Mapping**: R2RML for structured sources; LLM/agent-assisted for unstructured; direct RDF generation for OSM via LinkedGeoData-style pipelines.
4. **KG Population & Reasoning**: Load into triple store; optional OWL/SWRL reasoning or SHACL validation.
5. **Access**: SPARQL/GeoSPARQL for queries; Graph RAG for natural language; agents for automated monitoring/alerts; map visualizations consuming GeoJSON from queries.

## 5. GIS, VGI (OSM), and Spatial Integration

- **Base Map & Layers**: Prefer OSM as the foundational spatial reference (roads, buildings, land use, points of interest). Use LinkedGeoData or equivalent RDF conversion of OSM extracts for Tehran.
- **Alignment**: Map ontology classes to OSM tags (e.g., `amenity=waste_basket` → `tus:WasteBin`; `highway=*` → `tus:RoadSegment`).
- **GeoSPARQL**: All features carry WKT/GeoJSON geometries. Support topological queries (`geo:sfWithin`, `geo:sfIntersects`, etc.).
- **Official Layers**: Overlay or link municipal GIS (districts, official routes, restricted areas) via same spatial predicates.
- **VGI Emphasis**: Encourage or ingest community updates (OSM edits, citizen reports) with provenance. This improves coverage for dynamic elements like temporary barriers or new waste points.

## 6. AI Agents and Graph RAG Flexibility

The architecture is deliberately agent-friendly:

- **Graph RAG**: Use the KG as retrieval source for LLMs. Agents can answer questions like “Which road segments in District 5 have pending cleaning and nearby barriers?” by retrieving subgraphs + generating map visualizations.
- **AI Agents**:
  - Data enrichment agents (suggest ontology mappings, detect anomalies).
  - Monitoring agents (real-time alerts on bin fill levels or barrier placements).
  - Visualization agents (generate interactive maps or reports from SPARQL results).
- **Implementation options**: LangChain/LlamaIndex with SPARQL tools, custom agents using RDFLib + LLM APIs, or frameworks supporting tool use over SPARQL endpoints.

## 7. Sample Ontology Fragments

See the `ontology/` directory for full Turtle files. Below is a condensed core sample.

```turtle
@prefix tus: <http://data.example.org/ontology/tehran-urban-services#> .
@prefix geo: <http://www.opengis.net/ont/geosparql#> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

tus:UrbanFeature a owl:Class ;
    rdfs:subClassOf geo:Feature ;
    rdfs:label "Urban Feature"@en , "عارضه شهری"@fa .

tus:WasteBin a owl:Class ;
    rdfs:subClassOf tus:UrbanFeature ;
    rdfs:label "Waste Bin"@en , "مخزن پسماند"@fa .

tus:RoadSegment a owl:Class ;
    rdfs:subClassOf tus:UrbanFeature ;
    rdfs:label "Road Segment"@en .

tus:Barrier a owl:Class ;
    rdfs:subClassOf tus:UrbanFeature ;
    rdfs:label "Barrier / Road Block"@en , "سد معبر"@fa .

tus:ServiceProcess a owl:Class ;
    rdfs:label "Service Process"@en .

tus:hasGeometry a owl:ObjectProperty ;
    rdfs:subPropertyOf geo:hasGeometry .

# Example instance pattern
# :bin-123 a tus:WasteBin ;
#     tus:hasGeometry [ a geo:Geometry ; geo:asWKT "POINT(51.389 35.689)"^^geo:wktLiteral ] ;
#     tus:locatedIn :district-5 .
```

Additional samples are provided in `ontology/tus-core.ttl` and domain modules.

## 8. Sample Queries and Visualizations

Example GeoSPARQL (conceptual):

```sparql
PREFIX tus: <http://data.example.org/ontology/tehran-urban-services#>
PREFIX geo: <http://www.opengis.net/ont/geosparql#>

SELECT ?feature ?wkt ?type
WHERE {
  ?feature a ?type ;
           geo:hasGeometry/geo:asWKT ?wkt .
  FILTER(CONTAINS(STR(?type), "Waste") || CONTAINS(STR(?type), "Barrier"))
  # Spatial filter example: within a district polygon
}
```

Map visualizations can be generated by exporting query results as GeoJSON and rendering with Leaflet, MapLibre GL, or Kepler.gl. Agents can dynamically create such layers.

## 9. Implementation Recommendations & Roadmap

1. **Phase 0**: Stakeholder workshops to refine competency questions and core concepts.
2. **Phase 1**: Develop Core ontology + GeoSPARQL alignment; pilot with OSM extract of Tehran + one static dataset (e.g., waste bin locations).
3. **Phase 2**: Add WasteManagement and RoadAndBarrier modules; implement basic pipeline (Python + RDFLib or Ontop for virtual KG).
4. **Phase 3**: Integrate real-time sources; add AI agent/Graph RAG layer; build dashboard visualizations.
5. **Phase 4**: Full modular expansion, SHACL validation, public SPARQL endpoint, community VGI feedback loop.

**Technology Stack Suggestions**:
- Ontology: Protégé + OWL
- Triple Store: GraphDB, Apache Jena Fuseki, or Ontop (virtual)
- Pipeline: Python (RDFLib, Pandas, GeoPandas), Airflow
- Spatial: PostGIS + GeoSPARQL support, OSM extracts (osm2pgsql / LinkedGeoData style)
- AI: LangChain + SPARQL tool, or custom Graph RAG

## 11. OSM Sync Example and Public/Private Data Separation

A practical example of keeping a regional OSM extract (e.g. District 5 of Tehran) in sync via the Overpass API and mapping it to the ontology is provided in:

- `examples/osm_overpass_to_rdf.py` — Python script that queries Overpass for relevant features (waste bins, highways, barriers) inside the official District 5 relation (ID 6729507) and emits sample Turtle RDF typed with `tus:` classes.
- `ontology/alignments/lgd-osm-mappings.ttl` — Sample SKOS/OWL alignments between `tus:` classes and illustrative LinkedGeoData / OSM-derived classes.
- `diagrams/ontology-mermaid.md` — Mermaid diagrams of the class hierarchy, public-vs-private merge pattern, and sync pipeline.
- `docs/lgd-alignment-notes.md` — Guidance on which LinkedGeoData / OSM-derived concepts are useful to align with or borrow patterns from, and why direct inheritance is usually less desirable than alignment.

**Architecture idea**: The ontology acts as the shared schema. Public OSM/LGD data lives in one named graph; private municipal data (readiness plans, internal sensors, contractor tasks) lives in another. Both are typed against the same `tus:` classes (and `geo:Feature`), so SPARQL/GeoSPARQL queries, agents, and visualizations can seamlessly merge them while keeping the data sources distinct and updatable.

---

## Repository Structure

```
/
├── README.md                 # This assessment report
├── ontology/
│   ├── tus-core.ttl          # Core abstract ontology (bilingual labels)
│   ├── waste-management.ttl  # Sample domain module
│   ├── road-barrier.ttl      # Sample domain module
│   └── weather-logistics.ttl # Sample: rainy/snowy logistical readiness, water accumulation, snow removal
├── samples/
│   └── sample-queries.sparql
├── diagrams/                 # Optional exported diagrams
└── LICENSE
```

**Next Steps**: Clone, open in Protégé, load sample Turtle, experiment with SPARQL, and extend modules based on specific competency questions from the municipality.

For questions or contributions, open issues in the repository.
