# Project Dyson Public Observatory

This is the public-facing dashboard. It contains a curated, non-sensitive summary of research state and a limited E019 source sample. The private research repository remains private.

## View locally
Open `index.html` through any static web server. The page reads `data/dashboard.json`.

## Publication boundary
Only reviewed, publication-safe snapshots belong here. Do not publish credentials, private working files, raw operational logs, or unreviewed research material. The public site is a separate repository and does not mirror the private research repository.

## Scientific caution
The current literature inventory contains 98 deduplicated source/work pairs from alternate-identifier searches. These are unverified discovery leads, not confirmed relevant papers or evidence of artificial activity. Catalog proximity is not proof of physical association. No candidate has been promoted or classified as artificial.

## Interactive 3D sky explorer
The dashboard renders the reviewed `data/dashboard.json` source coordinates as points on an interactive celestial sphere. Visitors can drag to rotate, pinch or scroll to zoom, and select a point to inspect its catalog context. This is a directional sky sphere, not a distance-scaled 3D map: right ascension and declination specify direction, and no physical distance is inferred.

The map is data-driven. When a new reviewed and publication-approved snapshot replaces `data/dashboard.json`, the website deployment workflow runs on the resulting push and the 3D explorer redraws from the updated source list. Experimental outputs must not be copied here automatically before scientific QC and the required publication approval. Only public-safe summaries and source records belong in this repository.
