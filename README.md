# Tehran Urban Services: Ontology-Based Pipeline for Municipality Management

## Executive Summary

This proposal presents a **modular, workflow-driven OWL ontology pipeline** tailored to the Deputy Minister of Urban Services and Environment of Tehran Municipality. The system integrates heterogeneous legacy data (real-time sensor/IoT streams, static reports, legacy databases) with Volunteered Geographic Information (VGI) such as OpenStreetMap (OSM) to enable GIS-centric urban services management.

**Core Architecture**: A modular OWL ontology (`tus:`) with abstract core concepts that can be extended through domain-specific modules. The pipeline employs a modular state machine architecture with multiple connectors orchestrated to gather structured and unstructured data, synchronized with OSM data while keeping domain-related private data separate but compatible for joint querying.

**Key Benefits**:
- Improved semantic interoperability across municipal services
- Better decision support for city maintenance operations
- FAIR/LOUD principles compliance for urban data
- Future-proofing for smart city applications and AI agents
- Native support for Graph RAG and map-based visualizations

**Technology Stack**: Protégé + OWL for ontology design, GraphDB/Jena Fuseki/Ontop for triple stores, Python (RDFLib, Pandas, GeoPandas) for pipeline orchestration, Airflow for workflow management, PostGIS + GeoSPARQL for spatial queries.

---

## 1. Ontology Architecture (`tus:`)

The Tehran Urban Services ontology follows a modular design pattern with a core foundation and domain-specific extensions. The base IRI is `http://data.example.org/ontology_tehran_urban_services#`.

### Core & Structural Layer

- **Entity Revision Layer**: `prov:Entity` revisions, `prov:Activity` (`Changeset`, `InspectionActivity`, `RepairWorkOrder`), `prov:Agent`, and `geo:hasGeometry`.
- **Administrative Hierarchy Layer**: `AdminBoundary`, `MunicipalityDistrict` (Districts 1-22), and `Neighborhood` (`Mahalleh`), scoped by `admin_level`.
- **Granular Domain Entities**: Transport & street furniture (`PavementSegment`, `Sidewalk`, `Crosswalk`, `SpeedHump`, `StreetLight`, `TrafficSignal`, `BusStopShelter`, `MetroEntrance`), drainage & utilities (`StormDrain`, `ManholeCover`, `QanatSegment`), and public realm (`ParkParcel`, `StreetTree`, `WasteContainer`).

### Module Structure

The ontology is organized into importable modules, all importing the Core:

1. **Core** (`tus-core`) — Abstract entities, spatial, temporal, provenance
2. **WasteManagement** — Bins, collection routes, trucks, processing plants, waste types
3. **RoadAndBarrier** — Road segments, cleaning status, barriers (temporary/permanent), surface condition
4. **WeatherLogistics** — Logistical readiness under rainy and snowy weather conditions
5. **GreenSpace** — Parks, trees, irrigation
6. **Environmental** — Pollution sensors, air/water quality
7. **BusinessOccupations** — Street vendors, markets, related regulations

All modules provide bilingual (English/Persian) labels and comments to support local use.

### Alignment with LinkedGeoData (LGD)

**Recommendation**: Do **not** make core classes direct subclasses of specific LGD classes (because LGD class IRIs and hierarchy can change with tag mappings). Instead:

1. Keep `tus:UrbanFeature` ⊑ `geo:Feature` (shared spatial foundation).
2. Use **alignment** (SKOS closeMatch, owl:equivalentClass where stable, or SSSOM mappings) to LGD/OSM-derived classes.
3. Optionally create thin bridging classes for specific features.

The `tlgd:` namespace (`https://w3id.org/tehran-lgd/ontology#`) provides a LinkedGeoData-derived ontology that can be imported for additional class patterns, but our core classes remain independent for stability.

### Key Properties

| Property | Domain | Range | Description |
|----------|--------|-------|-------------|
| `tlgd:adminLevel` | AdminBoundary | `xsd:integer` | OSM admin_level |
| `tlgd:municipalityCode` | AdminBoundary | `xsd:string` | Municipality code |
| `tlgd:osmId` | OsmPrimitiveRevision | `xsd:long` | OSM ID |
| `tlgd:version` | OsmPrimitiveRevision | `xsd:integer` | Version |
| `tlgd:changesetId` | Changeset | `xsd:long` | Changeset ID |
| `tlgd:uid` | Contributor | `xsd:long` | User ID |
| `tlgd:inAdminBoundary` | MunicipalAsset | AdminBoundary | in Administrative Boundary |
| `tlgd:correspondsToOsm` | MunicipalAsset | OsmPrimitiveRevision | corresponds to OSM revision |
| `tlgd:reconciliationConfidence` | ReconciliationLink | `xsd:decimal` | reconciliation confidence |
| `tlgd:affectsAsset` | CitizenReport | MunicipalAsset | affects asset |
| `tlgd:slaDueAt` | MaintenanceTask | `xsd:dateTime` | SLA due at |

