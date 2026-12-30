# Tehran Urban Services Ontology (`tlgd:`) & Semantic ETL Platform

> **An OWL-compliant, LinkedGeoData-inspired Knowledge Management & Monitoring Framework for Urban Maintenance in Tehran Municipality**

---
## 1. Executive Summary & Vision

Urban management and maintenance in megacities like Tehran suffer from **data fragmentation**: road inventories, drainage networks, street furniture, contractor logs, field evidence (photos, drawings, videos), and citizen reports (e.g., *137* intake) live in disconnected silos with incompatible schemas.

This project proposes an **ontology-based, OWL-compliant Urban Services framework** that serves as a **semantic integration and monitoring layer**—not a replacement for existing municipal GIS/CAD systems. It combines:

1. **A Formal Urban Ontology (`tlgd:`):** Bilingual (`@en` / `@fa`), OWL-compliant modeling of granular urban assets, fine-grained operational activities, **IIIF-backed document & evidence archives**, administrative boundaries (`admin_level` / Districts 1–22 / *Mahalleh*), and W3C PROV-O revision history.

2. **A Modular State-Machine ETL Pipeline:** An isolated, extendable orchestration workflow using multiple connectors to harvest **structured, semi-structured, and unstructured data**.

3. **Strict OSM-Compatible Data Isolation:** Continuous synchronization with public **OpenStreetMap (OSM)** diffs (ODbL) while keeping **proprietary municipal data strictly separated** in isolated named graphs—merged only inside a controlled **Data Enrichment & Integration Module** for exact observation, monitoring, and materialization to dashboards.

---
## 2. Why OpenStreetMap & VGI Workflows? (Architectural Inspiration)

OpenStreetMap (OSM) is one of the most successful **Volunteered Geographic Information (VGI)** and distributed knowledge-management systems in history. Rather than imposing a rigid, centralized database lock-in, OSM thrives because of three core principles that this platform adapts for **municipal knowledge management**:

| OSM / VGI Principle | How It Works in OSM | How We Adapt It for Tehran Municipality | 
| ----- | ----- | ----- | 
| **Flexible Primitive + Tag Model** | Simple geometry primitives (`node`, `way`, `relation`) enriched with open `key=value` tags. | Keep private municipal schemas flexible and **OSM-compatible**, mapping domain-specific tags cleanly into formal `tlgd:` OWL classes. | 
| **Changeset-Based Provenance** | Every edit is grouped into a `changeset` with `version`, `timestamp`, and `uid`. | Every municipal inspection, 137 report, repair work order, or OSM diff produces an immutable `prov:Entity` revision linked to a `prov:Activity`. | 
| **Continuous Incremental Diffs** | Minutely/hourly `.osc` replication feeds keep global mirrors live without full reloads. | Our state-machine pipeline applies incremental deltas to named graphs (`osmgraph:history`, `osmgraph:current`), enabling near-real-time monitoring. | 

By pairing OSM's battle-tested **change-tracking workflow** with **LinkedGeoData (LGD)** semantic lifting, Tehran Municipality gains a living, auditable **Urban Knowledge Graph** where every asset state, document evidence, and maintenance decision is traceable.

![Three layers Architecture](/img/slide4.jpg)
---
## 3. Ontology Architecture & Hierarchy

The `tlgd:` ontology is structured into four interconnected modules rooted in **W3C PROV-O** (`prov:`), **OGC GeoSPARQL** (`geo:`), **LinkedGeoData** (`lgdo:`), and **IIIF Presentation API** (`sc:` / `iiif:`):

```mermaid
classDiagram
    class prov_Entity["prov:Entity"]
    class prov_Activity["prov:Activity"]
    class prov_Agent["prov:Agent"]
    class geo_Feature["geo:Feature"]

    class OsmPrimitiveRevision["tlgd:OsmPrimitiveRevision"]
    class DocumentEvidence["tlgd:DocumentEvidence (مدارک و مستندات)"]
    class ReportDoc["ReportDoc (گزارش)"]
    class Photograph["Photograph (عکس)"]
    class PlanDrawing["PlanDrawing (نقشه و طرح)"]
    class SlideDeck["SlideDeck (ارائه و اسلاید)"]
    class AudioVideo["AudioVideo (صوت و تصویر)"]

    class Changeset["tlgd:Changeset (بسته تغییرات OSM)"]
    class ConstructionActivity["tlgd:ConstructionActivity (عملیات عمرانی)"]
    class ObservationActivity["tlgd:ObservationActivity (عملیات نظارت)"]
    class ResearchActivity["tlgd:ResearchActivity (پژوهش عملیات)"]
    class ReportingActivity["tlgd:ReportingActivity (عملیات آمار و گزارش)"]

    class Contributor["Contributor (مشارکت‌کننده)"]
    class MunicipalDepartment["MunicipalDepartment (واحد / پیمانکار)"]

    class Building["tlgd:Building (ساختمان)"]
    class BuildingStorey["tlgd:BuildingStorey (طبقه ساختمان)"]
    class ShopUnit["tlgd:ShopUnit (واحد تجاری / مغازه)"]
    class ParkParcel["tlgd:ParkParcel (بوستان / فضای سبز)"]
    class PublicServiceFacility["tlgd:PublicServiceFacility (خدمات generales)"]
    class GasStation["tlgd:GasStation (جایگاه سوخت)"]
    class Mosque["tlgd:Mosque (مسجد)"]

    class RoadwaySegment["tlgd:RoadwaySegment (معبر / خیابان)"]
    class BridgeStructure["tlgd:BridgeStructure (پل)"]
    class JunctionNode["tlgd:JunctionNode (تقاطع / گره)"]
    class StreetTree["tlgd:StreetTree (درخت معبر)"]

    %% Entities
    prov_Entity <|-- OsmPrimitiveRevision
    geo_Feature <|-- OsmPrimitiveRevision
    OsmPrimitiveRevision <|-- OsmNodeRevision
    OsmPrimitiveRevision <|-- OsmWayRevision
    OsmPrimitiveRevision <|-- OsmRelationRevision
    OsmPrimitiveRevision <|-- DeletedRevision

    geo_Feature <|-- AdminBoundary
    AdminBoundary <|-- MunicipalityDistrict
    AdminBoundary <|-- Neighborhood

    geo_Feature <|-- MunicipalAsset
    MunicipalAsset <|-- Building
    Building *-- BuildingStorey : hasStorey
    BuildingStorey *-- ShopUnit : containsCommercialUnit
    MunicipalAsset <|-- ParkParcel
    MunicipalAsset <|-- PublicServiceFacility
    PublicServiceFacility <|-- GasStation
    PublicServiceFacility <|-- Mosque
    MunicipalAsset <|-- PavementSegment
    PavementSegment <|-- RoadwaySegment
    MunicipalAsset <|-- BridgeStructure
    MunicipalAsset <|-- JunctionNode
    MunicipalAsset <|-- StormDrain
    MunicipalAsset <|-- StreetLight
    MunicipalAsset <|-- StreetTree
    MunicipalAsset <|-- QanatSegment

    prov_Entity <|-- CitizenReport
    prov_Entity <|-- ConditionAssessment
    prov_Entity <|-- ReconciliationLink
    prov_Entity <|-- ConflictRecord

    %% Documents & IIIF Evidence Archives
    prov_Entity <|-- DocumentEvidence
    DocumentEvidence <|-- ReportDoc
    DocumentEvidence <|-- Photograph
    DocumentEvidence <|-- PlanDrawing
    DocumentEvidence <|-- SlideDeck
    DocumentEvidence <|-- AudioVideo

    %% Fine-Grained Activities
    prov_Activity <|-- Changeset
    prov_Activity <|-- ConstructionActivity
    prov_Activity <|-- ObservationActivity
    prov_Activity <|-- ResearchActivity
    prov_Activity <|-- ReportingActivity

    %% Agents
    prov_Agent <|-- Contributor
    prov_Agent <|-- MunicipalDepartment
```
---
### Fine-Grained Operational Activities (`prov:Activity`)

To accurately reflect municipal operations in Tehran, generic activities are specialized into four distinct domain pillars (alongside OSM `Changeset` activities):

| Ontology Class | Persian Term (`@fa`) | Scope & Municipal Examples | 
| ----- | ----- | ----- | 
| **`tlgd:ConstructionActivity`** | **عملیات عمرانی** | Physical civil works, asphalt paving, sidewalk reconstruction, storm-drain excavation, lighting installation, and repair work orders. | 
| **`tlgd:ObservationActivity`** | **عملیات نظارت** | Field inspections, site monitoring, contractor QA checks, SLA verification, and IoT/CCTV observation runs. | 
| **`tlgd:ResearchActivity`** | **پژوهش عملیات** | Operations research, spatial analytics, root-cause failure modeling, traffic/drainage simulations, and optimization studies. | 
| **`tlgd:ReportingActivity`** | **عملیات آمار و گزارش** | Statistical aggregation, District/Mahalleh KPI rollups, executive dashboard materialization, and periodic compliance reports. | 

### Ontology Extensions: Buildings, Storeys, Shops, Parks & `amenity` Services

To support building-level permitting, commercial unit tracking, and civic facility monitoring in Tehran, the ontology extends `tlgd:MunicipalAsset` with granular classes aligned to OSM `taginfo` usage:

| Ontology Class | Persian Term (`@fa`) | Primary OSM `taginfo` Signals | Modeling & Maintenance Notes | 
| ----- | ----- | ----- | ----- | 
| **`tlgd:Building`** | **ساختمان** | `building=*` (e.g., `yes`, `residential`, `commercial`, `public`) | Footprint polygon/multipolygon (`geo:Feature`); links to municipal parcel/CAD IDs. | 
| **`tlgd:BuildingStorey`** | **طبقه ساختمان** | `building:levels=*`, `level=*` | Discrete vertical slice (`tlgd:storeyNumber`); enables floor-level inspection & fire/safety records. | 
| **`tlgd:ShopUnit`** | **واحد تجاری / مغازه** | `shop=*`, `addr:unit=*`, `level=*` | Retail/service occupancy inside a building or storey; supports business licensing & facade audits. | 
| **`tlgd:ParkParcel`** | **بوستان / فضای سبز** | `leisure=park`, `landuse=meadow` | Green space parcels with irrigation zones, benches, and maintenance contracts. | 
| **`tlgd:PublicServiceFacility`** | **مرکز خدمات publiques** | `amenity=*` (civic/utility services), `office=government` | Superclass for municipal/public service points (clinics, libraries, 137/service centers). | 
| **`tlgd:GasStation`** | **جایگاه سوخت** | `amenity=fuel` (`fuel:octane_95=*`, `fuel:cng=*`) | Fueling stations; tracks safety inspections, dispenser counts, and environmental compliance. | 
| **`tlgd:Mosque`** | **مسجد** | `amenity=place_of_worship` + `religion=muslim` | Religious/community hubs; supports crowd/event logistics, courtyard maintenance, and accessibility checks. | 

### First-Class Differentiation: Bridges, Trees, Roads/Streets & Junctions (`taginfo`)

Authorities often ask why an ontology needs explicit classes instead of relying on flat map layers. Using OSM `taginfo` conventions, `tlgd:` separates **structural engineering**, **ecological assets**, **corridor classes**, and **topological junctions**:

* **Bridges (`tlgd:BridgeStructure`) vs. Roads/Streets (`tlgd:RoadwaySegment`):**

  * In OSM `taginfo`, `bridge=yes` (plus `bridge:structure=*` and `layer=*`) is a **structural modifier** on a way, not a synonym for the road itself.

  * `tlgd:` models the roadway corridor as `tlgd:RoadwaySegment` (`highway=motorway/trunk/primary/secondary/tertiary/residential`) while explicitly minting `tlgd:BridgeStructure` for deck/span inspection, load ratings, expansion joints, and seismic retrofitting—linked via `tlgd:carriesCorridor`.

* **Trees (`tlgd:StreetTree`) vs. Parks (`tlgd:ParkParcel`):**

  * `natural=tree` (with `genus=*`, `species=*`, `leaf_type=*`) represents an **individual living asset** with pruning cycles, health scores, and hazard risk.

  * `tlgd:ParkParcel` (`leisure=park`) represents the **bounded spatial parcel** and its overarching management plan.

* **Roads vs. Streets (`tlgd:RoadwaySegment` / `tlgd:StreetSegment`):**

  * Captures functional hierarchy (`highway=*` values) alongside urban morphology (arterial expressways vs. neighborhood streets with `name` / `addr:street` and sidewalk frontage).

* **Different Junctions (`tlgd:JunctionNode` subclasses):**

  * Differentiates topological and traffic-control nodes using `highway=turning_circle`, `highway=mini_roundabout`, `junction=roundabout` (way/area), `highway=traffic_signals`, `highway=crossing`, and grade-separated `motorway_junction`—allowing maintenance teams to attach signal controllers, crosswalk markings, or queue-sensor telemetry to the exact junction type.

### Evidence & Document Archives (IIIF + RDF Integration)

Urban maintenance generates rich multimedia evidence that should **never** be stored as opaque blobs inside an RDF triple store. Instead, the ontology links **RDF asset and activity graphs** directly to **IIIF (International Image Interoperability Framework)** manifests:

* **Supported Document Types (`tlgd:DocumentEvidence`):**

  * **Reports** (`گزارش`), **Photographs** (`عکس`), **Plans & Drawings** (`نقشه و طرح`), **Slides** (`ارائه و اسلاید`), **Audio & Video** (`صوت و تصویر`).

* **How IIIF Connects to RDF:**

  * Each document/evidence archive item is modeled as a `prov:Entity` in RDF with a `tlgd:hasIIIFManifest` URI pointing to its JSON-LD **IIIF Presentation API 3.0 Manifest**.

  * Using **W3C Web Annotations**, specific regions (e.g., a cracked curb in a field photo, a drain valve in an engineering PDF/drawing, or a timestamp in an inspection video) link directly back to a `tlgd:MunicipalAsset` or `tlgd:ObservationActivity`.

### Core `ObjectProperty` Examples (`rdfs:domain` & `rdfs:range`)

In OWL/RDFS, an **`ObjectProperty`** defines how entities relate to one another. Explicitly declaring **`rdfs:domain`** (the subject class) and **`rdfs:range`** (the object class) enforces semantic discipline across your ETL collectors and enables automated type inference during reasoning.

| Object Property | `rdfs:domain` (Subject) | `rdfs:range` (Object) | Persian Label (`@fa`) | Operational Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `tlgd:inAdminBoundary` | `tlgd:MunicipalAsset` | `tlgd:AdminBoundary` | در محدوده اداری | Assigns every asset to a District, Sub-district, or Neighborhood for rollups and SLA ownership. |
| `tlgd:hasPart` / `tlgd:isPartOf` | `tlgd:Building` | `tlgd:Storey` | شامل / بخشی از | Models vertical building structure (`Building` → `Storey` → `Shop` / unit). |
| `tlgd:correspondsToOsm` | `tlgd:MunicipalAsset` | `tlgd:OsmPrimitiveRevision` | متناظر با نسخه OSM | Links an internal municipal asset to the exact OSM revision (`vN`) it was reconciled against. |
| `tlgd:affectsAsset` | `tlgd:CitizenReport` | `tlgd:MunicipalAsset` | مؤثر بر دارایی | Connects incoming 137 citizen complaints directly to the physical asset record. |
| `tlgd:hasEvidence` | `prov:Entity` or `prov:Activity` | `tlgd:DocumentEvidence` | دارای مدرک/مدرک | Attaches IIIF-backed photos, PDFs, drawings, or videos to reports, assets, or repair activities. |
| `tlgd:executesTask` | `tlgd:ConstructionActivity` | `tlgd:MaintenanceTask` | اجرای دستور کار | Links field execution (`عملیات عمرانی`) to the authorized maintenance work order. |
| `tlgd:evaluatedBy` | `tlgd:MunicipalAsset` | `tlgd:ObservationActivity` | ارزیابی‌شده توسط | Tracks inspection lineage (`عملیات_norman`) and condition assessments. |

