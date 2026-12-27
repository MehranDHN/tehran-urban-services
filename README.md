# Tehran Urban Services Ontology (`tlgd:`) & Semantic ETL Platform

> **An OWL-compliant, LinkedGeoData-inspired Knowledge Management & Monitoring Framework for Urban Maintenance in Tehran Municipality**

## 1. Executive Summary & Vision

Urban management and maintenance in megacities like Tehran suffer from **data fragmentation**: road inventories, drainage networks, street furniture, contractor logs, field evidence (photos, drawings, videos), and citizen reports (e.g., *137* intake) live in disconnected silos with incompatible schemas.

![Tehran Urban Services Ontology](/img/slide1.jpg)

This project proposes an **ontology-based, OWL-compliant Urban Services framework** that serves as a **semantic integration and monitoring layer**—not a replacement for existing municipal GIS/CAD systems. It combines:

1. **A Formal Urban Ontology (`tlgd:`):** Bilingual (`@en` / `@fa`), OWL-compliant modeling of granular urban assets, fine-grained operational activities, **IIIF-backed document & evidence archives**, administrative boundaries (`admin_level` / Districts 1–22 / *Mahalleh*), and W3C PROV-O revision history.

2. **A Modular State-Machine ETL Pipeline:** An isolated, extendable orchestration workflow using multiple connectors to harvest **structured, semi-structured, and unstructured data**.

3. **Strict OSM-Compatible Data Isolation:** Continuous synchronization with public **OpenStreetMap (OSM)** diffs (ODbL) while keeping **proprietary municipal data strictly separated** in isolated named graphs—merged only inside a controlled **Data Enrichment & Integration Module** for exact observation, monitoring, and materialization to dashboards.

## 2. Why OpenStreetMap & VGI Workflows? (Architectural Inspiration)

OpenStreetMap (OSM) is one of the most successful **Volunteered Geographic Information (VGI)** and distributed knowledge-management systems in history. Rather than imposing a rigid, centralized database lock-in, OSM thrives because of three core principles that this platform adapts for **municipal knowledge management**:

| OSM / VGI Principle | How It Works in OSM | How We Adapt It for Tehran Municipality | 
| ----- | ----- | ----- | 
| **Flexible Primitive + Tag Model** | Simple geometry primitives (`node`, `way`, `relation`) enriched with open `key=value` tags. | Keep private municipal schemas flexible and **OSM-compatible**, mapping domain-specific tags cleanly into formal `tlgd:` OWL classes. | 
| **Changeset-Based Provenance** | Every edit is grouped into a `changeset` with `version`, `timestamp`, and `uid`. | Every municipal inspection, 137 report, repair work order, or OSM diff produces an immutable `prov:Entity` revision linked to a `prov:Activity`. | 
| **Continuous Incremental Diffs** | Minutely/hourly `.osc` replication feeds keep global mirrors live without full reloads. | Our state-machine pipeline applies incremental deltas to named graphs (`osmgraph:history`, `osmgraph:current`), enabling near-real-time monitoring. | 

By pairing OSM's battle-tested **change-tracking workflow** with **LinkedGeoData (LGD)** semantic lifting, Tehran Municipality gains a living, auditable **Urban Knowledge Graph** where every asset state, document evidence, and maintenance decision is traceable.


![Three layers Architecture](/img/slide4.jpg)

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
    class PublicServiceFacility["tlgd:PublicServiceFacility (خدمات عمومی)"]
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
| **`tlgd:PublicServiceFacility`** | **مرکز خدمات عمومی** | `amenity=*` (civic/utility services), `office=government` | Superclass for municipal/public service points (clinics, libraries, 137/service centers). | 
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
| `tlgd:hasEvidence` | `prov:Entity` or `prov:Activity` | `tlgd:DocumentEvidence` | دارای مستند/مدرک | Attaches IIIF-backed photos, PDFs, drawings, or videos to reports, assets, or repair activities. |
| `tlgd:executesTask` | `tlgd:ConstructionActivity` | `tlgd:MaintenanceTask` | اجرای دستور کار | Links field execution (`عملیات عمرانی`) to the authorized maintenance work order. |
| `tlgd:evaluatedBy` | `tlgd:MunicipalAsset` | `tlgd:ObservationActivity` | ارزیابی‌شده توسط | Tracks inspection lineage (`عملیات نظارت`) and condition assessments. |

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

OpenStreetMap uses the `admin_level` tag (`boundary=administrative`) to nest geographic jurisdictions. In Tehran Municipality, mapping `admin_level` explicitly into `tlgd:AdminBoundary` subclasses bridges global OSM harvesting with local operational accountability (**منطقه، ناحیه، محله**):

| Operational Tier | Persian Term | `tlgd:` Class | Typical OSM `admin_level` | Municipal Role |
| :--- | :--- | :--- | :--- | :--- |
| **City / Municipality** | شهر / کلان‌شهر تهران | `tlgd:CityBoundary` | `admin_level=6` or `8` (verify per region) | Overall harvest bounding scope and city-wide KPI dashboards. |
| **District (1–22)** | **منطقه** | `tlgd:MunicipalityDistrict` | `admin_level=9` *(configurable)* | Primary budget, contractor, and SLA authority (`THR-D01` … `THR-D22`). |
| **Sub-district / Zone** | **ناحیه** | `tlgd:SubDistrict` | `admin_level=10` *(or municipal overlay)* | Operational dispatch unit (e.g., street sweeping, drainage, inspection crews). |
| **Neighborhood** | **محله** | `tlgd:Neighborhood` | `admin_level=10` / `11` or `place=neighbourhood` | Community-facing reporting, 137 complaint clustering, and citizen dashboards. |