### Bilingual Labeling

All core and sample modules provide **English** and **Persian (Farsi)** labels on classes and properties to support local use.

---

## 2. Pipeline Architecture: Modular State Machine Design

The pipeline is designed as a **workflow-oriented modular state machine** that can be orchestrated with tools like Apache Airflow, Prefect, or custom Python. It follows a multi-collector ETL architecture where each module is responsible for enriching data based on LinkedGeoData ontology and mapping based on `osm-tags-to-tlgd.yaml`.

### Data Flow Overview

```mermaid
graph TD
    subgraph Sources ["1. Data Sources"]
        RT[Real-time Sources<br/>GPS, IoT Sensors, APIs, Overpass API]
        ST[Static Sources<br/>Reports, Excel, Legacy DBs, PDFs]
        VGI[VGI / OSM<br/>Base Maps & Layers]
        OFF[Official GIS Layers]
    end

    subgraph Ingestion & Transformation ["2. Isolated ETL & Semantic Lifting"]
        HARV["OSM Diff Harvester<br/>(admin_level Scoped)"]
        LIFT["Tag-Lifting & Geometry QA\n(Applies YAML Rules)"]
        COLL["Multi-Collector NLP / CSV Adapters\n(Uses alt_labels_fa Synonyms)"]
    end

    subgraph Ontology & KG ["3. Modular OWL Ontology & KG"]
        OWL[tus: Modular Ontology<br/>Core + Domain Modules]
        MAP[R2RML / Direct Mapping / LLM Mapping]
        KG[Knowledge Graph<br/>RDF Triple Store]
    end

    subgraph Consumption ["4. Access & Visualization"]
        SPARQL[SPARQL / GeoSPARQL Endpoint]
        AGENTS[AI Agents]
        GRAG[Graph RAG]
        VIZ[Map-based Visualizations<br/>Leaflet / MapLibre + GeoJSON]
    end

    RT --> HARV
    ST --> COLL
    VGI --> HARV
    OFF --> COLL
    HARV --> LIFT
    COLL --> LIFT
    YAML -. "Class & Geometry Rules" .-> LIFT
    YAML -. "Persian Synonyms (SKOS)" .-> COLL
    LIFT --> MAP
    OWL --> MAP
    MAP --> KG
    KG --> SPARQL
    SPARQL --> AGENTS
    SPARQL --> GRAG
    SPARQL --> VIZ
```

### Pipeline Stages

1. **Ingestion**: Connectors for real-time (Kafka/MQTT/APIs) and batch (files, DB dumps) across structured, semi-structured, and unstructured zones.
2. **Transformation & Enrichment**: Schema mapping, spatial enrichment (geocoding, snapping to OSM), entity resolution, quality scoring. AI agents assist in ambiguous mappings.
3. **Ontology Mapping**: R2RML for structured sources; LLM/agent-assisted for unstructured; direct RDF generation for OSM via LinkedGeoData-style pipelines using `osm-tags-to-tlgd.yaml` mappings.
4. **KG Population & Reasoning**: Load into triple store; optional OWL/SWRL reasoning or SHACL validation.
5. **Access**: SPARQL/GeoSPARQL for queries; Graph RAG for natural language; agents for automated monitoring/alerts; map visualizations consuming GeoJSON from queries.

### Named Graphs for Data Separation

The pipeline uses named graphs to maintain separation between public and private data while enabling unified querying:

| Named Graph | Role | Mutability |
|-------------|------|------------|
| `osmgraph:current` | Live feature view (`osm:currentRevision` links to latest `vN` or tombstone). | Mutable via diff `DELETE` / `INSERT` |
| `osmgraph:history` | Immutable `prov:Entity` revisions (`node/100/v3`, `way/200/v5`, etc.) and `prov:wasRevisionOf` chains. | Append-only |
| `osmgraph:changeset/<id>` | Changeset `prov:Activity`, `prov:Agent` links, and diff-level `prov:Entity` delta records. | Append-only |
| `graph:candidates` | Unverified Municipal & 137 triples. | Mutable |

**Architecture Idea**: The ontology acts as the shared schema. Public OSM/LGD data lives in one named graph; private municipal data (readiness plans, internal sensors, contractor tasks) lives in another. Both are typed against the same `tus:` classes (and `geo:Feature`), so SPARQL/GeoSPARQL queries, agents, and visualizations can seamlessly merge them while keeping the data sources distinct and updatable.