```turtle
tlgd:inAdminBoundary
  a owl:ObjectProperty ;
  rdfs:domain tlgd:MunicipalAsset ;
  rdfs:range tlgd:AdminBoundary ;
  rdfs:label "in administrative boundary"@en , "در محدوده اداری"@fa .

tlgd:hasStorey
  a owl:ObjectProperty ;
  rdfs:domain tlgd:Building ;
  rdfs:range tlgd:Storey ;
  rdfs:label "has storey"@en , "دارای طبقه"@fa .

tlgd:hasEvidence
  a owl:ObjectProperty ;
  rdfs:range tlgd:DocumentEvidence ;
  rdfs:label "has evidence"@en , "دارای مدرک مستند"@fa .
```

### Administrative & Operational Hierarchy (`admin_level` Alignment)

OpenStreetMap uses the `admin_level` tag (`boundary=administrative`) to nest geographic jurisdictions. In Tehran Municipality, mapping `admin_level` explicitly into `tlgd:AdminBoundary` subclasses bridges global OSM harvesting with local operational accountability (**منطقه، ناحية، محله**):

| Operational Tier | Persian Term | `tlgd:` Class | Typical OSM `admin_level` | Municipal Role |
| :--- | :--- | :--- | :--- | :--- |
| **City / Municipality** | شهر / کلان‌شهر تهران | `tlgd:CityBoundary` | `admin_level=6` or `8` (verify per region) | Overall harvest bounding scope and city-wide KPI dashboards. |
| **District (1–22)** | **منطقه** | `tlgd:MunicipalityDistrict` | `admin_level=9` *(configurable)* | Primary budget, contractor, and SLA authority (`THR-D01` … `THR-D22`). |
| **Sub-district / Zone** | **ناحیه** | `tlgd:SubDistrict` | `admin_level=10` *(or municipal overlay)* | Operational dispatch unit (e.g., street sweeping, drainage, inspection crews). |
| **Neighborhood** | **محله** | `tlgd:Neighborhood` | `admin_level=10` / `11` or `place=neighbourhood` | Community-facing reporting, 137 complaint clustering, and citizen dashboards. |

> **Governance note:** OSM community `admin_level` tagging does not always match Tehran Municipality's official internal boundaries for **ناحیه** and **محله**. Keep OSM boundary polygons in the public OSM graph and authoritative municipal boundary polygons in the private municipal graph, linking them via `tlgd:spatiallyCorrespondsTo` rather than overwriting either source.

### Knowledge Graph Reasoning Capabilities

Because `tehran-urban-services` is built as an **OWL-compliant Knowledge Graph** rather than a flat relational schema, your platform gains automated inference and consistency checking:

* **Class Hierarchy Inference (RDFS/OWL `subClassOf`):** Querying for `tlgd:MunicipalAsset` automatically returns `StormDrain`, `StreetLight`, `Bridge`, `Crosswalk`, and `ParkParcel`. Querying `tlgd:UrbanActivity` automatically rolls up `عملیات_orderani`, `عملیات_norman`, `پژوهش_ops`, and `عملیات_norman_norman`.
* **Domain & Range Type Inference:** If a collector emits `tres:item-99 tlgd:hasStorey tres:floor-3`, the reasoner infers `tres:item-99 a tlgd:Building` and `tres:floor-3 a tlgd:Storey` even if the source CSV omitted explicit type tags.
* **Transitive Spatial Containment (`owl:TransitiveProperty`):** Declaring `tlgd:isPartOf` (or `geo:sfWithin`) as transitive lets the graph infer that a `StormDrain` inside a **محله** (`Neighborhood`) which is inside a **ناحیه** (`SubDistrict`) inside **منطقه ۲۰** (`MunicipalityDistrict`) belongs to District 20 without redundant foreign keys.
* **Inverse & Equivalence Relations (`owl:inverseOf`, `owl:sameAs`):** Linking `tlgd:hasEvidence` ↔ `tlgd:isEvidenceFor` enables bidirectional traversal between field photos/IIIF manifests and assets, while high-confidence reconciliation matches unify duplicate identifiers.
* **Rule-Based / SHACL QA Checks:** Beyond OWL reasoning, **SHACL shapes** validate operational rules—such as flagging a `MaintenanceTask` missing `tlgd:slaDueAt`, an `OsmPrimitiveRevision` missing `tlgd:version`, or a `ReconciliationLink` whose confidence falls outside `[0.0, 1.0]`.

---
## 4. System Architecture: Modular State-Machine ETL Pipeline

The platform orchestrates multi-source harvesting, semantic enrichment, reconciliation, and visualization as a deterministic, fault-tolerant state machine:

![Layerd](/img/slide11.jpg)

```mermaid
flowchart TD
    %% 1. Data Sources
    subgraph Sources ["1. Multi-Source Data Connectors"]
        OSM["OSM Snapshot & Minutely Diffs (.osc)\n[Public / ODbL]"]
        STR["Structured Municipal Feeds\n(Asset Registers, Work Orders, SCADA)"]
        SEM["Semi-Structured Feeds\n(GeoJSON, Shapefiles, Contractor CSVs)"]
        UNS["Unstructured & IIIF Media Feeds\n(137 Reports, Photos, Plans, Audio/Video)"]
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
        PRIV["graph:municipal/*\n(Private Assets, Activities & IIIF Links)"]
        CONF["graph:conflicts\n(Steward Review Queue)"]
    end

    %% 4. Visualization
    subgraph Serving ["4. Observation & Visualization"]
        VIZ["Map-Based Monitoring & IIIF Viewer\n(PostGIS / GeoSPARQL / Vector Tiles)"]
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

### Dual-Dataset Architecture (Public OSM vs. Private Municipal Data)

Both datasets share the **same `tlgd:` ontology**, yet remain strictly isolated for licensing (ODbL vs. proprietary municipal data), security, and data quality. They only converge inside **Materialized Views** built for monitoring, reporting, and map visualization:

```mermaid
flowchart LR
  subgraph Shared["Common Ontology Layer (tlgd: + GeoSPARQL + PROV-O)"]
    ONT["tlgd-core.ttl<br/>+ osm-tags-to-tlgd.yaml"]
  end

  subgraph DS1["Dataset A: Public OSM Graph (ODbL)"]
    OSM["OSM Snapshot<br/>+ Minutely .osc Diffs"] --> H1["osmgraph:history<br/>osmgraph:current<br/>osmgraph:changeset/*"]
  end

  subgraph DS2["Dataset B: Private Municipal Graph"]
    MUN["137 Reports, Asset Registers,<br/>IIIF Evidence, Work Orders"] --> H2["graph:municipal/assets<br/>graph:municipal/activities<br/>graph:municipal/evidence"]
  end

  H1 --> RECON["Enrichment & Reconciliation Module<br/>(Spatial + Semantic Matching + Conflict Queue)"]
  H2 --> RECON
  ONT -.->|governs schema| H1
  ONT -.->|governs schema| H2
  ONT -.->|guides rules| RECON

  RECON --> MV["Materialized Views & Read Models<br/>(District/Zone/Neighborhood KPIs,<br/>SLA Alerts, Vector Tiles / GeoJSON)"]
  MV --> VIZ["Dashboards, BI Reports &<br/>Map-Based Visualization"]
```

* **Dataset A (Public OSM-Synced Dataset):** Continuously updated via Osmosis/minutely `.osc` diffs into `osmgraph:history` and `osmgraph:current`. It remains ODbL-clean and can be exported, audited, or re-synced without exposing internal municipal data.

* **Dataset B (Private Domain Dataset):** Houses sensitive or authoritative municipal records—asset condition scores, contractor assignments, citizen reports (`137`), IIIF-linked inspection photos, and internal **ناحیه / محله** boundaries.

* **Materialized Views (Integration Layer):** Scheduled or event-driven SPARQL/SQL jobs join Dataset A and Dataset B through `tlgd:ReconciliationLink` edges to emit denormalized, query-optimized **materialized views** (e.g., GeoJSON/MVT map layers, SLA breach tables, District 1–22 rollups) for fast dashboards and executive reporting—with zero risk of mutating either source graph.

![IIIF](/img/slide9.jpg)

### Deep Dive: The Data Enrichment Module & `osm-tags-to-tlgd.yaml`

In traditional GIS pipelines, tag-translation rules are buried inside procedural code. In this architecture, **`mappings/osm-tags-to-tlgd.yaml`** is the **declarative semantic engine** used by the **Data Enrichment & Integration Module** to perform four essential functions:

1. **OWL Classification & LGD Lifting:** Translates raw OSM `key=value` pairs (e.g., `man_made=qanat`, `highway=crossing`, `man_made=manhole`) into strongly typed **`tlgd:` OWL classes** (`tlgd:QanatSegment`, `tlgd:Crosswalk`, `tlgd:ManholeCover`) while maintaining upstream `lgdo:` alignments.

2. **Geometry Contract Enforcement:** Declares valid `geometry_types` (`point`, `linestring`, `polygon`, `multipolygon`) per asset class so malformed OSM or contractor deliveries are quarantined immediately.

3. **Bilingual Normalization & Persian NLP Extraction:** Attaches standardized English (`label_en`), Persian (`label_fa`), and colloquial Persian synonyms (`alt_labels_fa`, such as `نهر`, `جوب`, `کانیوو` for storm drains; `پله مترو` for metro entrances). The **unstructured data collector** reuses these exact synonym lists to tag free-text *137* citizen complaints and link them directly to physical urban assets.

4. **Administrative Boundary Scoping:** Distinguishes `tlgd:MunicipalityDistrict` from `tlgd:Neighborhood` using `boundary=administrative` and `admin_level` tags.

Because OSM is volunteer-edited, raw tags can drift, conflict, or reflect mapper conventions rather than municipal standards. In your pipeline, **`osm-tags-to-tlgd.yaml`** is owned by the **OSM Enrichment & Tag-Mapping Engine** (sitting between the OSM harvester/diff parser and the Reconciliation & Materialized View layers—and also referenced by the unstructured NLP/collector normalizer for Persian `alt_labels_fa` mapping).

![Layerd](/img/slide6.jpg)

*(Note on pathing: in the repo layout discussed earlier, this file lives at `mappings/osm-tags-to-tlgd.yaml`, though if you mirrored it under `examples/mapping/osm-tags-to-tlgd.yaml` the loader simply points to that config path.)*

### 1. Module Responsible for Parsing It

* **Primary owner:** **Tag-Mapping / Semantic Lifting Module** (e.g., `pipeline/enrichment/tag_mapper.py` invoked by `osc_to_trig.py` or your state-machine `ENRICH_OSM` state).
* **Secondary consumer:** **Collector Normalization / NLP Layer** (reads `label_fa` and `alt_labels_fa` to help map Persian 137 reports or field notes to candidate `tlgd:` classes).
* **Loading behavior:** Loaded once per pipeline run (or on config version bump), validated against a schema/ontology check, and pinned by a `ruleset_version` / hash so every emitted quad records *which* mapping revision produced it.

### 2. What Happens Step-by-Step After Parsing

1. **Build an in-memory lookup & precedence index:** Normalize `(key, value)` pairs into target `tlgd:` classes, optional `lgdo:` alignments, expected `geometry_types`, and bilingual labels (`@en`, `@fa`, `skos:altLabel`).
2. **Tag normalization & volunteer-edit guardrails:** Canonicalize deprecated/variant keys, handle multi-tag precedence (e.g., `railway=subway_entrance` vs. generic `highway=*`), and isolate unmapped or noisy volunteer tags in an audit/quarantine bucket rather than dropping them silently.
3. **Geometry & topology compatibility check:** Compare the primitive's resolved geometry (point, linestring, polygon, multipolygon) against `geometry_types` in the YAML; route mismatches (such as a `manhole` mapped as a polygon or a broken multipolygon relation) to QA/quarantine.
4. **RDF / PROV-O quad emission:** Attach `rdf:type tlgd:<Class>`, `lgdo:` alignment triples, and bilingual labels to the immutable revision entity (`osmgraph:history`), stamped with `changeset`, `uid`, `timestamp`, and mapping/ruleset provenance.
5. **Delta & current-graph sync:** Feed the typed quads into `osmgraph:changeset/<id>` and run the `DELETE`/`INSERT` update on `osmgraph:current` (preserving tombstones on `<delete>`).
6. **Reconciliation & conflict routing (VGI trust boundary):** Because any valid OSM user can edit features, the **Reconciliation Module** compares the newly typed OSM entity against Dataset B (private municipal records) using spatial proximity, IDs, and Persian/English names:
   * High-confidence agreement → link via `tlgd:ReconciliationLink` / `owl:sameAs` (where policy allows).
   * Disagreement, vandalism, or tag drift → emit a `tlgd:ConflictRecord` to the steward review queue instead of overwriting municipal data.

7. **Materialized views & reporting:** Only reconciled/approved read models feed the map tiles, SLA trackers, and executive dashboards, while raw OSM graphs stay isolated under ODbL.

---
## 5. How to Extend the Ontology

The ontology is designed to be modular and extensible by municipal departments, researchers, or contributors without breaking core compatibility:

1. **Add a New Domain Subclass (`ontology/tlgd-core.ttl`):**

   * Subclass an existing core concept (`tlgd:MunicipalAsset`, `tlgd:DocumentEvidence`, or one of the four fine-grained activity classes).

   * Always provide both `@en` and `@fa` `rdfs:label` values.

   ```turtle
   tlgd:SolarStreetLight a owl:Class ;
     rdfs:subClassOf tlgd:StreetLight ;
     rdfs:label "Solar Street Light"@en , "چراغ روشنایی خورشیدی"@fa .
   ```

2. **Register OSM Tag Mappings (`mappings/osm-tags-to-tlgd.yaml`):**

   * Map the corresponding OSM `key=value` pair, expected `geometry_types`, and colloquial Persian `alt_labels_fa` synonyms so the ETL pipeline automatically lifts it.

3. **Link External Vocabularies:**

   * Keep domain-specific alignments (e.g., `owl:equivalentClass`, `skos:closeMatch`, or IFC/BIM/CityGML mappings) in a separate alignment file so the core schema stays lightweight.

4. **Attach IIIF Evidence:**

   * Whenever a new asset or activity generates field media, mint a `tlgd:DocumentEvidence` entity linking `prov:wasGeneratedBy` to the activity and `tlgd:hasIIIFManifest` to the hosted IIIF manifest URL.

---
# Controlled Vocabulary & Faceted Thesaurus Strategy

**For the Tehran Urban Services Ontology (`tlgd:`) & Semantic ETL Pipeline**

---
## 1. Executive Recommendation

**Adopt a Faceted, AAT-Inspired SKOS Thesaurus (or SKOS-XL) *bridged* to the `tlgd:` OWL Ontology—not a monolithic, standalone vocabulary.**

Stakeholders' request for a **thesaurus** is sound for data reconciliation, bilingual NLP tagging, and executive readability. At the same time, your concerns about **facets** and **completeness** highlight the two most common failure modes in municipal vocabulary projects. For a multi-connector ETL pipeline like `tehran-urban-services`—which already relies on OWL classes, `PROV-O` provenance, `GeoSPARQL` boundaries, and `OSM` tag mappings—positioning the thesaurus as the **lexical & reconciliation layer** while keeping structural constraints, geometry contracts, and reasoning in `tlgd:` and SHACL gives you the best of both worlds.

### Role Separation: Thesaurus vs. OWL Ontology

| Role in the Pipeline | Faceted Thesaurus (SKOS / SKOS-XL) | OWL Ontology (`tlgd:`) | Best Fit |
| :--- | :--- | :--- | :--- |
| **Synonym & colloquial normalization** (e.g., `نهر`, `جوب`, `کانیوو`; *137* free-text tagging) | Strong (`altLabel`, `hiddenLabel`, `@fa`/`@en`) | Weak (not built for lexical variants) | **Thesaurus** |
| **Connector reconciliation & cross-walking** (OSM tags, legacy registers, contractor CSVs) | Strong (`exactMatch`, `closeMatch`, `broadMatch`) | Strong for structural alignment | **Thesaurus + Mappings** |
| **Type inference, spatial containment & SHACL QA** (`hasStorey`, `inAdminBoundary`, `PROV-O`) | Weak (`BT`/`NT` is not strict `rdfs:subClassOf`) | Strong | **Ontology (`tlgd:`)** |
| **Ubiquitous language & stakeholder sign-off** | Human-readable, auditable (`skos:scopeNote`) | Often opaque to non-ontologists | **Thesaurus** |

---
## 2. Why the AAT Pattern Solves the "Ubiquitous Language" Problem

When municipal departments lack a unified vocabulary, the same Persian term frequently shifts meaning by context:

* **`قنات` / `نهر` / `جوب`** may refer to a heritage hydraulic structure (`QanatSegment`), a surface drainage channel (`StormDrain`), or a *137* citizen-complaint topic.
* **`پل` / `تقاطع`** may mean a structural bridge (`BridgeStructure`), a roadway corridor (`RoadwaySegment`), or a traffic-control node (`JunctionNode`).

Adapting the **Getty Art & Architecture Thesaurus (AAT)** pattern inside SKOS addresses this directly:

* **Polyhierarchy is native:** Concepts can declare multiple `skos:broader` parents (e.g., *QanatSegment* under both *Drainage & Hydraulic Assets* and *Heritage Structures*) without creating brittle `owl:equivalentClass` tangles.
* **Preferred vs. colloquial labels are explicit:**
  * `skos:prefLabel` (`@fa` / `@en`) defines the canonical municipal term.
  * `skos:altLabel` captures accepted departmental synonyms.
  * `skos:hiddenLabel` stores typos, legacy codes, and *137* slang for NLP/search recall without cluttering UI dropdowns.
* **Scope notes (`skos:scopeNote`) act as the organizational contract:** They tell engineers, GIS analysts, and *137* operators *when* to use a term and *when not to*.

---
## 3. Orthogonal Facet Architecture

Rather than nesting *what* an asset is, *what happened to it*, and *what condition it is in* inside a single tree, separate them into orthogonal `skos:ConceptScheme` facets and **post-coordinate** them during ETL reconciliation:

1. **Facet: Objects / Assets (`facet:objects`)** — *What it is*
   * *Drainage & Hydraulic Assets:* `StormDrain` (`شبکه دفع آب‌های سطحی` / `جوب`, `نهر`, `کانیوو`), `ManholeCover` (`دریچه منهول` / `آدم‌رو`), `QanatSegment` (`بخش قنات`)
   * *Heritage & Historic Structures:* `QanatSegment` *(polyhierarchical link)*
2. **Facet: Activities / Processes (`facet:activities`)** — *Aligned with `tlgd:` operational pillars*
   * `ConstructionActivity` (`عملیات_orderani`)
   * `ObservationActivity` (`عملیات_norman`)
   * `ResearchActivity` (`پژوهش_ops`)
   * `ReportingActivity` (`عملیات_norman_norman`)
3. **Facet: Materials & Attributes (`facet:materials-attributes`)** — *Modifiers, not separate asset trees*
   * `cast-iron`, `concrete`, `masonry`, `solar-powered`, `grade-separated`
4. **Facet: Conditions & States (`facet:conditions`)** — *Transient status (kept out of static asset types)*
   * `clogged`, `flooded`, `damaged`, `under-repair`, `verified`
5. **Facet: Evidence & Channels (`facet:evidence-channels`)** — *Signal provenance*
   * `137-report`, `scada-telemetry`, `osm-changeset`, `iiif-photo`, `cad-plan`

> **Spatial Scope Rule:** Keep `AdminBoundary` tiers (Districts 1–22 / `منطقه`, `ناحیه`, `محله`) and exact polygons inside **`GeoSPARQL` / named graphs** rather than duplicating administrative hierarchies inside the thesaurus.

---
## 4. Avoiding the "Comprehensive Trap"

"Comprehensive" is a long-term governance outcome, not a Day-1 delivery requirement.

* **Tier-1 Core first:** Ship the initial thesaurus covering high-volume, high-risk reconciliation surfaces (aligned with the repository pilot: street lighting, storm drains/qanats, crosswalks, and *137* intake categories).
* **Explicit non-goals:** Keep instance IDs, parcel/CAD numbers, exact `admin_level` polygons, and SLA thresholds out of the concept scheme. Reference them by URI/ID.
* **Governed growth:** Allow ETL collectors to propose new colloquial Persian terms into a staging queue without blocking ingestion.


---
## 5. Pipeline Integration & Candidate-Term Governance

To keep connectors from polluting the ubiquitous language while still capturing real field jargon:

1. **Emit candidates with provenance:** Connectors (*137* NLP, contractor CSVs, OSM mappers) emit `(raw_phrase, source_connector, count, sample_uri)` into a quarantine/review graph.
2. **Deterministic matching first:** Auto-tag using governed `prefLabel`, `altLabel`, and `hiddenLabel` lookups; route uncertain fuzzy matches to `graph:conflicts` as `tlgd:ConflictRecord` / `ReconciliationLink` entries.
3. **Three-way steward decision:**
   * **Merge** as `skos:altLabel` or `skos:hiddenLabel` if the meaning matches an existing concept.
   * **Disambiguate** via `skos:scopeNote` if two departments overload the same word.
   * **Mint** a new `skos:Concept` (and optional `tlgd:` subclass) only after cross-department sign-off.
4. **Single source of truth for `mappings/osm-tags-to-tlgd.yaml`:** Generate or validate `alt_labels_fa` from the SKOS thesaurus in CI so the OSM Tag-Mapping Engine, unstructured NLP collector, and stakeholder thesaurus never drift apart.

---
## Controlled Vocabulary & Faceted Thesaurus (`th:` ↔ `tlgd:`)

To establish a **ubiquitous language** across Tehran Municipality departments without slowing down ETL ingestion, the platform uses an **AAT-inspired, faceted SKOS thesaurus** as its lexical and reconciliation layer—bridging colloquial Persian reports, OSM volunteer tags, and the formal `tlgd:` OWL ontology.

---
### 1. Lifecycle: From Expert-Defined Facets to Organic Pipeline Growth

Rather than trying to build a "complete" taxonomy upfront, the controlled vocabulary follows a **seed-and-grow loop**:

1. **Seed via Domain Expert Facet Workshops (Top-Down)**
   Engineers, GIS analysts, and *137* supervisors define a minimal set of orthogonal **facets** (`Objects/Assets`, `Activities`, `Materials/Attributes`, `Conditions/States`, `Evidence/Channels`) and agree on canonical bilingual terms (`skos:prefLabel` `@en`/`@fa`) plus `skos:scopeNote` definitions. Administrative boundaries (`District 1–22`, `ناحیه`, `محله`) remain in `GeoSPARQL` rather than being duplicated in the thesaurus.

2. **Organic Discovery from Unstructured Pipeline Data (Bottom-Up)**
   When the **Unstructured & IIIF Media Collector** or **Tag-Mapping Engine** encounters an unrecognized Persian phrase, slang term, or new OSM tag in *137* citizen complaints, contractor CSVs, or field notes, it does **not** drop the record or auto-mutate the ontology. Instead, it emits a candidate term `(raw_phrase, source_connector, frequency, sample_uri)` into the `graph:conflicts` / steward review queue.

3. **Steward Triage (Human-in-the-Loop)**
   Domain experts periodically review high-frequency candidates and take one of three actions:
   * **Map as synonym / hidden variant:** Add the phrase as `skos:altLabel` (valid organizational synonym) or `skos:hiddenLabel` (typo, legacy code, or colloquial phrasing for NLP recall).
   * **Disambiguate:** Split overloaded words across facets and document boundaries in `skos:scopeNote`.
   * **Promote to a new concept:** Mint a new `skos:Concept` (supporting polyhierarchy via multiple `skos:broader` links) and, if structural rules or geometry contracts apply, bridge it to a `tlgd:` OWL class via `skos:exactMatch` or `skos:closeMatch`.

---
### 2. Two Synchronized Representations of the Vocabulary

The same controlled vocabulary is maintained in **two complementary views** so both semantic machines and human stakeholders work from a single source of truth:

#### A. Full Semantic Representation (SKOS + RDFS + Mappings) — *For Machines, ETL & Reasoning*

The authoritative source (`thesaurus/tlgd-thesaurus.ttl`) captures rich RDF/SKOS predicates: `skos:inScheme`, `skos:broader` / `skos:narrower` (including polyhierarchy), `skos:prefLabel`, `skos:altLabel`, `skos:hiddenLabel`, `skos:scopeNote`, `rdfs:label`, and cross-walk predicates (`skos:exactMatch`, `skos:closeMatch`) linking concepts to `tlgd:` OWL classes.

```turtle
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix dct:  <http://purl.org/dc/terms/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix th:   <https://w3id.org/tehran/thesaurus#> .
@prefix tlgd: <https://w3id.org/tehran-lgd/ontology#> .