> **Governance note:** OSM community `admin_level` tagging does not always match Tehran Municipality's official internal boundaries for **ناحیه** and **محله**. Keep OSM boundary polygons in the public OSM graph and authoritative municipal boundary polygons in the private municipal graph, linking them via `tlgd:spatiallyCorrespondsTo` rather than overwriting either source.

### Knowledge Graph Reasoning Capabilities

Because `tehran-urban-services` is built as an **OWL-compliant Knowledge Graph** rather than a flat relational schema, your platform gains automated inference and consistency checking:

* **Class Hierarchy Inference (RDFS/OWL `subClassOf`):** Querying for `tlgd:MunicipalAsset` automatically returns `StormDrain`, `StreetLight`, `Bridge`, `Crosswalk`, and `ParkParcel`. Querying `tlgd:UrbanActivity` automatically rolls up `عملیات عمرانی`, `عملیات نظارت`, `پژوهش عملیات`, and `عملیات آمار و گزارش`.
* **Domain & Range Type Inference:** If a collector emits `tres:item-99 tlgd:hasStorey tres:floor-3`, the reasoner infers `tres:item-99 a tlgd:Building` and `tres:floor-3 a tlgd:Storey` even if the source CSV omitted explicit type tags.
* **Transitive Spatial Containment (`owl:TransitiveProperty`):** Declaring `tlgd:isPartOf` (or `geo:sfWithin`) as transitive lets the graph infer that a `StormDrain` inside a **محله** (`Neighborhood`) which is inside a **ناحیه** (`SubDistrict`) inside **منطقه ۲۰** (`MunicipalityDistrict`) belongs to District 20 without redundant foreign keys.
* **Inverse & Equivalence Relations (`owl:inverseOf`, `owl:sameAs`):** Linking `tlgd:hasEvidence` ↔ `tlgd:isEvidenceFor` enables bidirectional traversal between field photos/IIIF manifests and assets, while high-confidence reconciliation matches unify duplicate identifiers.
* **Rule-Based / SHACL QA Checks:** Beyond OWL reasoning, **SHACL shapes** validate operational rules—such as flagging a `MaintenanceTask` missing `tlgd:slaDueAt`, an `OsmPrimitiveRevision` missing `tlgd:version`, or a `ReconciliationLink` whose confidence falls outside `[0.0, 1.0]`.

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
    MUN["137 Reports, Asset Registers,<br/>IIIF Evidence, Work Orders"] --> H2["mungraph:assets<br/>mungraph:activities<br/>mungraph:evidence"]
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

Because OSM is volunteer-edited, raw tags can drift, conflict, or reflect mapper conventions rather than municipal standards. In your pipeline, **`osm-tags-to-tlgd.yaml`** is owned by the **OSM Enrichment & Tag-Mapping Engine** (sitting between the OSM harvester/diff parser and the Reconciliation & Materialized View layers—and also referenced by the unstructured NLP/collector normalizer for Persian `alt_labels_fa` matching).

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

## 6. Repository Structure

```text
tehran-urban-services/
├── README.md                          # Unified executive overview, ontology hierarchy & architecture
├── ontology/
│   └── tlgd-core.ttl                  # Core OWL ontology with @en / @fa labels
├── mappings/
│   └── osm-tags-to-tlgd.yaml          # Declarative tag-to-class, geometry, & NLP synonym rules
├── pipeline/
│   └── apply_current_delta.sparql     # SPARQL 1.1 Update for live vs. history reconciliation
└── examples/
    ├── osm-prov-mapping.ttl           # Node, way, relation, and changeset PROV-O example
    ├── sample-diff.osc                # Sample OSM minutely diff XML
    ├── sample-deltas.trig             # Named-graph quad delta output
    └── tehran-asset-sample.ttl        # Storm drain, 137 citizen report, & work-order sample
```

## 7. Data Governance & Licensing Isolation

To ensure legal compliance and operational safety for Tehran Municipality:

* **Public / ODbL Zone:** `osmgraph:history`, `osmgraph:current`, and `osmgraph:changeset/*` hold OSM-derived triples.

* **Private / Municipal Zone:** `graph:municipal/*` holds internal asset registers, *137* complaints, contractor SLAs, IIIF evidence links, and inspection logs.

* **Controlled Integration:** Only explicitly reconciled outputs and aggregated monitoring KPIs are materialized to public or executive dashboards.

## 8. Roadmap & Next Steps

* [x] Bilingual core OWL scaffolding (`ontology/tlgd-core.ttl`)

* [x] Declarative YAML mapping with Persian NLP synonyms (`mappings/osm-tags-to-tlgd.yaml`)

* [x] Named-graph PROV-O delta examples & SPARQL reconciliation update

* [ ] Add Gemini Notebook executive slides & architecture infographic (`assets/`)

* [ ] Implement streaming Python `.osc` → TriG emitter (`pipeline/osc_to_trig.py`)

* [ ] Add IIIF Presentation API 3.0 manifest template for field photos & engineering plans

* [ ] Add SHACL validation shapes (`pyshacl`) & GitHub Actions CI checks

* [ ] Launch pilot in 1–2 Tehran districts covering street lighting, storm drains, and crosswalks