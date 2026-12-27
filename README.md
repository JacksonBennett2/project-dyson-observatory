# Project Dyson Public Observatory

This is the public-facing dashboard. It contains a curated, non-sensitive summary of research state and a limited E019 source sample. The private research repository remains private.

## View locally
Open `index.html` through any static web server. The page reads `data/dashboard.json`.

## Publication boundary
Only reviewed, publication-safe snapshots belong here. Do not publish credentials, private working files, raw operational logs, or unreviewed research material. The public site is a separate repository and does not mirror the private research repository.

## Scientific caution
The current literature inventory contains 98 deduplicated source/work pairs from alternate-identifier searches. These are unverified discovery leads, not confirmed relevant papers or evidence of artificial activity. Catalog proximity is not proof of physical association. No candidate has been promoted or classified as artificial.

## Deep-space science deck
The landing experience is designed as an original starship science station: a large universe window, mission-console styling, a source dossier, and an accessible mission briefing. Visitors can enter browser full-screen mode, switch between 3D and 2D sky views, focus the infrared-selected and comparison populations, and search or jump to audited sources. The current sample remains 48 audited AllWISE positions; this visual upgrade does not turn the illustrative background into a real star catalogue or add unverified astronomical objects.

Selected-source dossiers now include available WISE band measurements, signal-to-noise and quality indicators, and a discrete measured-flux plot. A science-array panel separates current snapshot context from planned catalogue integrations. The long-term data model and ingestion architecture are documented in `docs/STARSHIP_EXPLORER_ARCHITECTURE.md`. A normalized identity contract is defined in `schemas/object-registry-v1.schema.json`. Neither document authorizes automatic publication of new research data.

## Interactive 3D sky explorer
The dashboard renders the reviewed `data/dashboard.json` source coordinates as points on an interactive celestial sphere. Visitors can drag to rotate, pinch or scroll to zoom, and select a point to inspect its catalog context. This is a directional sky sphere, not a distance-scaled 3D map: right ascension and declination specify direction, and no physical distance is inferred.

The map is data-driven. When a new reviewed and publication-approved snapshot replaces `data/dashboard.json`, the website deployment workflow runs on the resulting push and the 3D explorer redraws from the updated source list. Experimental outputs must not be copied here automatically before scientific QC and the required publication approval. Only public-safe summaries and source records belong in this repository.

## Observatory interface and 3D visualization
The public site uses a responsive research-console layout and a WebGL celestial sphere rendered with Three.js. The initial camera is centered on the current E019 sample field. The highlighted markers are plotted from the reviewed WISE right ascension and declination values; amber denotes the infrared-selected sample and cyan denotes comparison sources.

The distant starfield and diffuse galactic haze are procedural visual context only. They are not real star-catalogue records, survey measurements, or evidence. The celestial sphere represents sky direction, not physical distance. Future distance-aware views require validated distance measurements and a separately documented coordinate model.

The 3D scene and catalogue table are data-driven from `data/dashboard.json`. New reviewed and publication-approved snapshots can update the displayed source population through the existing GitHub Pages deployment workflow. Research outputs are not automatically copied to this public repository before scientific QC and the required publication approval.

 
## Gaia DR3 integration foundation

A bounded ESA Gaia Archive TAP preview adapter now exists at `scripts/gaia_dr3_preview.py`. It can query a small ICRS sky cone and preserve Gaia DR3 astrometry and quality fields in a local, explicitly unreviewed preview. It is dry-run by default, requires an explicit `--fetch` for network access, and has offline CI tests plus an engineering-only integrity audit for unique IDs, coordinate ranges, numeric fields, null rates, and unreviewed-state safeguards. The audit does **not** apply scientific selection cuts or infer distance. It does not add Gaia stars to the public map or publish data. See `docs/GAIA_DR3_PREVIEW_ADAPTER.md`.


## Catalogue ingestion and provenance

The ingestion contract is defined in `docs/CATALOGUE_INGESTION_PIPELINE.md` and `schemas/ingestion-manifest-v1.schema.json`. It specifies reproducible query and retrieval metadata, cache policy, checksums, adapter and normalization versions, integrity status, and scientific review state. Manifest v1 cannot mark publication as approved. This is a schema and engineering contract—not a live continuous ingestion service, not a new Gaia map layer, and not permission to publish unreviewed records.