# ========== FACET 1: OBJECTS / ASSETS ==========
th:TUMMSSchema a skos:ConceptScheme ;
  dct:title "Tehran Urban Services — Objects & Assets"@en ,
            "خدمات شهری تهران — دارایی‌ها و سازه‌ها"@fa .

th:DrainageAndHydraulic a skos:Concept ;
  skos:inScheme th:TUMMSSchema ;
  skos:topConceptOf th:TUMMSSchema ;
  skos:prefLabel "Drainage & Hydraulic Assets"@en , "تأسیسات زهکشی و هیدرولیک"@fa .

th:StormwaterNetwork a skos:Concept ;
  skos:inScheme th:TUMMSSchema ;
  skos:broader th:DrainageAndHydraulic ;
  skos:prefLabel "Stormwater Network"@en , "شبکه دفع آب‌های سطحی"@fa ;
  skos:scopeNote "Entire surface drainage system including channels, inlets, and outfalls."@en .

th:StormDrain a skos:Concept ;
  skos:inScheme th:TUMMSSchema ;
  skos:broader th:StormwaterNetwork ;
  skos:prefLabel "Storm Drain"@en , "دهانه یا کانال هدایت آب‌های سطحی"@fa ;
  skos:altLabel "جوب"@fa , "نهر"@fa , "کانیوو"@fa , "جوی آب"@fa ;
  skos:hiddenLabel "کانال آب"@fa , "آب رو"@fa ;
  skos:scopeNote "Use for municipal surface/stormwater conveyance. Pair with Condition facet for citizen complaints about flooding or blockage."@en ;
  skos:exactMatch tlgd:StormDrain .

th:ManholeCover a skos:Concept ;
  skos:inScheme th:TUMMSSchema ;
  skos:broader th:StormwaterNetwork ;
  skos:prefLabel "Manhole Cover"@en , "دریچه منهول"@fa ;
  skos:altLabel "آدم‌رو"@fa , "دریچه"@fa ;
  skos:exactMatch tlgd:ManholeCover .

th:QanatSegment a skos:Concept ;
  skos:inScheme th:TUMMSSchema ;
  skos:broader th:DrainageAndHydraulic , th:HeritageStructures ;  # polyhierarchy
  skos:prefLabel "Qanat Segment"@en , "بخش قنات"@fa ;
  skos:altLabel "قنات"@fa , "مظهر قنات"@fa ;
  skos:exactMatch tlgd:QanatSegment .

th:StreetLighting a skos:Concept ;
  skos:inScheme th:TUMMSSchema ;
  skos:topConceptOf th:TUMMSSchema ;
  skos:prefLabel "Street Lighting Assets"@en , "تأسیسات روشنایی معابر"@fa .

th:StreetLight a skos:Concept ;
  skos:inScheme th:TUMMSSchema ;
  skos:broader th:StreetLighting ;
  skos:prefLabel "Street Light"@en , "چراغ روشنایی معبر"@fa ;
  skos:altLabel "چراغ برق"@fa , "پایه چراغ"@fa ;
  skos:exactMatch tlgd:StreetLight .

th:SolarStreetLight a skos:Concept ;
  skos:inScheme th:TUMMSSchema ;
  skos:broader th:StreetLight ;
  skos:prefLabel "Solar Street Light"@en , "چراغ روشنایی خورشیدی"@fa .

th:HeritageStructures a skos:Concept ;
  skos:inScheme th:TUMMSSchema ;
  skos:topConceptOf th:TUMMSSchema ;
  skos:prefLabel "Heritage & Historic Structures"@en , "سازه‌های تاریخی و میراثی"@fa .

# ========== FACET 2: ACTIVITIES / PROCESSES ==========
th:SchemeActivities a skos:ConceptScheme ;
  dct:title "Activities & Processes"@en , "فعالیت‌ها و فرآیندها"@fa .

th:ObservationActivity a skos:Concept ;
  skos:inScheme th:SchemeActivities ;
  skos:prefLabel "Observation / Inspection"@en , "عملیات نظارت"@fa ;
  skos:altLabel "بازدید"@fa , "نظارت میدانی"@fa ;
  skos:exactMatch tlgd:ObservationActivity .

th:ConstructionActivity a skos:Concept ;
  skos:inScheme th:SchemeActivities ;
  skos:prefLabel "Construction / Civil Works"@en , "عملیات عمرانی"@fa ;
  skos:exactMatch tlgd:ConstructionActivity .

th:ReportingActivity a skos:Concept ;
  skos:inScheme th:SchemeActivities ;
  skos:prefLabel "Reporting & Statistics"@en , "عملیات آمار و گزارش"@fa ;
  skos:exactMatch tlgd:ReportingActivity .

# ========== FACET 3: CONDITIONS & STATES ==========
th:SchemeConditions a skos:ConceptScheme ;
  dct:title "Conditions & States"@en , "وضعیت‌ها و شرایط"@fa .

th:Clogged a skos:Concept ;
  skos:inScheme th:SchemeConditions ;
  skos:prefLabel "Clogged"@en , "مسدود"@fa ;
  skos:altLabel "گرفته"@fa , "پر از زباله"@fa .

th:Flooded a skos:Concept ;
  skos:inScheme th:SchemeConditions ;
  skos:prefLabel "Flooded / Waterlogged"@en , "آبگرفتگی"@fa ;
  skos:altLabel "آب جمع شده"@fa , "سیلابی"@fa .

th:Damaged a skos:Concept ;
  skos:inScheme th:SchemeConditions ;
  skos:prefLabel "Damaged"@en , "آسیب‌دیده"@fa ;
  skos:altLabel "خراب"@fa , "شکسته"@fa .

th:UnderRepair a skos:Concept ;
  skos:inScheme th:SchemeConditions ;
  skos:prefLabel "Under Repair"@en , "در حال تعمیر"@fa .

# ========== FACET 4: EVIDENCE & CHANNELS ==========
th:SchemeEvidence a skos:ConceptScheme ;
  dct:title "Evidence & Channels"@en , "مدارک و کانال‌های ورودی"@fa .

th:CitizenReport137 a skos:Concept ;
  skos:inScheme th:SchemeEvidence ;
  skos:prefLabel "137 Citizen Report"@en , "گزارش ۱۳۷"@fa ;
  skos:altLabel "تماس ۱۳۷"@fa , "شکایت شهروندی"@fa .

th:FieldPhoto a skos:Concept ;
  skos:inScheme th:SchemeEvidence ;
  skos:prefLabel "Field Photograph"@en , "عکس میدانی"@fa .

th:IIIFManifest a skos:Concept ;
  skos:inScheme th:SchemeEvidence ;
  skos:prefLabel "IIIF Manifest"@en , "مانیفست IIIF"@fa .
```


```mermaid
graph TD
    subgraph WasteObjects["Waste Management Assets"]
        WC[Waste Containers<br/>مخازن پسماند]
        WC --> WB[Waste Bin<br/>سطل زباله / مخزن]
        WC --> LWC[Large Waste Container<br/>کانتینر]
        WC --> UWC[Underground Container]

        SWC[Specialized Containers]
        SWC --> ORG[Organic<br/>پسماند تر]
        SWC --> DRY[Dry / Recyclable<br/>پسماند خشک]
        SWC --> HAZ[Hazardous]

        VEH[Collection Vehicles]
        VEH --> TRUCK[Waste Collection Truck<br/>ماشین زباله]
        VEH --> COMP[Compactor Truck]

        INF[Infrastructure]
        INF --> TS[Transfer Station]
        INF --> SORT[Sorting Facility]
    end

    subgraph WasteActivities["Waste Activities"]
        COL[Waste Collection<br/>جمع‌آوری پسماند]
        COL --> SCH[Scheduled]
        COL --> DEM[On-demand]
        SORTA[Sorting & Separation]
        SWEEP[Street Sweeping<br/>جارو]
        DISP[Disposal / Treatment]
    end

    subgraph WasteConditions["Waste-related Conditions"]
        FULL[Full / Overflowing<br/>پر / سرریز]
        EMPTY[Empty]
        DAM[Damaged Container]
    end
