# Tehran Urban Services Ontology (`tlgd:`) & Semantic ETL Platform

> **An OWL-compliant, LinkedGeoData-inspired Knowledge Management & Monitoring Framework for Urban Maintenance in Tehran Municipality**

[![Ontology](https://img.shields.io/badge/Standard-OWL%202%20%7C%20GeoSPARQL%20%7C%20PROV--O-blue)](#ontology-standards)
[![Languages](https://img.shields.io/badge/Bilingual-English%20%2F%20فارسی-green)](#bilingual-support)
[![License Separation](https://img.shields.io/badge/Data%20Governance-ODbL%20Isolated%20from%20Municipal-orange)](#data-governance--isolation)

<!-- =========================================================================
     PLACEHOLDER: Insert Gemini Notebook Infographic & Presentation Slides Here
     Example:
     ![Architecture Infographic](docs/assets/tehran-lgd-infographic.png)
     [View Executive Presentation Slides (PDF)](docs/assets/presentation-slides.pdf)
     ========================================================================= -->

---

## 1. Executive Summary & Vision

Urban management and maintenance in megacities like Tehran suffer from **data fragmentation**: road inventories, drainage networks, street furniture, contractor logs, and citizen reports (e.g., *137* intake) live in disconnected silos with incompatible schemas. 

This project proposes an **ontology-based, OWL-compliant Urban Services framework** that serves as a **semantic integration and monitoring layer**—not a replacement for existing municipal GIS/CAD systems. It combines:

1. **A Formal Urban Ontology (`tlgd:`):** Bilingual (`@en` / `@fa`), OWL-compliant modeling of granular urban assets, maintenance activities, administrative boundaries (`admin_level` / Districts 1–22 / *Mahalleh*), and W3C PROV-O revision history.
2. **A Modular State-Machine ETL Pipeline:** An isolated, extendable orchestration workflow using multiple connectors to harvest **structured, semi-structured, and unstructured data**.
3. **Strict OSM-Compatible Data Isolation:** Continuous synchronization with public **OpenStreetMap (OSM)** diffs (ODbL) while keeping **proprietary municipal data strictly separated** in isolated named graphs—merged only inside a controlled **Data Enrichment & Integration Module** for exact observation, monitoring, and materialization to dashboards.

---

## 2. Why OpenStreetMap & VGI Workflows? (Architectural Inspiration)

OpenStreetMap (OSM) is one of the most successful **Volunteered Geographic Information (VGI)** and distributed knowledge-management systems in history. Rather than imposing a rigid, centralized database lock-in, OSM thrives because of three core principles that this platform adapts for **municipal knowledge management**:

| OSM / VGI Principle | How It Works in OSM | How We Adapt It for Tehran Municipality |
| :--- | :--- | :--- |
| **Flexible Primitive + Tag Model** | Simple geometry primitives (`node`, `way`, `relation`) enriched with open `key=value` tags. | Keep private municipal schemas flexible and **OSM-compatible**, mapping domain-specific tags cleanly into formal `tlgd:` OWL classes. |
| **Changeset-Based Provenance** | Every edit is grouped into a `changeset` with `version`, `timestamp`, and `uid`. | Every municipal inspection, 137 report, repair work order, or OSM diff produces an immutable `prov:Entity` revision linked to a `prov:Activity`. |
| **Continuous Incremental Diffs** | Minutely/hourly `.osc` replication feeds keep global mirrors live without full reloads. | Our state-machine pipeline applies incremental deltas to named graphs (`osmgraph:history`, `osmgraph:current`), enabling near-real-time monitoring. |

By pairing OSM's battle-tested **change-tracking workflow** with **LinkedGeoData (LGD)** semantic lifting, Tehran Municipality gains a living, auditable **Urban Knowledge Graph** where every asset state and maintenance decision is traceable.

---

## 3. System Architecture: Modular State-Machine ETL Pipeline

The platform orchestrates multi-source harvesting, semantic enrichment, reconciliation, and visualization as a deterministic, fault-tolerant state machine:

```mermaid
flowchart TD
    %% 1. Data Sources
    subgraph Sources ["1. Multi-Source Data Connectors"]
        OSM["OSM Snapshot & Minutely Diffs (.osc)\n[Public / ODbL]"]
        STR["Structured Municipal Feeds\n(Asset Registers, Work Orders, SCADA)"]
        SEM["Semi-Structured Feeds\n(GeoJSON, Shapefiles, Contractor CSVs)"]
        UNS["Unstructured Feeds\n(137 Citizen Reports, Field Notes, PDFs)"]
    end

    %% Declarative Config
    YAML["mappings/osm-tags-to-tlgd.yaml\n• Tag -> tlgd: OWL Class\n• lgdo: Alignments\n• Expected Geometry Rules\n• Persian NLP Synonyms (alt_labels_fa)"]

    %% 2. State Machine ETL
    subgraph Pipeline ["2. Modular State-Machine ETL Pipeline"]
        HARV["State: HARVEST & VALIDATE\n(admin_level Scoped)"]
        ENRICH["State: ENRICH & LIFT\n(LinkedGeoData + YAML Engine)"]
        RECON["State: RECONCILE & INTEGRATE\n(Spatial + Semantic Matching)"]
        MAT["State: MATERIALIZE\n(Monitoring Views & KPIs)"]
    end

    %% 3. Isolated Named Graphs
    subgraph Store ["3. RDF Quad Store (Isolated Named Graphs)"]
        HIST["osmgraph:history\n(Immutable PROV-O Revisions)"]
        CURR["osmgraph:current\n(Live OSM Feature View)"]
        PRIV["graph:municipal/*\n(Private Domain Assets & Work Orders)"]
        CONF["graph:conflicts\n(Steward Review Queue)"]
    end

    %% 4. Visualization
    subgraph Serving ["4. Observation & Visualization"]
        VIZ["Map-Based Monitoring & Dashboards\n(PostGIS / GeoSPARQL / Vector Tiles)"]
    end

    %% Flow
    OSM --> HARV
    STR --> HARV
    SEM --> HARV
    UNS --> HARV

    HARV --> ENRICH
    YAML -. "Rules & Alignments" .-> ENRICH
    YAML -. "Persian Synonyms" .-> ENRICH

    ENRICH --> HIST
    ENRICH --> CURR
    ENRICH --> PRIV

    CURR --> RECON
    PRIV --> RECON

    RECON -- "High Confidence" --> MAT
    RECON -- "Conflict / Uncertain" --> CONF
    CONF -. "Human Approval" .-> MAT

    MAT --> VIZ
```

### Key Pipeline States
1. **Harvest & Validate:** Connectors ingest snapshots (scoped by `admin_level`), `.osc` diffs, municipal databases, and Persian free-text reports into isolated landing zones.
2. **Enrich & Lift:** Applies **LinkedGeoData (`lgdo:`)** semantics and **`mappings/osm-tags-to-tlgd.yaml`** to classify elements, validate geometries, and extract candidate asset mentions from Persian text.
3. **Reconcile & Integrate:** Matches OSM features against private municipal records using spatial proximity, geometry compatibility, and semantic equivalence. High-confidence matches link via `tlgd:correspondsToOsm`; uncertain matches route to a **Steward Review Queue** (`graph:conflicts`)—never silent overwrites.
4. **Materialize & Serve:** Generates materialized views by District (`1–22`), *Mahalleh*, asset class, and SLA status to power **exact observation, monitoring, and map-based visualization**.

---

## 4. Deep Dive: The Data Enrichment Module & `osm-tags-to-tlgd.yaml`

In traditional GIS pipelines, tag-translation rules are buried inside procedural code. In this architecture, **`mappings/osm-tags-to-tlgd.yaml`** is the **declarative semantic engine** used by the **Data Enrichment & Integration Module** to perform four essential functions:

1. **OWL Classification & LGD Lifting:** Translates raw OSM `key=value` pairs (e.g., `man_made=qanat`, `highway=crossing`, `man_made=manhole`) into strongly typed **`tlgd:` OWL classes** (`tlgd:QanatSegment`, `tlgd:Crosswalk`, `tlgd:ManholeCover`) while maintaining upstream `lgdo:` alignments.
2. **Geometry Contract Enforcement:** Declares valid `geometry_types` (`point`, `linestring`, `polygon`, `multipolygon`) per asset class so malformed OSM or contractor deliveries are quarantined immediately.
3. **Bilingual Normalization & Persian NLP Extraction:** Attaches standardized English (`label_en`), Persian (`label_fa`), and colloquial Persian synonyms (`alt_labels_fa`, such as `نهر`, `جوب`, `کانیوو` for storm drains; `پله مترو` for metro entrances). The **unstructured data collector** reuses these exact synonym lists to tag free-text *137* citizen complaints and link them directly to physical urban assets.
4. **Administrative Boundary Scoping:** Distinguishes `tlgd:MunicipalityDistrict` from `tlgd:Neighborhood` using `boundary=administrative` and `admin_level` tags.

---

## 5. Ontology Standards & Bilingual Support

The core ontology (`ontology/tlgd-core.ttl`) aligns with W3C and OGC standards:

* **OWL 2 & RDFS:** Formal class hierarchy for urban assets, maintenance tasks, inspections, and conflict records.
* **OGC GeoSPARQL (`geo:`):** Standardized WKT geometry serialization (`geo:asWKT`) and spatial predicates.
* **W3C PROV-O (`prov:`):** Full auditability linking `prov:Entity` (asset revisions `vN`), `prov:Activity` (`Changeset`, `FieldInspection`, `MaintenanceTask`), and `prov:Agent` (`Contributor`, municipal departments, contractors).
* **Bilingual (`@en` / `@fa`):** Every class and property carries English and Persian labels for seamless integration into municipal BI dashboards and Persian search interfaces.

---

## 6. Repository Structure

```text
tehran-urban-services/
├── README.md                          # Executive overview & architecture (this document)
├── ontology/
│   └── tlgd-core.ttl                  # Core OWL ontology with @en / @fa labels
├── mappings/
│   └── osm-tags-to-tlgd.yaml          # Declarative tag-to-class, geometry, & NLP synonym rules
├── pipeline/
│   └── apply_current_delta.sparql     # SPARQL 1.1 Update for live vs. history reconciliation
├── examples/
│   ├── osm-prov-mapping.ttl           # Node, way, relation, and changeset PROV-O example
│   ├── sample-diff.osc                # Sample OSM minutely diff XML
│   ├── sample-deltas.trig             # Named-graph quad delta output
│   └── tehran-asset-sample.ttl        # Storm drain, 137 citizen report, & work-order sample
└── docs/
    ├── 01-lgd-ontology-overview.md    # LinkedGeoData technical foundation
    ├── 02-rdf-prov-mapping.md         # RDF & PROV-O revision modeling
    ├── 03-minutely-diff-pipeline.md   # Incremental .osc -> TriG delta ingestion
    └── 04-tehran-proposal-and-roadmap.md # Pilot scope & municipality roadmap
```

---

## 7. Data Governance & Licensing Isolation

To ensure legal compliance and operational safety for Tehran Municipality:
* **Public / ODbL Zone:** `osmgraph:history`, `osmgraph:current`, and `osmgraph:changeset/*` hold OSM-derived triples.
* **Private / Municipal Zone:** `graph:municipal/*` holds internal asset registers, *137* complaints, contractor SLAs, and inspection logs.
* **Controlled Integration:** Only explicitly reconciled outputs and aggregated monitoring KPIs are materialized to public or executive dashboards.

---

## 8. Roadmap & Next Steps

- [x] Bilingual core OWL scaffolding (`ontology/tlgd-core.ttl`)
- [x] Declarative YAML mapping with Persian NLP synonyms (`mappings/osm-tags-to-tlgd.yaml`)
- [x] Named-graph PROV-O delta examples & SPARQL reconciliation update
- [ ] Add Gemini Notebook executive slides & architecture infographic (`docs/assets/`)
- [ ] Implement streaming Python `.osc` → TriG emitter (`pipeline/osc_to_trig.py`)
- [ ] Add SHACL validation shapes (`pyshacl`) & GitHub Actions CI checks
- [ ] Launch pilot in 1–2 Tehran districts covering street lighting, storm drains, and crosswalks