---

## 3. Role of `mappings/osm-tags-to-tlgd.yaml` in the Pipeline

The `osm-tags-to-tlgd.yaml` file acts as the **declarative bridge** between raw OpenStreetMap key-value tags and the semantic **Tehran Urban Ontology (`tus:`)**. Its role is clearly defined as performing four critical functions:

### 1. Semantic Lifting (Classification)
Maps raw OSM tags (e.g., `man_made=manhole`, `highway=crossing`, `man_made=qanat`) to strongly typed `tus:` OWL classes (e.g., `tus:ManholeCover`, `tus:Crosswalk`, `tus:QanatSegment`) alongside upstream `lgdo:` alignments where applicable.

### 2. Geometry Validation Gate
Declares expected `geometry_types` (e.g., `point`, `linestring`, `polygon`, `multipolygon`) per tag combination so the ingestion pipeline can flag or quarantine invalid OSM geometries before they enter the enriched graph.

### 3. Bilingual Labeling & NLP Enrichment
Provides normalized English (`label_en`), Persian (`label_fa`), and colloquial Persian synonyms (`alt_labels_fa`, such as `نهر`, `جوب`, `کانیوو` for storm drains). The **unstructured collector** (for 137-style citizen complaints and field notes) reuses these exact synonym lists to link free-text Persian defect reports to candidate `tus:` asset classes.

### 4. Admin-Level Scoping
Guides boundary handling (`boundary=administrative`) so the harvester distinguishes `tus:MunicipalityDistrict` (Regions 1–22) from `tus:Neighborhood` (*Mahalleh*) using `admin_level` metadata.

### Pipeline Integration Point

```mermaid
flowchart TD
    %% External Sources
    subgraph Sources ["1. Data Sources"]
        OSM["OSM Snapshot & Minutely Diffs (.osc)"]
        MUN["Municipal Asset Registers (Structured)"]
        NLP["137 Citizen Reports & Field Notes (Persian Text)"]
    end

    %% Declarative Config
    YAML["mappings/osm-tags-to-tlgd.yaml\n• Tag -> tus: Class\n• lgdo: Alignments\n• Expected Geometry\n• Persian alt_labels_fa"]

    %% ETL & Lifting
    subgraph ETL ["2. Isolated ETL & Semantic Lifting"]
        HARV["OSM Diff Harvester\n(admin_level Scoped)"]
        LIFT["Tag-Lifting & Geometry QA\n(Applies YAML Rules)"]
        COLL["Multi-Collector NLP / CSV Adapters\n(Uses alt_labels_fa Synonyms)"]
    end

    %% Triple Store Named Graphs
    subgraph Graphs ["3. RDF Quad Store (Named Graphs)"]
        HIST["osmgraph:history\n(Immutable PROV-O Revisions vN)"]
        CHG["osmgraph:changeset/<id>\n(prov:Activity & Delta Manifest)"]
        CURR["osmgraph:current\n(Live OSM Feature View)"]
        CAND["graph:candidates\n(Unverified Municipal & 137 Triples)"]
    end

    %% Reconciliation & Serving
    subgraph Rec ["4. Reconciliation & Serving"]
        MATCH["Entity Resolution Engine\n(Spatial + Semantic + Confidence Score)"]
        CONF["Conflict / Steward Review Queue"]
        SERV["PostGIS / GeoSPARQL & Vector Tiles\n(District / Mahalleh Dashboards)"]
    end

    %% Edges
    OSM --> HARV
    MUN --> COLL
    NLP --> COLL
    HARV --> LIFT
    COLL --> LIFT
    YAML -. "Class & Geometry Rules" .-> LIFT
    YAML -. "Persian Synonyms (SKOS)" .-> COLL
    LIFT --> HIST
    LIFT --> CHG
    HIST --> CURR
    COLL --> CAND
    CURR --> MATCH
    CAND --> MATCH
    MATCH -- "High Confidence" --> SERV
    MATCH -- "Uncertain / Conflict" --> CONF
    CONF -. "Steward Approval" .-> SERV
```

---

## 4. GIS, VGI (OSM), and Spatial Integration

