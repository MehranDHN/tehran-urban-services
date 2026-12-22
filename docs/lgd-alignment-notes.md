# Relation to LinkedGeoData and Recommended Inheritance / Alignments

## Overview

LinkedGeoData (LGD) provides a lightweight OWL ontology automatically derived from OSM tags. Its classes are generated from classification tags (e.g., `highway=*`, `amenity=*`, `barrier=*`). Our `tus:` ontology is a domain-specific overlay focused on municipal operations.

**Recommendation**: Do **not** make our core classes direct subclasses of specific LGD classes (because LGD class IRIs and hierarchy can change with tag mappings). Instead:

1. Keep `tus:UrbanFeature` ⊑ `geo:Feature` (shared spatial foundation).
2. Use **alignment** (SKOS closeMatch, owl:equivalentClass where stable, or SSSOM mappings) to LGD/OSM-derived classes.
3. Optionally create thin bridging classes if you want stronger inheritance for specific features.

## Useful LGD / OSM-Derived Concepts to Align With or Borrow Patterns From

| Our Class | Suggested Alignment / Borrowed Pattern | OSM Tag Pattern | Notes |
|-----------|----------------------------------------|-----------------|-------|
| `tus:RoadSegment` | LGD highway-related classes (e.g. classes derived from `highway=primary`, `highway=residential`, etc.) | `highway=*` | Very stable; good candidate for closeMatch or equivalentClass after verification |
| `tus:WasteBin` | LGD amenity classes for waste | `amenity=waste_basket`, `amenity=waste_disposal`, `amenity=recycling` | Direct mapping possible |
| `tus:Barrier` | LGD barrier classes | `barrier=*` (fence, gate, bollard, etc.) | Useful for temporary/permanent distinction we already model |
| `tus:UrbanFeature` | `geo:Feature` (shared) or LGD spatial feature base | — | Foundation for geometric linking |
| Parks / green space (future) | LGD leisure / landuse classes | `leisure=park`, `landuse=grass`, etc. | Easy extension |
| Points of interest | LGD amenity / tourism classes | Various `amenity=*`, `tourism=*` | For context around service operations |

## Entities You Can Safely Inherit From or Strongly Align

- **GeoSPARQL `geo:Feature`**: Already used. This is the best inheritance point for all spatial entities.
- **LGD-style highway hierarchy** (conceptual): You can mirror the idea of subclasses under RoadSegment (PrimaryRoad, ResidentialRoad, etc.) if needed, drawing from OSM values.
- **Amenity hierarchy** for waste and related facilities.

## What Not to Inherit Directly

- Process classes (`SnowRemovalProcess`, `LogisticalReadiness`, `Observation`) — these are domain extensions not present in LGD.
- Weather phenomena (`WaterAccumulation`, `SnowAccumulation`) — model these as related to road features rather than subclassing LGD classes.

## Practical Next Step for the Repository

Add an alignments file (e.g. `ontology/alignments/lgd-osm-mappings.ttl`) containing SKOS or OWL alignment axioms, and document the Overpass sync example in the README.

This approach keeps private municipal data (readiness plans, internal observations, contractor assignments) cleanly separated in its own named graph while remaining fully queryable together with the continuously updated public OSM layer through the shared ontology.