```
#### B. Hierarchical Tree Representation — *For Domain Experts, UI Dropdowns & Governance*

A flattened, human-readable outline generated from the SKOS graph so managers, GIS stewards, and *137* operators can review facet structure, spot missing terms, and approve polyhierarchical placements without reading Turtle syntax:

```text
Tehran Urban Services Thesaurus
│
└── Facet: Objects / Assets
    │
    └── Waste Management Assets  (تأسیسات و تجهیزات مدیریت پسماند)
        │
        ├── Waste Containers  (مخازن پسماند)
        │   ├── Waste Bin / Waste Basket  (مخزن پسماند / سطل زباله)
        │   │   alt: سطل، مخزن، زباله‌دان
        │   │   └── Public Waste Basket  (سطل زباله عمومی)
        │   │       alt: سطل خیابانی
        │   │
        │   ├── Large Waste Container / Dumpster  (مخزن بزرگ پسماند)
        │   │   alt: کانتینر، مخزن حجیم
        │   │
        │   └── Underground Waste Container  (مخزن زیرزمینی پسماند)
        │       alt: مخزن دفنی
        │
        ├── Specialized Waste Containers
        │   ├── Organic Waste Container  (مخزن پسماند تر / آلی)
        │   │   alt: سطل تر، مخزن زباله تر
        │   ├── Dry / Recyclable Waste Container  (مخزن پسماند خشک)
        │   │   alt: سطل خشک، مخزن بازیافتی
        │   └── Hazardous Waste Container  (مخزن پسماند خطرناک)
        │
        ├── Waste Collection Vehicles  (خودروهای جمع‌آوری پسماند)
        │   ├── Waste Collection Truck  (کامیون جمع‌آوری زباله)
        │   │   alt: ماشین زباله، کامیون پسماند
        │   ├── Compactor Truck  (کامیون فشرده‌ساز)
        │   └── Small Waste Vehicle  (خودروی کوچک جمع‌آوری)
        │       alt: وانت زباله
        │
        └── Waste Infrastructure
            ├── Transfer Station  (ایستگاه انتقال پسماند)
            ├── Waste Sorting Facility  (مرکز تفکیک پسماند)
            └── Landfill / Disposal Site  (محل دفن پسماند)

└── Facet: Activities / Processes
    │
    └── Waste Management Activities  (فعالیت‌های مدیریت پسماند)
        │
        ├── Waste Collection  (جمع‌آوری پسماند)
        │   alt: جمع‌آوری زباله
        │   ├── Scheduled Collection  (جمع‌آوری برنامه‌ریزی‌شده)
        │   └── On-demand Collection  (جمع‌آوری درخواستی)
        │
        ├── Waste Sorting & Separation  (تفکیک پسماند)
        │   alt: جداسازی زباله
        │
        ├── Waste Transportation  (حمل پسماند)
        │
        ├── Street Cleaning / Sweeping  (نظافت و جاروی معابر)
        │   alt: جارو، نظافت خیابان
        │
        └── Waste Disposal / Treatment  (دفع و پردازش پسماند)
            ├── Landfilling  (دفن)
            └── Recycling  (بازیافت)

└── Facet: Conditions & States  (relevant to waste)
    │
    ├── Full / Overflowing  (پر / سرریز)
    │   alt: لبریز، پر شده
    ├── Empty  (خالی)
    ├── Damaged Container  (مخزن آسیب‌دیده)
    │   alt: سطل شکسته
    └── Contaminated  (آلوده / مخلوط)

└── Facet: Evidence & Channels
    │
    ├── 137 Waste Complaint  (شکایت پسماند ۱۳۷)
    │   alt: زباله، بوی بد، سطل پر
    └── Fill-level Sensor Reading  (قرائت سنسور سطح پرشدگی)