- **Base Map & Layers**: Prefer OSM as the foundational spatial reference (roads, buildings, land use, points of interest). Use LinkedGeoData or equivalent RDF conversion of OSM extracts for Tehran.
- **Alignment**: Map ontology classes to OSM tags (e.g., `amenity=waste_basket` → `tus:WasteBin`; `highway=*` → `tus:RoadSegment`).
- **GeoSPARQL**: All features carry WKT/GeoJSON geometries. Support topological queries (`geo:sfWithin`, `geo:sfIntersects`, etc.).
- **Official Layers**: Overlay or link municipal GIS (districts, official routes, restricted areas) via same spatial predicates.
- **VGI Emphasis**: Encourage or ingest community updates (OSM edits, citizen reports) with provenance. This improves coverage for dynamic elements like temporary barriers or new waste points.

---

## 5. AI Agents and Graph RAG Flexibility

The architecture is deliberately agent-friendly:

- **Graph RAG**: Use the KG as retrieval source for LLMs. Agents can answer questions like "Which road segments in District 5 have pending cleaning and nearby barriers?" by retrieving subgraphs + generating map visualizations.
- **AI Agents**:
  - Data enrichment agents (suggest ontology mappings, detect anomalies).
  - Monitoring agents (real-time alerts on bin fill levels or barrier placements).
  - Visualization agents (generate interactive maps or reports from SPARQL results).
- **Implementation options**: LangChain/LlamaIndex with SPARQL tools, custom agents using RDFLib + LLM APIs, or frameworks supporting tool use over SPARQL endpoints.

---

## 6. Sample Ontology Fragments

See the `ontology/` directory for full Turtle files. Below is a condensed core sample.

```turtle
@prefix tus: <http://data.example.org/ontology_tehran_urban_services#> .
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

---

## 7. Sample Queries and Visualizations

### GeoSPARQL (conceptual):

```sparql
PREFIX tus: <http://data.example.org/ontology_tehran_urban_services#>
PREFIX geo: <http://www.opengis.net/ont/geosparql#>

SELECT ?feature ?wkt ?type
WHERE {
  ?feature a ?type ;
           geo:hasGeometry/geo:asWKT ?wkt .
  FILTER(CONTAINS(STR(?type), "Waste") || CONTAINS(STR(?type), "Barrier"))
  # Spatial filter example: within a district polygon
}
```

Map visualizations can be generated by exporting query results as GeoJSON and rendering with OpenLayer, Leaflet, MapLibre GL, or Kepler.gl. Agents can dynamically create such layers.

---

## 8. Implementation Recommendations & Roadmap

1. **Phase 0**: Stakeholder workshops to refine competency questions and core concepts.
2. **Phase 1**: Develop Core ontology + GeoSPARQL alignment; pilot with OSM extract of Tehran + one static dataset (e.g., waste bin locations).
3. **Phase 2**: Add WasteManagement and RoadAndBarrier modules; implement basic pipeline (Python + RDFLib or Ontop for virtual KG).
4. **Phase 3**: Integrate real-time sources; add AI agent/Graph RAG layer; build dashboard visualizations.
5. **Phase 4**: Full modular expansion, SHACL validation, public SPARQL endpoint, community VGI feedback loop.

### Technology Stack Suggestions:

- Ontology: Protégé + OWL
- Triple Store: GraphDB, Apache Jena Fuseki, or Ontop (virtual)
- Pipeline: Python (RDFLib, Pandas, GeoPandas), Airflow
- Spatial: PostGIS + GeoSPARQL support, OSM extracts (osm2pgsql / LinkedGeoData style)
- AI: LangChain + SPARQL tool, or custom Graph RAG

---

## 9. OSM Sync Example and Public/Private Data Separation

A practical example of keeping a regional OSM extract (e.g. District 5 of Tehran) in sync via the Overpass API and mapping it to the ontology is provided in:

- `examples/osm_overpass_to_rdf.py` — Python script that queries Overpass for relevant features (waste bins, highways, barriers) inside the official District 5 relation (ID 6729507) and emits sample Turtle RDF typed with `tus:` classes.
- `ontology/alignments/lgd-osm-mappings.ttl` — Sample SKOS/OWL alignments between `tus:` classes and illustrative LinkedGeoData / OSM-derived classes.
- `diagrams/ontology-mermaid.md` — Mermaid diagrams of the class hierarchy, public-vs-private merge pattern, and sync pipeline.
- `docs/02-reference.md` — Guidance on which LinkedGeoData / OSM-derived concepts are useful to align with or borrow patterns from, and why direct inheritance is usually less desirable than alignment.

**Architecture idea**: The ontology acts as the shared schema. Public OSM/LGD data lives in one named graph; private municipal data (readiness plans, internal sensors, contractor tasks) lives in another. Both are typed against the same `tus:` classes (and `geo:Feature`), so SPARQL/GeoSPARQL queries, agents, and visualizations can seamlessly merge them while keeping the data sources distinct and updatable.