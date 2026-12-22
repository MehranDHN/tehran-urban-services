# Ontology Visualization (Mermaid)

## Class Hierarchy Overview

```mermaid
classDiagram
    direction TB
    class geo_Feature["geo:Feature"]
    class tus_UrbanFeature["tus:UrbanFeature"] {
        <<domain>>
        bilingual labels
    }
    class tus_WasteBin["tus:WasteBin"]
    class tus_RoadSegment["tus:RoadSegment"]
    class tus_Barrier["tus:Barrier"]
    class tus_WaterAccumulation["tus:WaterAccumulation"]
    class tus_SnowAccumulation["tus:SnowAccumulation"]
    class tus_ServiceProcess["tus:ServiceProcess"]
    class tus_SnowRemovalProcess["tus:SnowRemovalProcess"]
    class tus_WaterDrainageProcess["tus:WaterDrainageProcess"]
    class tus_LogisticalReadiness["tus:LogisticalReadiness"]
    class tus_Observation["tus:Observation"]
    class sosa_Observation["sosa:Observation"]

    geo_Feature <|-- tus_UrbanFeature
    tus_UrbanFeature <|-- tus_WasteBin
    tus_UrbanFeature <|-- tus_RoadSegment
    tus_UrbanFeature <|-- tus_Barrier
    tus_UrbanFeature <|-- tus_WaterAccumulation
    tus_UrbanFeature <|-- tus_SnowAccumulation
    tus_ServiceProcess <|-- tus_SnowRemovalProcess
    tus_ServiceProcess <|-- tus_WaterDrainageProcess
    sosa_Observation <|-- tus_Observation

    tus_ServiceProcess --> tus_UrbanFeature : addressesAccumulation / affectsFeature
    tus_WeatherCondition --> tus_UrbanFeature : causesAccumulation
    tus_LogisticalReadiness ..> tus_WeatherCondition : requiresReadiness
```

## Public vs Private Data Merge Pattern

```mermaid
graph LR
    subgraph Public["Public VGI Layer (OSM / LinkedGeoData)"]
        OSM_Roads["OSM highway=* → RoadSegment"]
        OSM_Bins["OSM amenity=waste_* → WasteBin"]
        OSM_Barriers["OSM barrier=* → Barrier"]
    end

    subgraph Private["Private Municipal Layer"]
        Mun_Readiness["Internal readiness plans"]
        Mun_Observations["Sensor / report observations"]
        Mun_Processes["Snow removal / drainage tasks"]
    end

    subgraph Ontology["Shared Ontology Schema (tus:)"]
        Core["tus:UrbanFeature + geo:Feature"]
        Processes["ServiceProcess + LogisticalReadiness"]
    end

    OSM_Roads --> Core
    OSM_Bins --> Core
    OSM_Barriers --> Core
    Mun_Readiness --> Processes
    Mun_Observations --> Core
    Mun_Processes --> Processes

    Core --> Merge["Unified KG / SPARQL / GeoSPARQL"]
    Processes --> Merge
```

## Data Sync Pipeline Sketch

```mermaid
flowchart TD
    A[Overpass API / OSM extract<br/>Bounding box e.g. District 5] --> B[Python / osm2rdf mapping]
    B --> C[RDF triples typed as tus: classes]
    D[Private municipal systems<br/>Excel / DB / sensors] --> E[R2RML or agent mapping]
    E --> F[RDF triples typed as tus: classes]
    C --> G[(Triple Store<br/>named graphs: public / private)]
    F --> G
    G --> H[SPARQL / GeoSPARQL queries<br/>across both layers]
    H --> I[Map visualizations / AI agents / Graph RAG]
```