```
---
### 3. Role & Usage of the Controlled Vocabulary in the ETL Pipeline

Inside the state-machine pipeline (`HARVEST → ENRICH & LIFT → RECONCILE & INTEGRATE → MATERIALIZE`), the controlled vocabulary serves three concrete operational roles:

1. **Persian NLP Normalization for Unstructured Intake (*137* Reports)**
   The unstructured collector matches free-text citizen complaints against `skos:altLabel` and `skos:hiddenLabel` (synced into `mappings/osm-tags-to-tlgd.yaml` as `alt_labels_fa`) to attach canonical asset and condition concepts:
   * *Input (*137* free text):* `"گرفتگی جوب و جمع شدن آب در خیابان..."`
   * *Tagged facets:* `Object = th:StormDrain` + `Condition = th:Clogged` + `Channel = th:137Report`
   * *Result:* The complaint is linked directly to physical `tlgd:StormDrain` features in the target district without requiring citizens to know technical engineering terms.

2. **Cross-Connector Reconciliation & Conflict Routing**
   When **Dataset A (Public OSM)** and **Dataset B (Private Municipal)** describe the same physical feature differently, the Reconciliation Module uses `skos:exactMatch` / `skos:closeMatch` alongside spatial proximity to compute confidence:
   * *Example:* An OSM way tagged `man_made=qanat` is lifted to `tlgd:QanatSegment` (`th:QanatSegment` via `skos:exactMatch`). A municipal heritage register lists it under `تأسیسات تاریخی / قنات`. Because both resolve to `th:QanatSegment` despite living in different department trees (`DrainageAssets` vs. `HeritageAssets`), the pipeline emits a high-confidence `tlgd:ReconciliationLink` instead of a duplicate asset.

3. **Cross-Department Rollups & Executive KPIs**
   In **Materialized Views**, analysts can query by broader concept (`th:DrainageAssets`) to aggregate *137* complaints, work orders, and inspection photos across `StormDrain`, `ManholeCover`, and `QanatSegment` simultaneously—providing consistent counts for District 1–22 dashboards while keeping underlying source graphs isolated.

---
## 7. Data Governance & Licensing Isolation

To ensure legal compliance and operational safety for Tehran Municipality:

* **Public / ODbL Zone:** `osmgraph:history`, `osmgraph:current`, and `osmgraph:changeset/*` hold OSM-derived triples.

* **Private / Municipal Zone:** `graph:municipal/*` holds internal asset registers, *137* complaints, contractor SLAs, IIIF evidence links, and inspection logs.

* **Controlled Integration:** Only explicitly reconciled outputs and aggregated monitoring KPIs are materialized to public or executive dashboards.

---
## 8. Roadmap & Next Steps

* [x] Bilingual core OWL scaffolding (`ontology/tlgd-core.ttl`)
* [x] Declarative YAML mapping with Persian NLP synonyms (`mappings/osm-tags-to-tlgd.yaml`)
* [x] Named-graph PROV-O delta examples & SPARQL reconciliation update
* [ ] Add Gemini Notebook executive slides & architecture infographic (`assets/`)
* [ ] Implement streaming Python `.osc` → TriG emitter (`pipeline/osc_to_trig.py`)
* [ ] Add IIIF Presentation API 3.0 manifest template for field photos & engineering plans
* [ ] Add SHACL validation shapes (`pyshacl`) & GitHub Actions CI checks
* [ ] Launch pilot in 1–2 Tehran districts covering street lighting, storm drains, and crosswalks

---
# End-to-End NER Example: Persian *137* Report & Vocabulary Growth

This walkthrough demonstrates how the **NER & Candidate Extraction** stage processes a realistic, noisy Persian citizen complaint (*137* report) inside `tehran-urban-services`—grounding known concepts in the **SKOS Controlled Vocabulary (`th:`)**, bridging them to the **`tlgd:` OWL Ontology**, and routing unrecognized municipal jargon to the **steward review queue**.

---
## 1. Raw Input (*137* Unstructured Report)

> **Report ID:** `137-1405-091288`  
> **Source Graph:** `graph:municipal/137-intake`  
> **Raw Persian Text:**  
> «با سلام، در منطقه ۶، تقاطع خیابان ولیعصر و کوچه بهار، **جوب** جلوی **دریچه منهول** کاملاً **گرفته** و آب باران جمع شده. همچنین یکی از **گل‌میخ‌های عابر پیاده** کنده شده و شب‌ها **چراغ پایه بلند** سر کوچه خاموشه. لطفاً برای **لایروبی** و **تعمیر** اقدام کنید。*

*English Translation (for reference):*  
"Hello, in District 6, at the intersection of Valiasr St. and Bahar Alley, the **storm drain gutter** in front of the **manhole cover** is completely **clogged** and rainwater has pooled. Also, one of the **pedestrian road studs (cat's eyes)** has come loose and the **high-mast street light** at the corner is off at night. Please take action for **dredging/desilting** and **repair**."

---
## 2. Step-by-Step NER Processing (Hybrid Cascade)

### Step A: Fast Dictionary / Gazetteer Match (Using `th:` SKOS & `alt_labels_fa`)

Known terms from `thesaurus/tlgd-thesaurus.ttl` (synced with `mappings/osm-tags-to-tlgd.yaml`) are matched deterministically with zero LLM cost:

| Surface Span | Facet | Matched `th:` Concept | Match Basis | Confidence |
| :--- | :--- | :--- | :--- | :--- |
| `جوب` | `Object / Asset` | `th:StormDrain` | `skos:altLabel` | `1.00` |
| `دریچه منهول` | `Object / Asset` | `th:ManholeCover` | `skos:prefLabel` | `1.00` |
| `گرفته` | `Condition / State` | `th:Clogged` | `skos:altLabel` | `0.95` |
| `تعمیر` | `Activity` | `th:ConstructionActivity` | `skos:altLabel` | `0.90` |
| `منطقه ۶` | `Spatial Cue` | *(Resolved via `GeoSPARQL`)* | `admin_level` / District 6 | `1.00` |

### Step B: LangChain Structured Extraction (On Unmatched / Ambiguous Spans)

The LLM extractor receives the remaining unmatched text along with the top-$k$ retrieved SKOS candidates and returns structured JSON/Pydantic output:

```json
{
  "report_id": "137-1405-091288",
  "cv_version": "th-v0.4.2",
  "mentions": [
    {
      "surface": "گل‌میخ‌های عابر پیاده",
      "facet": "object",
      "candidate_th_uri": null,
      "is_new_term": true,
      "confidence": 0.91,
      "note": "Colloquial term for raised pedestrian crosswalk studs / road markers; no exact SKOS concept yet."
    },
    {
      "surface": "چراغ پایه بلند",
      "facet": "object",
      "candidate_th_uri": "th:StreetLight",
      "is_new_term": true,
      "confidence": 0.88,
      "note": "Matches broader th:StreetLight, but specifies high-mast / tall-pole lighting variant."
    },
    {
      "surface": "لایروبی",
      "facet": "activity",
      "candidate_th_uri": null,
      "is_new_term": true,
      "confidence": 0.94,
      "note": "Specific drainage maintenance activity (desilting/dredging)."
    },
    {
      "surface": "خاموشه",
      "facet": "condition",
      "candidate_th_uri": "th:Damaged",
      "is_new_term": false,
      "confidence": 0.82,
      "note": "Colloquial 'is turned off / out of service' mapped to broader condition."
    }
  ]
}
```

---
## 3. Deterministic Ontology Bridge & Provenance Output

`PROV-O` as a first-class citizen means that provenance is not an afterthought or a simple audit log table. Instead, the `W3C Provenance Ontology (PROV-O)` is used as a core modeling language inside the knowledge graph itself. 
Every important change, action, and piece of evidence is represented as first-class RDF entities that can be queried, linked, and reasoned over together with the urban assets. What `PROV-O` actually `isPROV-O` defines three main classes and a set of relationships:

| Class | Meaning | Typical examples in this project |
| --- | --- | --- |
| prov:Entity | Something that exists and can be described | An OSM revision of a street light, a citizen report, a condition assessment, a photograph, a work order record |
| prov:Activity | Something that happened and affected entities | An OSM changeset, a field inspection, a repair work order, a reporting process |
| prov:Agent | Someone or something responsible | A municipal inspector, a contractor, an OSM mapper, a 137 operator |

Key relationships include:
- `prov:wasGeneratedBy` — this entity was created by that activity
- `prov:used` — this activity used that entity
- `prov:wasAssociatedWith` — this activity was performed by that agent
- `prov:wasDerivedFrom` — this entity was based on that earlier entity

### What it does in the Tehran Urban Services model

Because PROV-O is modeled as first-class RDF (not just metadata in a separate system), the platform can answer questions that normal GIS or asset-management databases handle poorly:

1. **Full history of an asset**  
   You can ask: “Show me every revision of this storm drain, who changed it, when, and what evidence existed at each step.”

2. **Traceability of decisions**  
   A work order (`prov:Activity`) can be explicitly linked to the citizen report and the condition assessment that justified it (`prov:used`), and to the contractor who performed it (`prov:wasAssociatedWith`).

3. **OSM-style change tracking for municipal data**  
   The project treats municipal inspections, repairs, and OSM diffs the same way OSM treats changesets: every change produces an immutable `prov:Entity` revision linked to a `prov:Activity`.

4. **Evidence linking**  
   A field photo or IIIF manifest is a `prov:Entity` that `prov:wasGeneratedBy` an inspection activity and can be linked back to the specific asset.

5. **Queryable provenance for AI / Graph RAG**  
   Because the relationships are in the graph, an agent or RAG system can retrieve not only “this drain is clogged” but also “this assessment was generated by inspector X on date Y based on photo Z and 137 report W.”

### Concrete example from the project’s sample data

```turtle
tres:drain_4410 a tlgd:StormDrain , prov:Entity .

tres:inspection_4410 a tlgd:ObservationActivity , prov:Activity ;
    prov:used tres:drain_4410 ;
    prov:wasAssociatedWith tres:inspector_ali .

tres:cond_drain_4410 a tlgd:ConditionAssessment , prov:Entity ;
    prov:wasGeneratedBy tres:inspection_4410 .

tres:photo_drain_4410 a tlgd:Photograph , prov:Entity ;
    prov:wasGeneratedBy tres:inspection_4410 ;
    tlgd:hasIIIFManifest <https://iiif.example.org/manifests/drain-4410.json> .

tres:wo_772 a tlgd:MaintenanceTask , prov:Activity ;
    prov:used tres:cond_drain_4410 , tres:report_137_88219 ;
    prov:wasAssociatedWith tres:contractor_xyz .
```

With this modeling you can run SPARQL such as:

- “Which activities used this asset in the last 30 days?”
- “Who generated the latest condition assessment of this drain, and what evidence did they produce?”
- “Show the full derivation chain from the original 137 report to the completed work order.”

### Why it is called “first-class”

In many systems, provenance is:
- A timestamp column, or
- A separate log table that is hard to join with the main data, or
- Lost entirely when data is moved between systems.

Here, provenance objects live in the same knowledge graph as the assets, use the same query language, and participate in the same reconciliation and visualization pipelines. That is what “PROV-O as a first-class citizen” means in this architecture.

Outside the LLM, the pipeline resolves known `th:` concepts through **`mappings/thesaurus-to-tlgd.ttl`** and emits auditable quads without polluting `tlgd-core.ttl`:

```turtle
@prefix tlgd: <https://w3id.org/tehran/tlgd#> .
@prefix th:   <https://w3id.org/tehran/thesaurus#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix mun:  <https://w3id.org/tehran/municipal/> .

mun:report-137-1405-091288 a tlgd:CitizenReport , prov:Entity ;
  tlgd:inAdminBoundary mun:District-06 ;
  tlgd:mentionsConcept th:StormDrain , th:ManholeCover , th:Clogged , th:StreetLight ;
  # Bridged via mappings/thesaurus-to-tlgd.ttl (not asserted by LLM directly)
  tlgd:affectsAssetClass tlgd:StormDrain , tlgd:ManholeCover , tlgd:StreetLight ;
  prov:wasAttributedTo mun:Connector-137-NER .
```
---
## 4. Candidate Terms Routed to `graph:conflicts` (Steward Review Queue)

Because `is_new_term = true`, these three phrases are **never auto-added** to the ontology or thesaurus. They land in the steward queue for human triage:

| Candidate Phrase | Proposed Facet | Frequency (30d) | Steward Decision (Example Outcome) |
| :--- | :--- | :--- | :--- |
| `لایروبی` *(Desilting / Dredging)* | `Activity` | `42` | **Mint new `skos:Concept`:** `th:DrainageDesilting` with `skos:broader th:MaintenanceActivity`. |
| `چراغ پایه بلند` *(High-Mast Street Light)* | `Object / Asset` | `19` | **Merge as `skos:altLabel`** on `th:StreetLight` *or* mint `th:HighMastStreetLight` if asset owners track separate SLAs. |
| `گل‌میخ‌های عابر پیاده` *(Crosswalk Studs)* | `Object / Asset` | `7` | **Add as `skos:altLabel` / `skos:narrower`** under `th:Crosswalk` (bridged to `tlgd:Crosswalk` via `mappings/thesaurus-to-tlgd.ttl`). |

---
## 5. How This Improves the Pipeline Over Time

Once a domain steward approves `لایروبی` and `چراغ پایه بلند` in `thesaurus/tlgd-thesaurus.ttl` (and CI verifies alignment via `scripts/check_vocab_drift.py`), **future *137* reports automatically match them in Step A (fast dictionary layer)**—steadily reducing LLM cost, improving recall on Tehran's colloquial Persian vocabulary, and building a true organization-wide ubiquitous language.

---
## 7. Data Governance & Licensing Isolation

To ensure legal compliance and operational safety for Tehran Municipality:

* **Public / ODbL Zone:** `osmgraph:history`, `osmgraph:current`, and `osmgraph:changeset/*` hold OSM-derived triples.

* **Private / Municipal Zone:** `graph:municipal/*` holds internal asset registers, *137* complaints, contractor SLAs, IIIF evidence links, and inspection logs.

* **Controlled Integration:** Only explicitly reconciled outputs and aggregated monitoring KPIs are materialized to public or executive dashboards.

---
## 8. Roadmap & Next Steps

* [x] Bilingual core OWL scaffolding (`ontology/tlgd-core.ttl`)
* [x] Declarative YAML mapping with Persian NLP synonyms (`mappings/osm-tags-to-tlgd.yaml`)
* [x] Named-graph PROV-O delta examples & SPARQL reconciliation update
* [ ] Add Gemini Notebook executive slides & architecture infographic (`assets/`)
* [ ] Implement streaming Python `.osc` → TriG emitter (`pipeline/osc_to_trig.py`)
* [ ] Add IIIF Presentation API 3.0 manifest template for field photos & engineering plans
* [ ] Add SHACL validation shapes (`pyshacl`) & GitHub Actions CI checks
* [ ] Launch pilot in 1–2 Tehran districts covering street lighting, storm drains, and crosswalks

---
# Maintaining Clean Boundaries: Controlled Vocabulary (`th:`) vs. Ontology (`tlgd:`)

When a controlled vocabulary and an OWL ontology evolve inside the same municipal ETL pipeline, keeping their boundaries clean prevents department jargon from breaking automated reasoning, SHACL checks, or geometry contracts.

> **Rule of Thumb:**
> * Use the **Thesaurus (`th:`)** to decide **what people call things** and how departments talk about them.
> * Use the **Ontology (`tlgd:`)** to decide **how the system validates, reasons over, and connects the data**.
> * Keep the link between them isolated in **`mappings/`**.

---
## 1. The Three-Layer Stack (For `README.md` & Stakeholders)

```text
Layer 1: Lexical & Ubiquitous Language   [ thesaurus/tlgd-thesaurus.ttl ]
          (SKOS facets, polyhierarchy, @fa/@en synonyms, 137 intake terms)
                          │
                          ▼  (aligned via mappings/thesaurus-to-tlgd.ttl)
Layer 2: Structural & Reasoning Schema   [ ontology/tlgd-core.ttl ]
          (OWL classes, GeoSPARQL, PROV-O, IIIF, SHACL contracts)
                          │
                          ▼  (executed via mappings/osm-tags-to-tlgd.yaml)
Layer 3: Pipeline & Instance Graphs      [ osmgraph:* , graph:municipal/* ]
          (Actual features, 137 records, work orders, ReconciliationLinks)
```
---
## 2. Responsibility Matrix

| Concern | Controlled Vocabulary (`thesaurus/tlgd-thesaurus.ttl`) | Alignment Bridge (`mappings/thesaurus-to-tlgd.ttl`) | Ontology (`ontology/tlgd-core.ttl`) |
| :--- | :--- | :--- | :--- |
| **Core Purpose** | Ubiquitous language, bilingual synonyms, department rollups | Decoupled crosswalk between concepts and classes | Types, geometry contracts, provenance, inference |
| **Allowed Relations** | `skos:broader` / `narrower` (polyhierarchy OK), `skos:related`, `skos:prefLabel`, `skos:altLabel`, `skos:hiddenLabel`, `skos:scopeNote` | `skos:exactMatch`, `skos:closeMatch`, `skos:broadMatch`, `skos:narrowMatch` | `rdfs:subClassOf`, `rdfs:domain` / `range`, `owl:TransitiveProperty`, `owl:inverseOf`, SHACL |
| **Change Cadence** | **Frequent** (weekly triage from *137* reports & CSVs) | **Moderate** (updated on class/concept refactors) | **Slow & Governed** (only when structural rules change) |
| **Never Put Here** | Geometry rules, `PROV-O` revision graphs, SLA rules | Instance data, raw NLP slang | Colloquial slang (`جوب`, `کانیوو`), typos, legacy phrasing |

---
## 3. Dedicated Bridge File (`mappings/thesaurus-to-tlgd.ttl`)

Do **not** hardcode `tlgd:` classes inside `thesaurus/tlgd-thesaurus.ttl`, and do **not** add `skos:altLabel` synonyms into `ontology/tlgd-core.ttl`. Isolate every link in a separate bridge file:

```turtle
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix tlgd: <https://w3id.org/tehran/tlgd#> .
@prefix th:   <https://w3id.org/tehran/thesaurus#> .

# 1. Exact 1:1 concept-to-class mapping
th:QanatSegment skos:exactMatch tlgd:QanatSegment .
th:ManholeCover skos:exactMatch tlgd:ManholeCover .

# 2. Close / contextual mapping (when the thesaurus term is broader or colloquial)
th:StormDrain skos:closeMatch tlgd:StormDrain .

# 3. Many-to-one mapping (specialized thesaurus concepts -> one structural OWL class)
th:PedestrianBridge skos:broadMatch tlgd:BridgeStructure .
th:RoadOverpass     skos:broadMatch tlgd:BridgeStructure .

# 4. Activity pillar alignments (aligned with tlgd: fine-grained activities)
th:ConstructionActivity skos:exactMatch tlgd:ConstructionActivity .
th:ObservationActivity  skos:exactMatch tlgd:ObservationActivity .
th:ResearchActivity     skos:exactMatch tlgd:ResearchActivity .
th:ReportingActivity    skos:exactMatch tlgd:ReportingActivity .

**Why this separation pays off:**
* Refactoring `tlgd:BridgeStructure` does not break the thesaurus or *137* NLP tags—only `mappings/thesaurus-to-tlgd.ttl` changes.
* Adding a second `skos:broader` heritage parent to `th:QanatSegment` never causes an OWL reasoner to infer that all drainage infrastructure is a heritage monument.
```
---
## 5. Lightweight CI Check to Prevent Drift (`scripts/check_vocab_drift.py`)

Run this check in GitHub Actions on every Pull Request touching `ontology/`, `thesaurus/`, or `mappings/`:

1. **No dangling bridge URIs:** Every subject in `mappings/thesaurus-to-tlgd.ttl` must exist as a `skos:Concept` in `thesaurus/tlgd-thesaurus.ttl`, and every `tlgd:` object must exist as an `owl:Class` in `ontology/tlgd-core.ttl`.
2. **YAML target validity:** Every `tlgd_class` referenced in `mappings/osm-tags-to-tlgd.yaml` must exist in `ontology/tlgd-core.ttl`.
3. **Synonym sync check:** Warn or fail if `alt_labels_fa` in `mappings/osm-tags-to-tlgd.yaml` diverges from `skos:altLabel` / `skos:hiddenLabel` in `thesaurus/tlgd-thesaurus.ttl` for mapped concepts.

```python
from pathlib import Path
from rdflib import Graph, Namespace, RDF, OWL
import yaml

SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
```
## 7. Data Governance & Licensing Isolation

* **Public / ODbL Zone:** `osmgraph:history`, `osmgraph:current`, and `osmgraph:changeset/*` hold OSM-derived triples.
* **Private / Municipal Zone:** `graph:municipal/*` holds internal asset registers, *137* complaints, contractor SLAs, IIIF evidence links, and inspection logs.
* **Controlled Integration:** Only explicitly reconciled outputs and aggregated monitoring KPIs are materialized to dashboards.

---

## 8. Case study from the Chapter 5 of "From Data to Descission"

### Indicator Modeling (`شاخص`) — Ontology vs. Controlled Vocabulary

**شاخص** is the Persian term corresponding to **Indicator** (also called metric or index). The source (Page 436) describes indicators in two complementary ways:

1. **Types of indicators** (absolute number, ratio, percentage, rate, average, per capita, qualitative value, composite indicator, etc.).
2. **Metadata / components** that every indicator record should carry (name, code, definition, purpose, subject domain, unit, formula, numerator/denominator, data source, owner, measurement period, spatial scope, current value, baseline, target, etc.).

These two layers map cleanly onto the separation already used in this project between the **OWL ontology** (`tlgd:`) and the **faceted SKOS thesaurus** (`th:`).

#### Design Decision

| Concern | Recommended Home | Rationale |
|---------|------------------|-----------|
| List of indicator *types* (عدد مطلق، نسبت، درصد، نرخ، میانگین، سرانه، امتیاز، مقدار کیفی، شاخص ترکیبی، …) | **Controlled vocabulary** (`th:`) | Lexical classification, bilingual labels, scope notes, examples, and easy extension without changing the ontology. |
| Structural attributes of an indicator instance (code, definition, formula, unit, data source, spatial scope, baseline, target, current value, …) | **Ontology** (`tlgd:`) | Domain/range constraints, cardinality, SHACL validation, and linking to other entities (agents, administrative boundaries, evidence, activities). |
| Controlled value lists used by some attributes (subject domains, units, spatial scopes, etc.) | **Thesaurus** (referenced from ontology properties) | Reusable controlled lists. |

The ontology defines *what an Indicator is and how it connects to the rest of the urban knowledge graph*. The thesaurus defines *how people name and classify indicators*.

#### Ontology (`tlgd:`) — Indicator Class and Properties

```turtle
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix geo:  <http://www.opengis.net/ont/geosparql#> .
@prefix tlgd: <https://w3id.org/tehran-lgd/ontology#> .

tlgd:Indicator a owl:Class ;
  rdfs:label "Indicator"@en , "شاخص"@fa ;
  rdfs:comment "A measurable indicator used for urban services monitoring, reporting, and decision support."@en ,
               "شاخص قابل اندازه‌گیری برای پایش، گزارش‌دهی و پشتیبانی تصمیم در خدمات شهری."@fa ;
  rdfs:subClassOf prov:Entity .

# --- Core identification & description ---
tlgd:indicatorCode a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range xsd:string ;
  rdfs:label "indicator code"@en , "کد شاخص"@fa .

tlgd:definition a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range xsd:string ;
  rdfs:label "definition"@en , "تعریف"@fa .

tlgd:purpose a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range xsd:string ;
  rdfs:label "purpose"@en , "هدف استفاده"@fa .

tlgd:formula a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range xsd:string ;
  rdfs:label "formula"@en , "فرمول"@fa .

tlgd:numerator a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range xsd:string ;
  rdfs:label "numerator"@en , "صورت"@fa .

tlgd:denominator a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range xsd:string ;
  rdfs:label "denominator"@en , "مخرج"@fa .

tlgd:unit a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range xsd:string ;
  rdfs:label "unit"@en , "واحد"@fa .
  # Alternative: object property pointing to a unit concept in the thesaurus

# --- Classification (points to thesaurus) ---
tlgd:hasIndicatorType a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range skos:Concept ;
  rdfs:label "has indicator type"@en , "دارای نوع شاخص"@fa .

tlgd:hasSubjectDomain a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range skos:Concept ;
  rdfs:label "has subject domain"@en , "حوزه موضوعی"@fa .

# --- Values & targets ---
tlgd:currentValue a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range xsd:decimal ;
  rdfs:label "current value"@en , "مقدار فعلی"@fa .

tlgd:baselineValue a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range xsd:decimal ;
  rdfs:label "baseline value"@en , "خط مبنا"@fa .

tlgd:targetValue a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range xsd:decimal ;
  rdfs:label "target value"@en , "مقدار هدف"@fa .

# --- Provenance, responsibility & scope ---
tlgd:hasDataSource a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range prov:Entity ;
  rdfs:label "has data source"@en , "منبع داده"@fa .

tlgd:dataOwner a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range prov:Agent ;
  rdfs:label "data owner"@en , "مالک داده"@fa .

tlgd:calculationResponsible a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range prov:Agent ;
  rdfs:label "calculation responsible"@en , "مسئول محاسبه"@fa .

tlgd:measurementPeriod a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range xsd:string ;
  rdfs:label "measurement period"@en , "دوره اندازه‌گیری"@fa .

tlgd:hasSpatialScope a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range tlgd:AdminBoundary ;
  rdfs:label "has spatial scope"@en , "قلمرو مکانی"@fa .
```

#### Controlled Vocabulary (`th:`) — Indicator Types

```turtle
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix dct:  <http://purl.org/dc/terms/> .
@prefix th:   <https://w3id.org/tehran/thesaurus#> .

th:SchemeIndicatorTypes a skos:ConceptScheme ;
  dct:title "Indicator Types"@en , "انواع شاخص"@fa .

th:Indicator a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:topConceptOf th:SchemeIndicatorTypes ;
  skos:prefLabel "Indicator"@en , "شاخص"@fa ;
  skos:exactMatch wd:Q860554 .   # performance indicator

th:AbsoluteNumber a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Absolute Number"@en , "عدد مطلق"@fa ;
  skos:scopeNote "A simple count, e.g. number of active projects."@en ;
  skos:example "تعداد پروژه‌های فعال = ۲۵۰"@fa .

th:Ratio a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Ratio"@en , "نسبت"@fa ;
  skos:example "نسبت درآمد محقق‌شده به پیش‌بینی = ۰.۹۲"@fa .

th:Percentage a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Percentage"@en , "درصد"@fa ;
  skos:example "درصد پیشرفت فیزیکی = ۶۵٪"@fa .

th:Rate a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Rate"@en , "نرخ"@fa ;
  skos:example "نرخ تصادفات = ۳.۲ مورد به ازای هر ۱۰۰۰ خودرو"@fa .

th:Average a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Average / Mean"@en , "میانگین"@fa ;
  skos:example "متوسط زمان سفر = ۴۸ دقیقه"@fa .

th:PerCapita a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Per Capita"@en , "سرانه"@fa ;
  skos:example "سرانه فضای سبز = ۲۳ مترمربع"@fa .

th:RateOfChange a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Rate of Change"@en , "نرخ تغییر"@fa ;
  skos:example "رشد درآمد نسبت به سال قبل = +۱۲٪"@fa .

th:Score a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Score"@en , "امتیاز"@fa ;
  skos:example "امتیاز رضایت شهروندان = ۴.۲ از ۵"@fa .

th:QualitativeValue a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Qualitative Value"@en , "مقدار کیفی"@fa ;
  skos:example "سطح آمادگی دیجیتال = «پیشرفته»"@fa .

th:CompositeIndicator a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Composite Indicator"@en , "شاخص ترکیبی"@fa ;
  skos:example "شاخص کیفیت زندگی = ۷۲ از ۱۰۰"@fa .
```

#### Minimal Instance Example

```turtle
@prefix tlgd: <https://w3id.org/tehran-lgd/ontology#> .
@prefix th:   <https://w3id.org/tehran/thesaurus#> .
@prefix tres: <https://w3id.org/tehran-lgd/resource/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

tres:indicator_green_space_per_capita a tlgd:Indicator ;
  rdfs:label "سرانه فضای سبز"@fa , "Green space per capita"@en ;
  tlgd:indicatorCode "ENV-GS-01" ;
  tlgd:definition "مساحت فضای سبز به ازای هر نفر در محدوده مورد نظر."@fa ;
  tlgd:hasIndicatorType th:PerCapita ;
  tlgd:unit "m²/person" ;
  tlgd:currentValue "23.0"^^xsd:decimal ;
  tlgd:baselineValue "18.5"^^xsd:decimal ;
  tlgd:targetValue "25.0"^^xsd:decimal ;
  tlgd:hasSpatialScope tres:district_20 ;
  tlgd:measurementPeriod "سالانه" .
```

Preferring typed nodes (SKOS concepts) over free-text ranges for properties such as purpose, measurement period, unit, desired direction, etc. is the cleaner design. It gives us controlled values, bilingual labels, reuse across indicators, and a clean place for Wikidata (or ISO) alignment.

### Ontology — Prefer object properties to skos:Concept

```turtle
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix tlgd: <https://w3id.org/tehran-lgd/ontology#> .

tlgd:Indicator a owl:Class ;
  rdfs:label "Indicator"@en , "شاخص"@fa ;
  rdfs:subClassOf prov:Entity ;
  skos:exactMatch <http://www.wikidata.org/entity/Q860554> .

tlgd:KPI a owl:Class ;
  rdfs:subClassOf tlgd:Indicator ;
  rdfs:label "Key Performance Indicator"@en , "شاخص کلیدی عملکرد"@fa ;
  skos:exactMatch <http://www.wikidata.org/entity/Q860554> .   # same item is commonly used

# --- Classification (already object properties) ---
tlgd:hasIndicatorType a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range skos:Concept ;
  rdfs:label "has indicator type"@en , "دارای نوع شاخص"@fa .

tlgd:hasSubjectDomain a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range skos:Concept ;
  rdfs:label "has subject domain"@en , "حوزه موضوعی"@fa .

tlgd:hasResultsChainPosition a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range skos:Concept ;
  rdfs:label "has results-chain position"@en , "جایگاه در زنجیره نتیجه"@fa .

tlgd:hasManagementLevel a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range skos:Concept ;
  rdfs:label "has management level"@en , "سطح مدیریتی"@fa .

# --- Now typed instead of free text ---
tlgd:hasPurpose a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range skos:Concept ;
  rdfs:label "has purpose"@en , "هدف استفاده"@fa .
  # points to th:SchemeIndicatorPurposes

tlgd:hasMeasurementPeriod a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range skos:Concept ;
  rdfs:label "has measurement period"@en , "دوره اندازه‌گیری"@fa .
  # points to th:SchemeMeasurementPeriods

tlgd:hasUnit a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range skos:Concept ;
  rdfs:label "has unit"@en , "واحد"@fa .
  # points to th:SchemeUnits (or reuse QUDT / custom)

tlgd:hasDesiredDirection a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range skos:Concept ;
  rdfs:label "has desired direction"@en , "جهت مطلوب"@fa .
  # higher-is-better / lower-is-better / optimal-range

tlgd:hasDisaggregationLevel a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range skos:Concept ;
  rdfs:label "has disaggregation level"@en , "سطح تفکیک"@fa .

# Keep true free-text only where it is genuinely narrative
tlgd:definition a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range xsd:string ;
  rdfs:label "definition"@en , "تعریف"@fa .

tlgd:formula a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range xsd:string ;
  rdfs:label "formula"@en , "فرمول"@fa .

tlgd:numerator a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range xsd:string ;
  rdfs:label "numerator"@en , "صورت"@fa .

tlgd:denominator a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range xsd:string ;
  rdfs:label "denominator"@en , "مخرج"@fa .

tlgd:currentValue a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range xsd:decimal ;
  rdfs:label "current value"@en , "مقدار فعلی"@fa .

tlgd:baselineValue a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range xsd:decimal ;
  rdfs:label "baseline value"@en , "خط مبنا"@fa .

tlgd:targetValue a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range xsd:decimal ;
  rdfs:label "target value"@en , "مقدار هدف"@fa .

tlgd:warningThreshold a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range xsd:decimal ;
  rdfs:label "warning threshold"@en , "آستانه هشدار"@fa .

tlgd:methodologyVersion a owl:DatatypeProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range xsd:string ;
  rdfs:label "methodology version"@en , "نسخه روش‌شناسی"@fa .

# Provenance / responsibility remain object properties
tlgd:hasDataSource a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range prov:Entity .

tlgd:dataOwner a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range prov:Agent .

tlgd:calculationResponsible a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range prov:Agent .

tlgd:hasSpatialScope a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range tlgd:AdminBoundary .
```
### Thesaurus — Schemes for the typed ranges + Wikidata links

```turtle
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix dct:  <http://purl.org/dc/terms/> .
@prefix th:   <https://w3id.org/tehran/thesaurus#> .
@prefix wd:   <http://www.wikidata.org/entity/> .

# --- Indicator Types ---
th:SchemeIndicatorTypes a skos:ConceptScheme ;
  dct:title "Indicator Types"@en , "انواع شاخص"@fa .

th:Indicator a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:topConceptOf th:SchemeIndicatorTypes ;
  skos:prefLabel "Indicator"@en , "شاخص"@fa ;
  skos:exactMatch wd:Q860554 .          # performance indicator

th:AbsoluteNumber a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Absolute Number"@en , "عدد مطلق"@fa ;
  skos:closeMatch wd:Q427661 .          # count (or leave without if too broad)

th:Ratio a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Ratio"@en , "نسبت"@fa .

th:Percentage a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Percentage"@en , "درصد"@fa ;
  skos:closeMatch wd:Q2005 .            # percentage

th:Rate a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Rate"@en , "نرخ"@fa .

th:Average a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Average / Mean"@en , "میانگین"@fa ;
  skos:closeMatch wd:Q202033 .          # average

th:PerCapita a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Per Capita"@en , "سرانه"@fa ;
  skos:exactMatch wd:Q558635 .          # per capita

th:RateOfChange a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Rate of Change"@en , "نرخ تغییر"@fa .

th:Score a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Score"@en , "امتیاز"@fa .

th:QualitativeValue a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Qualitative Value"@en , "مقدار کیفی"@fa .

th:CompositeIndicatorType a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:broader th:Indicator ;
  skos:prefLabel "Composite Indicator"@en , "شاخص ترکیبی"@fa .

# --- Measurement Periods ---
th:SchemeMeasurementPeriods a skos:ConceptScheme ;
  dct:title "Measurement Periods"@en , "دوره‌های اندازه‌گیری"@fa .

th:RealTime a skos:Concept ; skos:inScheme th:SchemeMeasurementPeriods ; skos:prefLabel "Real-time"@en , "بلادرنگ"@fa .
th:Daily a skos:Concept ; skos:inScheme th:SchemeMeasurementPeriods ; skos:prefLabel "Daily"@en , "روزانه"@fa .
th:Weekly a skos:Concept ; skos:inScheme th:SchemeMeasurementPeriods ; skos:prefLabel "Weekly"@en , "هفتگی"@fa .
th:Monthly a skos:Concept ; skos:inScheme th:SchemeMeasurementPeriods ; skos:prefLabel "Monthly"@en , "ماهانه"@fa .
th:Quarterly a skos:Concept ; skos:inScheme th:SchemeMeasurementPeriods ; skos:prefLabel "Quarterly"@en , "فصلی"@fa .
th:Annual a skos:Concept ; skos:inScheme th:SchemeMeasurementPeriods ; skos:prefLabel "Annual"@en , "سالانه"@fa .

# --- Desired Direction ---
th:SchemeDesiredDirection a skos:ConceptScheme ;
  dct:title "Desired Direction"@en , "جهت مطلوب"@fa .

th:HigherIsBetter a skos:Concept ; skos:inScheme th:SchemeDesiredDirection ; skos:prefLabel "Higher is better"@en , "افزایش مطلوب"@fa .
th:LowerIsBetter a skos:Concept ; skos:inScheme th:SchemeDesiredDirection ; skos:prefLabel "Lower is better"@en , "کاهش مطلوب"@fa .
th:OptimalRange a skos:Concept ; skos:inScheme th:SchemeDesiredDirection ; skos:prefLabel "Optimal range"@en , "محدوده بهینه"@fa .

# --- Results Chain (already sketched earlier) ---
th:SchemeResultsChain a skos:ConceptScheme ;
  dct:title "Results Chain Position"@en , "جایگاه در زنجیره نتیجه"@fa .

th:Input a skos:Concept ; skos:inScheme th:SchemeResultsChain ; skos:prefLabel "Input"@en , "ورودی"@fa .
th:Process a skos:Concept ; skos:inScheme th:SchemeResultsChain ; skos:prefLabel "Process"@en , "فرایند"@fa .
th:Output a skos:Concept ; skos:inScheme th:SchemeResultsChain ; skos:prefLabel "Output"@en , "خروجی"@fa .
th:Outcome a skos:Concept ; skos:inScheme th:SchemeResultsChain ; skos:prefLabel "Outcome"@en , "پیامد"@fa .
th:Impact a skos:Concept ; skos:inScheme th:SchemeResultsChain ; skos:prefLabel "Impact"@en , "اثر"@fa .

# --- Management Levels ---
th:SchemeManagementLevels a skos:ConceptScheme ;
  dct:title "Indicator Management Levels"@en , "سطوح مدیریتی شاخص"@fa .

th:StrategicLevel a skos:Concept ; skos:inScheme th:SchemeManagementLevels ; skos:prefLabel "Strategic"@en , "راهبردی"@fa .
th:TacticalLevel a skos:Concept ; skos:inScheme th:SchemeManagementLevels ; skos:prefLabel "Tactical"@en , "تاکتیکی"@fa .
th:OperationalLevel a skos:Concept ; skos:inScheme th:SchemeManagementLevels ; skos:prefLabel "Operational"@en , "عملیاتی"@fa .
th:CitizenTransparencyLevel a skos:Concept ; skos:inScheme th:SchemeManagementLevels ; skos:prefLabel "Citizen / Transparency"@en , "شهروندی / شفافیت"@fa .
```

### Wikidata reconciliation summary
| Local concept | Wikidata item | Relation | Notes |
| --- | --- | --- | --- |
| th:Indicator / tlgd:Indicator | Q860554 (performance indicator) | skos:exactMatch | Strongest match for municipal / KPI sense |
| th:PerCapita | Q558635 (per capita) | skos:exactMatch | Clean |
| th:Percentage | Q2005 (percentage) | skos:closeMatch | Close enough |
| th:Average | Q202033 (average) | skos:closeMatch | Acceptable |
| Most other types (Ratio, Rate, Absolute Number, Composite…) | — | — | No precise dedicated items; keep local and add skos:scopeNote |
| Results-chain terms | Logic-model literature exists but no single stable Q-items | — | Keep as local controlled concepts |


This version maximises controlled vocabulary use while still allowing free-text only for genuinely narrative fields (definition, formula, numerator/denominator). Wikidata links are added where they are reliable; others can be filled in later as the thesaurus grows.

```turtle
tres:indicator_green_space_per_capita a tlgd:Indicator ;
  rdfs:label "سرانه فضای سبز"@fa , "Green space per capita"@en ;
  tlgd:indicatorCode "ENV-GS-01" ;
  tlgd:hasIndicatorType th:PerCapita ;
  tlgd:hasMeasurementPeriod th:Annual ;
  tlgd:hasDesiredDirection th:HigherIsBetter ;
  tlgd:hasUnit th:SquareMeterPerPerson ;   # from a units scheme
  tlgd:currentValue "23.0"^^xsd:decimal ;
  tlgd:baselineValue "18.5"^^xsd:decimal ;
  tlgd:targetValue "25.0"^^xsd:decimal ;
  tlgd:hasSpatialScope tres:district_20 .
```

### class hierarchy, constraints and controlls(SHACL)
**Good concern.** Using bare `skos:Concept` as the range for properties like `hasIndicatorType` is too loose. It invites uncontrolled values, makes validation harder, and can drift into the “comprehensive trap” (everything becomes a concept, nothing is constrained).

At the same time, creating a full class hierarchy for every value list is usually overkill and less flexible than a controlled vocabulary.

#### Recommended pattern

**Keep the range as `skos:Concept`, but constrain it tightly with a dedicated ConceptScheme + SHACL (or equivalent documentation + tooling).**

This gives you:

- Precise, manageable lists (Indicator Types, Measurement Periods, Desired Direction, Subject Domains, etc.)
- Easy bilingual labels, scope notes, and Wikidata links
- Ability to add or refine terms without changing the ontology class structure
- Validation that rejects values outside the intended scheme

#### Ontology side (still lean)

```turtle
tlgd:hasIndicatorType a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ;
  rdfs:range skos:Concept ;
  rdfs:label "has indicator type"@en , "دارای نوع شاخص"@fa ;
  rdfs:comment "Must be a concept from th:SchemeIndicatorTypes."@en .
```

(The same pattern for `hasMeasurementPeriod`, `hasDesiredDirection`, `hasSubjectDomain`, etc.)

#### Thesaurus side (the actual controlled list)

```turtle
th:SchemeIndicatorTypes a skos:ConceptScheme ;
  dct:title "Indicator Types"@en , "انواع شاخص"@fa .

th:AbsoluteNumber a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:topConceptOf th:SchemeIndicatorTypes ;
  skos:prefLabel "Absolute Number"@en , "عدد مطلق"@fa .

th:Percentage a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:prefLabel "Percentage"@en , "درصد"@fa .
# ... other types
```

##### SHACL shape (the real constraint with cardinality restriction)

```turtle
tlgd:IndicatorShape a sh:NodeShape ;
  sh:targetClass tlgd:Indicator ;
  sh:property [
    sh:path tlgd:hasIndicatorType ;
    sh:class skos:Concept ;
    sh:minCount 1 ;
    sh:maxCount 1 ;
    sh:or (
      [ sh:hasValue th:AbsoluteNumber ]
      [ sh:hasValue th:Ratio ]
      [ sh:hasValue th:Percentage ]
      # or, more maintainably:
      # use a SPARQL constraint or a custom vocabulary check
    )
  ] .
```

A cleaner long-term SHACL approach is a SPARQL constraint or a simple “must be inScheme” check if your validator supports it. Many teams simply document the expected scheme and enforce it in the ETL / loading pipeline.

#### When to be more specific than `skos:Concept`

| Situation | Suggestion |
|-----------|------------|
| Small, stable list (Indicator Types, Desired Direction, Measurement Period) | Dedicated ConceptScheme + SHACL or pipeline check. Range stays `skos:Concept`. |
| Hierarchical domain that will grow (Subject Domains, Waste Management Objects, etc.) | Same: dedicated scheme with `skos:broader` / `skos:narrower`. Still range `skos:Concept`. |
| Truly structural, with its own properties and identity (an Indicator instance, a Data Source, an Agent) | Make it an OWL class (`tlgd:Indicator`, `prov:Agent`, etc.). |
| You need hard OWL reasoning over the values themselves | Rarely worth it. Prefer SKOS + SHACL. |

#### Avoiding the comprehensive trap

- Create a new ConceptScheme only when you have a clear, recurring set of values that will be reused across many indicators.
- Prefer a handful of focused schemes (Indicator Types, Subject Domains, Measurement Periods, Desired Direction, Results Chain, Management Levels) over dozens of micro-lists.
- Allow free-text only for genuinely narrative fields (definition, formula, scope notes).
- Start with the terms that appear in the book’s tables; add deeper hierarchy only when you have real instances that need it.














### Thesaurus — Indicator Types + supporting small schemes

```turtle
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix dct:  <http://purl.org/dc/terms/> .
@prefix th:   <https://w3id.org/tehran/thesaurus#> .
@prefix wd:   <http://www.wikidata.org/entity/> .

# ----- Indicator Types -----
th:SchemeIndicatorTypes a skos:ConceptScheme ;
  dct:title "Indicator Types"@en , "انواع شاخص"@fa .

th:Indicator a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:topConceptOf th:SchemeIndicatorTypes ;
  skos:prefLabel "Indicator"@en , "شاخص"@fa ;
  skos:exactMatch wd:Q860554 .

th:AbsoluteNumber a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Absolute Number"@en , "عدد مطلق"@fa .
th:Ratio a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Ratio"@en , "نسبت"@fa .
th:Percentage a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Percentage"@en , "درصد"@fa ; skos:closeMatch wd:Q2005 .
th:Rate a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Rate"@en , "نرخ"@fa .
th:Average a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Average / Mean"@en , "میانگین"@fa ; skos:closeMatch wd:Q202033 .
th:PerCapita a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Per Capita"@en , "سرانه"@fa ; skos:exactMatch wd:Q558635 .
th:RateOfChange a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Rate of Change"@en , "نرخ تغییر"@fa .
th:Score a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Score"@en , "امتیاز"@fa .
th:QualitativeValue a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Qualitative Value"@en , "مقدار کیفی"@fa .
th:CompositeIndicatorType a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Composite Indicator"@en , "شاخص ترکیبی"@fa .

# ----- Measurement Periods -----
th:SchemeMeasurementPeriods a skos:ConceptScheme ;
  dct:title "Measurement Periods"@en , "دوره‌های اندازه‌گیری"@fa .
th:RealTime a skos:Concept ; skos:inScheme th:SchemeMeasurementPeriods ; skos:prefLabel "Real-time"@en , "بلادرنگ"@fa .
th:Daily a skos:Concept ; skos:inScheme th:SchemeMeasurementPeriods ; skos:prefLabel "Daily"@en , "روزانه"@fa .
th:Monthly a skos:Concept ; skos:inScheme th:SchemeMeasurementPeriods ; skos:prefLabel "Monthly"@en , "ماهانه"@fa .
th:Annual a skos:Concept ; skos:inScheme th:SchemeMeasurementPeriods ; skos:prefLabel "Annual"@en , "سالانه"@fa .

# ----- Desired Direction -----
th:SchemeDesiredDirection a skos:ConceptScheme ;
  dct:title "Desired Direction"@en , "جهت مطلوب"@fa .
th:HigherIsBetter a skos:Concept ; skos:inScheme th:SchemeDesiredDirection ; skos:prefLabel "Higher is better"@en , "افزایش مطلوب"@fa .
th:LowerIsBetter a skos:Concept ; skos:inScheme th:SchemeDesiredDirection ; skos:prefLabel "Lower is better"@en , "کاهش مطلوب"@fa .
th:OptimalRange a skos:Concept ; skos:inScheme th:SchemeDesiredDirection ; skos:prefLabel "Optimal range"@en , "محدوده بهینه"@fa .

# ----- Indicator Roles (Core / Supporting) -----
th:SchemeIndicatorRoles a skos:ConceptScheme ;
  dct:title "Indicator Roles"@en , "نقش شاخص"@fa .
th:CoreIndicator a skos:Concept ; skos:inScheme th:SchemeIndicatorRoles ; skos:prefLabel "Core Indicator"@en , "شاخص اصلی"@fa .
th:SupportingIndicator a skos:Concept ; skos:inScheme th:SchemeIndicatorRoles ; skos:prefLabel "Supporting Indicator"@en , "شاخص پشتیبانی"@fa .
```

### Expanded Subject Domains scheme (with narrower children from the book)

```turtle
th:SchemeSubjectDomains a skos:ConceptScheme ;
  dct:title "Urban Service & ISO Subject Domains"@en , "حوزه‌های موضوعی خدمات شهری و ایزو"@fa .

# Top-level domains
th:Housing a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Housing"@en , "اسکان"@fa .
th:Health a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Health"@en , "سلامت"@fa .
th:SolidWaste a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Solid Waste"@en , "پسماند جامد"@fa .
th:Water a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Water"@en , "آب"@fa .
th:Wastewater a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Wastewater"@en , "فاضلاب"@fa .
th:Transport a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Transport"@en , "حمل و نقل"@fa .
th:Energy a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Energy"@en , "انرژی"@fa .
th:EnvironmentClimate a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Environment & Climate"@en , "محیط‌زیست و تغییر اقلیم"@fa .
th:Governance a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Governance"@en , "حکمرانی"@fa .
th:Finance a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Finance"@en , "امور مالی"@fa .
th:Education a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Education"@en , "آموزش"@fa .
th:SportsCulture a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Sports & Culture"@en , "ورزش و فرهنگ"@fa .
th:Telecommunications a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Telecommunications"@en , "مخابرات / ارتباطات"@fa .
th:UrbanPlanning a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Urban Planning"@en , "برنامه‌ریزی شهری"@fa .
th:Safety a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Safety"@en , "ایمنی"@fa .
th:AgricultureFoodSecurity a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Agriculture & Food Security"@en , "کشاورزی و امنیت غذایی"@fa .

# ----- Narrower children (selected from the book’s indicator lists) -----

# Housing
th:InadequateHousing a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Housing ;
  skos:prefLabel "Inadequate Housing"@en , "اسکان نامناسب"@fa .
th:AffordableHousing a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Housing ;
  skos:prefLabel "Affordable Housing"@en , "مسکن قابل استطاعت"@fa .
th:Homelessness a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Housing ;
  skos:prefLabel "Homelessness"@en , "بی‌خانمانی"@fa .

# Health
th:LifeExpectancy a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Health ;
  skos:prefLabel "Life Expectancy"@en , "امید به زندگی"@fa .
th:HospitalBeds a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Health ;
  skos:prefLabel "Hospital Beds"@en , "تخت‌های بیمارستانی"@fa .
th:Physicians a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Health ;
  skos:prefLabel "Physicians"@en , "پزشکان"@fa .
th:UnderFiveMortality a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Health ;
  skos:prefLabel "Under-five Mortality"@en , "مرگ و میر کودکان زیر پنج سال"@fa .

# Solid Waste
th:RegularWasteCollection a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:SolidWaste ;
  skos:prefLabel "Regular Waste Collection"@en , "جمع‌آوری منظم پسماند"@fa .
th:WasteRecycling a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:SolidWaste ;
  skos:prefLabel "Waste Recycling"@en , "بازیافت پسماند"@fa .
th:SanitaryLandfill a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:SolidWaste ;
  skos:prefLabel "Sanitary Landfill"@en , "دفن بهداشتی"@fa .
th:WasteToEnergy a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:SolidWaste ;
  skos:prefLabel "Waste to Energy"@en , "تبدیل پسماند به انرژی"@fa .

# Water
th:DrinkingWaterAccess a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Water ;
  skos:prefLabel "Drinking Water Access"@en , "دسترسی به آب آشامیدنی"@fa .
th:ImprovedWaterSource a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Water ;
  skos:prefLabel "Improved Water Source"@en , "منبع آبی بهبودیافته"@fa .
th:DomesticWaterConsumption a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Water ;
  skos:prefLabel "Domestic Water Consumption"@en , "مصرف آب خانگی"@fa .
th:WaterQualityCompliance a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Water ;
  skos:prefLabel "Water Quality Compliance"@en , "انطباق کیفیت آب"@fa .

# Transport
th:PublicTransportCoverage a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Transport ;
  skos:prefLabel "Public Transport Coverage"@en , "پوشش حمل و نقل عمومی"@fa .
th:LowEmissionVehicles a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Transport ;
  skos:prefLabel "Low-Emission Vehicles"@en , "وسایل نقلیه کم‌انتشار"@fa .
th:RealTimeTrafficInfo a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Transport ;
  skos:prefLabel "Real-time Traffic Information"@en , "اطلاعات ترافیکی بلادرنگ"@fa .

# Energy
th:EnergyFromWaste a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Energy ;
  skos:prefLabel "Energy from Waste"@en , "انرژی از پسماند"@fa .
th:SmartEnergyMeters a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Energy ;
  skos:prefLabel "Smart Energy Meters"@en , "کنتور هوشمند انرژی"@fa .
th:StreetLightingManagement a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Energy ;
  skos:prefLabel "Street Lighting Management"@en , "مدیریت روشنایی معابر"@fa .

# Governance
th:OpenData a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Governance ;
  skos:prefLabel "Open Data"@en , "داده باز"@fa .
th:OnlineServices a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Governance ;
  skos:prefLabel "Online Services"@en , "خدمات آنلاین"@fa .
th:CitizenParticipation a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Governance ;
  skos:prefLabel "Citizen Participation"@en , "مشارکت شهروندان"@fa .

# Additional narrower examples can be added the same way as you process more indicator lists.
```

### Usage example

```turtle
tres:ind_green_space_per_capita a tlgd:Indicator ;
  tlgd:indicatorCode "ENV-GS-01" ;
  tlgd:hasIndicatorType th:PerCapita ;
  tlgd:hasSubjectDomain th:EnvironmentClimate ;
  tlgd:hasMeasurementPeriod th:Annual ;
  tlgd:hasDesiredDirection th:HigherIsBetter ;
  tlgd:indicatorRole th:CoreIndicator ;
  tlgd:currentValue "23.0"^^xsd:decimal .
```

This keeps the ontology stable, puts the decomposition work in the thesaurus, and gives you a clear place to grow the Subject Domains hierarchy as you continue extracting from the source book.

### More complete example

```turtle
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix dct:  <http://purl.org/dc/terms/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix sh:   <http://www.w3.org/ns/shacl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix tlgd: <https://w3id.org/tehran-lgd/ontology#> .
@prefix th:   <https://w3id.org/tehran/thesaurus#> .
@prefix wd:   <http://www.wikidata.org/entity/> .

# =============================================================================
# ONTOLOGY
# =============================================================================

tlgd:Indicator a owl:Class ;
  rdfs:label "Indicator"@en , "شاخص"@fa ;
  rdfs:subClassOf prov:Entity ;
  skos:exactMatch wd:Q860554 .

tlgd:KPI a owl:Class ;
  rdfs:subClassOf tlgd:Indicator ;
  rdfs:label "Key Performance Indicator"@en , "شاخص کلیدی عملکرد"@fa ;
  skos:exactMatch wd:Q860554 .

tlgd:CompositeIndicator a owl:Class ;
  rdfs:subClassOf tlgd:Indicator ;
  rdfs:label "Composite Indicator"@en , "شاخص ترکیبی"@fa .

# --- Properties (range = skos:Concept; constrained by scheme) ---
tlgd:hasIndicatorType a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range skos:Concept ;
  rdfs:label "has indicator type"@en , "دارای نوع شاخص"@fa ;
  rdfs:comment "Must belong to th:SchemeIndicatorTypes."@en .

tlgd:hasSubjectDomain a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range skos:Concept ;
  rdfs:label "has subject domain"@en , "حوزه موضوعی"@fa ;
  rdfs:comment "Must belong to th:SchemeSubjectDomains."@en .

tlgd:hasMeasurementPeriod a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range skos:Concept ;
  rdfs:label "has measurement period"@en , "دوره اندازه‌گیری"@fa ;
  rdfs:comment "Must belong to th:SchemeMeasurementPeriods."@en .

tlgd:hasDesiredDirection a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range skos:Concept ;
  rdfs:label "has desired direction"@en , "جهت مطلوب"@fa ;
  rdfs:comment "Must belong to th:SchemeDesiredDirection."@en .

tlgd:hasResultsChainPosition a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range skos:Concept ;
  rdfs:label "has results-chain position"@en , "جایگاه در زنجیره نتیجه"@fa ;
  rdfs:comment "Must belong to th:SchemeResultsChain."@en .

tlgd:hasManagementLevel a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range skos:Concept ;
  rdfs:label "has management level"@en , "سطح مدیریتی"@fa ;
  rdfs:comment "Must belong to th:SchemeManagementLevels."@en .

tlgd:indicatorRole a owl:ObjectProperty ;
  rdfs:domain tlgd:Indicator ; rdfs:range skos:Concept ;
  rdfs:label "indicator role"@en , "نقش شاخص"@fa ;
  rdfs:comment "Must belong to th:SchemeIndicatorRoles (Core / Supporting)."@en .

# Narrative / numeric fields
tlgd:indicatorCode a owl:DatatypeProperty ; rdfs:domain tlgd:Indicator ; rdfs:range xsd:string .
tlgd:definition a owl:DatatypeProperty ; rdfs:domain tlgd:Indicator ; rdfs:range xsd:string .
tlgd:formula a owl:DatatypeProperty ; rdfs:domain tlgd:Indicator ; rdfs:range xsd:string .
tlgd:numerator a owl:DatatypeProperty ; rdfs:domain tlgd:Indicator ; rdfs:range xsd:string .
tlgd:denominator a owl:DatatypeProperty ; rdfs:domain tlgd:Indicator ; rdfs:range xsd:string .
tlgd:currentValue a owl:DatatypeProperty ; rdfs:domain tlgd:Indicator ; rdfs:range xsd:decimal .
tlgd:baselineValue a owl:DatatypeProperty ; rdfs:domain tlgd:Indicator ; rdfs:range xsd:decimal .
tlgd:targetValue a owl:DatatypeProperty ; rdfs:domain tlgd:Indicator ; rdfs:range xsd:decimal .
tlgd:warningThreshold a owl:DatatypeProperty ; rdfs:domain tlgd:Indicator ; rdfs:range xsd:decimal .
tlgd:methodologyVersion a owl:DatatypeProperty ; rdfs:domain tlgd:Indicator ; rdfs:range xsd:string .

tlgd:hasDataSource a owl:ObjectProperty ; rdfs:domain tlgd:Indicator ; rdfs:range prov:Entity .
tlgd:dataOwner a owl:ObjectProperty ; rdfs:domain tlgd:Indicator ; rdfs:range prov:Agent .
tlgd:calculationResponsible a owl:ObjectProperty ; rdfs:domain tlgd:Indicator ; rdfs:range prov:Agent .
tlgd:hasSpatialScope a owl:ObjectProperty ; rdfs:domain tlgd:Indicator ; rdfs:range tlgd:AdminBoundary .

# =============================================================================
# THESAURUS
# =============================================================================

# ----- Indicator Types -----
th:SchemeIndicatorTypes a skos:ConceptScheme ;
  dct:title "Indicator Types"@en , "انواع شاخص"@fa .

th:Indicator a skos:Concept ;
  skos:inScheme th:SchemeIndicatorTypes ;
  skos:topConceptOf th:SchemeIndicatorTypes ;
  skos:prefLabel "Indicator"@en , "شاخص"@fa ;
  skos:exactMatch wd:Q860554 .

th:AbsoluteNumber a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Absolute Number"@en , "عدد مطلق"@fa .
th:Ratio a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Ratio"@en , "نسبت"@fa .
th:Percentage a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Percentage"@en , "درصد"@fa ; skos:closeMatch wd:Q2005 .
th:Rate a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Rate"@en , "نرخ"@fa .
th:Average a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Average / Mean"@en , "میانگین"@fa ; skos:closeMatch wd:Q202033 .
th:PerCapita a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Per Capita"@en , "سرانه"@fa ; skos:exactMatch wd:Q558635 .
th:RateOfChange a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Rate of Change"@en , "نرخ تغییر"@fa .
th:Score a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Score"@en , "امتیاز"@fa .
th:QualitativeValue a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Qualitative Value"@en , "مقدار کیفی"@fa .
th:CompositeIndicatorType a skos:Concept ; skos:inScheme th:SchemeIndicatorTypes ; skos:broader th:Indicator ;
  skos:prefLabel "Composite Indicator"@en , "شاخص ترکیبی"@fa .

# ----- Measurement Periods -----
th:SchemeMeasurementPeriods a skos:ConceptScheme ;
  dct:title "Measurement Periods"@en , "دوره‌های اندازه‌گیری"@fa .
th:RealTime a skos:Concept ; skos:inScheme th:SchemeMeasurementPeriods ; skos:prefLabel "Real-time"@en , "بلادرنگ"@fa .
th:Daily a skos:Concept ; skos:inScheme th:SchemeMeasurementPeriods ; skos:prefLabel "Daily"@en , "روزانه"@fa .
th:Monthly a skos:Concept ; skos:inScheme th:SchemeMeasurementPeriods ; skos:prefLabel "Monthly"@en , "ماهانه"@fa .
th:Annual a skos:Concept ; skos:inScheme th:SchemeMeasurementPeriods ; skos:prefLabel "Annual"@en , "سالانه"@fa .

# ----- Desired Direction -----
th:SchemeDesiredDirection a skos:ConceptScheme ;
  dct:title "Desired Direction"@en , "جهت مطلوب"@fa .
th:HigherIsBetter a skos:Concept ; skos:inScheme th:SchemeDesiredDirection ; skos:prefLabel "Higher is better"@en , "افزایش مطلوب"@fa .
th:LowerIsBetter a skos:Concept ; skos:inScheme th:SchemeDesiredDirection ; skos:prefLabel "Lower is better"@en , "کاهش مطلوب"@fa .
th:OptimalRange a skos:Concept ; skos:inScheme th:SchemeDesiredDirection ; skos:prefLabel "Optimal range"@en , "محدوده بهینه"@fa .

# ----- Indicator Roles -----
th:SchemeIndicatorRoles a skos:ConceptScheme ;
  dct:title "Indicator Roles"@en , "نقش شاخص"@fa .
th:CoreIndicator a skos:Concept ; skos:inScheme th:SchemeIndicatorRoles ; skos:prefLabel "Core Indicator"@en , "شاخص اصلی"@fa .
th:SupportingIndicator a skos:Concept ; skos:inScheme th:SchemeIndicatorRoles ; skos:prefLabel "Supporting Indicator"@en , "شاخص پشتیبانی"@fa .

# ----- Results Chain -----
th:SchemeResultsChain a skos:ConceptScheme ;
  dct:title "Results Chain Position"@en , "جایگاه در زنجیره نتیجه"@fa .
th:Input a skos:Concept ; skos:inScheme th:SchemeResultsChain ; skos:prefLabel "Input"@en , "ورودی"@fa .
th:Process a skos:Concept ; skos:inScheme th:SchemeResultsChain ; skos:prefLabel "Process"@en , "فرایند"@fa .
th:Output a skos:Concept ; skos:inScheme th:SchemeResultsChain ; skos:prefLabel "Output"@en , "خروجی"@fa .
th:Outcome a skos:Concept ; skos:inScheme th:SchemeResultsChain ; skos:prefLabel "Outcome"@en , "پیامد"@fa .
th:Impact a skos:Concept ; skos:inScheme th:SchemeResultsChain ; skos:prefLabel "Impact"@en , "اثر"@fa .

# ----- Management Levels -----
th:SchemeManagementLevels a skos:ConceptScheme ;
  dct:title "Indicator Management Levels"@en , "سطوح مدیریتی شاخص"@fa .
th:StrategicLevel a skos:Concept ; skos:inScheme th:SchemeManagementLevels ; skos:prefLabel "Strategic"@en , "راهبردی"@fa .
th:TacticalLevel a skos:Concept ; skos:inScheme th:SchemeManagementLevels ; skos:prefLabel "Tactical"@en , "تاکتیکی"@fa .
th:OperationalLevel a skos:Concept ; skos:inScheme th:SchemeManagementLevels ; skos:prefLabel "Operational"@en , "عملیاتی"@fa .
th:CitizenTransparencyLevel a skos:Concept ; skos:inScheme th:SchemeManagementLevels ; skos:prefLabel "Citizen / Transparency"@en , "شهروندی / شفافیت"@fa .

# =============================================================================
# SUBJECT DOMAINS (expanded with narrower children)
# =============================================================================

th:SchemeSubjectDomains a skos:ConceptScheme ;
  dct:title "Urban Service & ISO Subject Domains"@en , "حوزه‌های موضوعی خدمات شهری و ایزو"@fa .

# --- Top-level ---
th:Housing a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Housing"@en , "اسکان"@fa .
th:Health a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Health"@en , "سلامت"@fa .
th:SolidWaste a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Solid Waste"@en , "پسماند جامد"@fa .
th:Water a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Water"@en , "آب"@fa .
th:Wastewater a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Wastewater"@en , "فاضلاب"@fa .
th:Transport a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Transport"@en , "حمل و نقل"@fa .
th:Energy a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Energy"@en , "انرژی"@fa .
th:EnvironmentClimate a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Environment & Climate"@en , "محیط‌زیست و تغییر اقلیم"@fa .
th:Governance a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Governance"@en , "حکمرانی"@fa .
th:Finance a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Finance"@en , "امور مالی"@fa .
th:Education a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Education"@en , "آموزش"@fa .
th:SportsCulture a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Sports & Culture"@en , "ورزش و فرهنگ"@fa .
th:Telecommunications a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Telecommunications"@en , "مخابرات / ارتباطات"@fa .
th:UrbanPlanning a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Urban Planning"@en , "برنامه‌ریزی شهری"@fa .
th:Safety a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Safety"@en , "ایمنی"@fa .
th:AgricultureFoodSecurity a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:topConceptOf th:SchemeSubjectDomains ;
  skos:prefLabel "Agriculture & Food Security"@en , "کشاورزی و امنیت غذایی"@fa .

# --- Narrower children ---

# Housing
th:InadequateHousing a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Housing ;
  skos:prefLabel "Inadequate Housing"@en , "اسکان نامناسب"@fa .
th:AffordableHousing a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Housing ;
  skos:prefLabel "Affordable Housing"@en , "مسکن قابل استطاعت"@fa .
th:Homelessness a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Housing ;
  skos:prefLabel "Homelessness"@en , "بی‌خانمانی"@fa .

# Health
th:LifeExpectancy a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Health ;
  skos:prefLabel "Life Expectancy"@en , "امید به زندگی"@fa .
th:HospitalBeds a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Health ;
  skos:prefLabel "Hospital Beds"@en , "تخت‌های بیمارستانی"@fa .
th:Physicians a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Health ;
  skos:prefLabel "Physicians"@en , "پزشکان"@fa .
th:UnderFiveMortality a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Health ;
  skos:prefLabel "Under-five Mortality"@en , "مرگ و میر کودکان زیر پنج سال"@fa .
th:NursesMidwives a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Health ;
  skos:prefLabel "Nurses and Midwives"@en , "پرستار و ماما"@fa .

# Solid Waste
th:RegularWasteCollection a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:SolidWaste ;
  skos:prefLabel "Regular Waste Collection"@en , "جمع‌آوری منظم پسماند"@fa .
th:WasteRecycling a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:SolidWaste ;
  skos:prefLabel "Waste Recycling"@en , "بازیافت پسماند"@fa .
th:SanitaryLandfill a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:SolidWaste ;
  skos:prefLabel "Sanitary Landfill"@en , "دفن بهداشتی"@fa .
th:WasteToEnergy a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:SolidWaste ;
  skos:prefLabel "Waste to Energy"@en , "تبدیل پسماند به انرژی"@fa .
th:OpenDumping a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:SolidWaste ;
  skos:prefLabel "Open Dumping"@en , "دفع روباز"@fa .

# Water
th:DrinkingWaterAccess a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Water ;
  skos:prefLabel "Drinking Water Access"@en , "دسترسی به آب آشامیدنی"@fa .
th:ImprovedWaterSource a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Water ;
  skos:prefLabel "Improved Water Source"@en , "منبع آبی بهبودیافته"@fa .
th:DomesticWaterConsumption a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Water ;
  skos:prefLabel "Domestic Water Consumption"@en , "مصرف آب خانگی"@fa .
th:WaterQualityCompliance a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Water ;
  skos:prefLabel "Water Quality Compliance"@en , "انطباق کیفیت آب"@fa .
th:WaterInterruption a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Water ;
  skos:prefLabel "Water Interruption Hours"@en , "ساعات قطعی آب"@fa .

# Wastewater
th:WastewaterTreatment a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Wastewater ;
  skos:prefLabel "Wastewater Treatment"@en , "تصفیه فاضلاب"@fa .
th:WastewaterReuse a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Wastewater ;
  skos:prefLabel "Wastewater Reuse"@en , "استفاده مجدد از فاضلاب"@fa .
th:CentralizedTreatment a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Wastewater ;
  skos:prefLabel "Centralized Treatment"@en , "تصفیه متمرکز"@fa .

# Transport
th:PublicTransportCoverage a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Transport ;
  skos:prefLabel "Public Transport Coverage"@en , "پوشش حمل و نقل عمومی"@fa .
th:LowEmissionVehicles a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Transport ;
  skos:prefLabel "Low-Emission Vehicles"@en , "وسایل نقلیه کم‌انتشار"@fa .
th:RealTimeTrafficInfo a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Transport ;
  skos:prefLabel "Real-time Traffic Information"@en , "اطلاعات ترافیکی بلادرنگ"@fa .
th:SharedMobility a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Transport ;
  skos:prefLabel "Shared Mobility"@en , "حمل و نقل اشتراکی"@fa .
th:SmartTrafficLights a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Transport ;
  skos:prefLabel "Smart Traffic Lights"@en , "چراغ‌های راهنمایی هوشمند"@fa .

# Energy
th:EnergyFromWaste a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Energy ;
  skos:prefLabel "Energy from Waste"@en , "انرژی از پسماند"@fa .
th:SmartEnergyMeters a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Energy ;
  skos:prefLabel "Smart Energy Meters"@en , "کنتور هوشمند انرژی"@fa .
th:StreetLightingManagement a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Energy ;
  skos:prefLabel "Street Lighting Management"@en , "مدیریت روشنایی معابر"@fa .
th:DecentralizedEnergy a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Energy ;
  skos:prefLabel "Decentralized Energy"@en , "تولید برق غیرمتمرکز"@fa .
th:EVChargingStations a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Energy ;
  skos:prefLabel "EV Charging Stations"@en , "ایستگاه‌های شارژ خودرو برقی"@fa .

# Environment & Climate
th:AirQualityMonitoring a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:EnvironmentClimate ;
  skos:prefLabel "Air Quality Monitoring"@en , "پایش کیفیت هوا"@fa .
th:GreenBuildings a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:EnvironmentClimate ;
  skos:prefLabel "Green Buildings"@en , "ساختمان‌های سبز"@fa .

# Governance
th:OpenData a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Governance ;
  skos:prefLabel "Open Data"@en , "داده باز"@fa .
th:OnlineServices a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Governance ;
  skos:prefLabel "Online Services"@en , "خدمات آنلاین"@fa .
th:CitizenParticipation a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Governance ;
  skos:prefLabel "Citizen Participation"@en , "مشارکت شهروندان"@fa .
th:OnlinePermits a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Governance ;
  skos:prefLabel "Online Permits"@en , "مجوزهای آنلاین"@fa .

# Finance
th:ElectronicInvoicing a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Finance ;
  skos:prefLabel "Electronic Invoicing"@en , "فاکتور الکترونیکی"@fa .
th:RevenueCollection a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Finance ;
  skos:prefLabel "Revenue Collection"@en , "جمع‌آوری درآمد"@fa .

# Education
th:DigitalSkills a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Education ;
  skos:prefLabel "Digital Skills"@en , "مهارت‌های دیجیتال"@fa .
th:STEMGraduates a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Education ;
  skos:prefLabel "STEM Graduates"@en , "فارغ‌التحصیلان STEM"@fa .

# Sports & Culture
th:CulturalFacilities a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:SportsCulture ;
  skos:prefLabel "Cultural Facilities"@en , "تأسیسات فرهنگی"@fa .
th:OnlineCulturalBookings a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:SportsCulture ;
  skos:prefLabel "Online Cultural Bookings"@en , "رزرو آنلاین تأسیسات فرهنگی"@fa .
th:DigitizedCulturalRecords a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:SportsCulture ;
  skos:prefLabel "Digitized Cultural Records"@en , "سوابق فرهنگی دیجیتال‌شده"@fa .
th:PublicLibraryUsers a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:SportsCulture ;
  skos:prefLabel "Public Library Users"@en , "کاربران کتابخانه عمومی"@fa .

# Telecommunications
th:BroadbandAccess a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Telecommunications ;
  skos:prefLabel "Broadband Access"@en , "دسترسی به اینترنت پهن‌باند"@fa .
th:MunicipalInternetCoverage a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Telecommunications ;
  skos:prefLabel "Municipal Internet Coverage"@en , "پوشش اینترنت شهرداری"@fa .
th:CoverageGaps a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Telecommunications ;
  skos:prefLabel "Coverage Gaps"@en , "مناطق بدون پوشش"@fa .

# Urban Planning
th:ParticipatoryPlanning a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:UrbanPlanning ;
  skos:prefLabel "Participatory Planning"@en , "برنامه‌ریزی مشارکتی"@fa .
th:OnlineBuildingPermits a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:UrbanPlanning ;
  skos:prefLabel "Online Building Permits"@en , "مجوز ساختمانی آنلاین"@fa .

# Safety
th:Firefighters a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Safety ;
  skos:prefLabel "Firefighters"@en , "آتش‌نشانان"@fa .
th:PoliceOfficers a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Safety ;
  skos:prefLabel "Police Officers"@en , "نیروهای پلیس"@fa .
th:EmergencyResponseTime a skos:Concept ; skos:inScheme th:SchemeSubjectDomains ; skos:broader th:Safety ;
  skos:prefLabel "Emergency Response Time"@en , "زمان پاسخگویی اضطراری"@fa .
```
#### Minimum instance example

```turtle
tres:ind_green_space_per_capita a tlgd:Indicator ;
  tlgd:indicatorCode "ENV-GS-01" ;
  tlgd:hasIndicatorType th:PerCapita ;
  tlgd:hasSubjectDomain th:EnvironmentClimate ;
  tlgd:hasMeasurementPeriod th:Annual ;
  tlgd:hasDesiredDirection th:HigherIsBetter ;
  tlgd:indicatorRole th:CoreIndicator ;
  tlgd:currentValue "23.0"^^xsd:decimal .

```

#### Hierarchical structure of oue sample Ontology

```mermaid
classDiagram
    direction TB

    class Indicator {
        +indicatorCode
        +definition
        +formula
        +currentValue
        +baselineValue
        +targetValue
    }

    class KPI
    class CompositeIndicator

    class Agent
    class Entity
    class AdminBoundary

    Indicator <|-- KPI
    Indicator <|-- CompositeIndicator
    Indicator --> prov_Entity : subClassOf

    Indicator --> skos_Concept : hasIndicatorType
    Indicator --> skos_Concept : hasSubjectDomain
    Indicator --> skos_Concept : hasMeasurementPeriod
    Indicator --> skos_Concept : hasDesiredDirection
    Indicator --> skos_Concept : hasResultsChainPosition
    Indicator --> skos_Concept : hasManagementLevel
    Indicator --> skos_Concept : indicatorRole

    Indicator --> Agent : dataOwner
    Indicator --> Agent : calculationResponsible
    Indicator --> Entity : hasDataSource
    Indicator --> AdminBoundary : hasSpatialScope

    class SchemeIndicatorTypes {
        AbsoluteNumber
        Ratio
        Percentage
        Rate
        Average
        PerCapita
        RateOfChange
        Score
        QualitativeValue
        CompositeIndicatorType
    }

    class SchemeSubjectDomains {
        Housing
        Health
        SolidWaste
        Water
        Wastewater
        Transport
        Energy
        EnvironmentClimate
        Governance
        Finance
        Education
        SportsCulture
        Telecommunications
        UrbanPlanning
        Safety
        AgricultureFoodSecurity
    }

    class SchemeMeasurementPeriods {
        RealTime
        Daily
        Monthly
        Annual
    }

    class SchemeDesiredDirection {
        HigherIsBetter
        LowerIsBetter
        OptimalRange
    }

    class SchemeIndicatorRoles {
        CoreIndicator
        SupportingIndicator
    }

    class SchemeResultsChain {
        Input
        Process
        Output
        Outcome
        Impact
    }

    class SchemeManagementLevels {
        StrategicLevel
        TacticalLevel
        OperationalLevel
        CitizenTransparencyLevel
    }

    skos_Concept <|-- SchemeIndicatorTypes
    skos_Concept <|-- SchemeSubjectDomains
    skos_Concept <|-- SchemeMeasurementPeriods
    skos_Concept <|-- SchemeDesiredDirection
    skos_Concept <|-- SchemeIndicatorRoles
    skos_Concept <|-- SchemeResultsChain
    skos_Concept <|-- SchemeManagementLevels

    note for Indicator "Range of classification properties is skos:Concept\nconstrained to the corresponding ConceptScheme"

```


## 9. Roadmap & Next Steps (`v0.1.0-demo` Readiness)

- [x] Bilingual core OWL scaffolding (`ontology/tlgd-core.ttl`)
- [x] Declarative YAML mapping with Persian NLP synonyms (`mappings/osm-tags-to-tlgd.yaml`)
- [x] Named-graph PROV-O delta examples & SPARQL reconciliation update
- [ ] Freeze `v0.1.0-demo`: align prefixes/IRIs/paths across all files & add a `LICENSE` file
- [ ] Add Gemini Notebook executive slides & architecture infographic (`assets/`)
- [ ] Implement minimal vertical slice: streaming Python `.osc` → TriG emitter (`pipeline/osc_to_trig.py`)
- [ ] Add SHACL validation shapes (`pyshacl`) & GitHub Actions CI checks
- [ ] Add IIIF Presentation API 3.0 manifest template for field photos & engineering plans
- [ ] Launch pilot in 1–2 Tehran districts covering street lighting, storm drains, and crosswalks