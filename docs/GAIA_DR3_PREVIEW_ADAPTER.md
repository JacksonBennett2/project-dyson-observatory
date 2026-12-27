# Gaia DR3 preview adapter

## Status

This is an engineering-only, bounded TAP preview adapter. It is not a scientific experiment, a validated distance pipeline, a public catalogue ingestion, or a publication workflow. The adapter writes a local preview file only. It does not modify the public dashboard, the object registry, the private research repository, or candidate status.

## Source and query

- Archive: [ESA Gaia Archive](https://gea.esac.esa.int/archive/)
- Catalogue: Gaia Data Release 3, table `gaiadr3.gaia_source`
- Interface: documented TAP synchronous service at `https://gea.esac.esa.int/tap-server/tap/sync`
- Coordinates: ICRS cone search, with the returned astrometric reference epoch recorded as J2016.0.

The adapter retrieves source ID, RA/Dec, parallax and uncertainty, proper motions, radial velocity, G-band magnitude, RUWE, astrometric solution type, and visibility periods. It preserves missing values as null.

## Safety and resource bounds

- No request occurs unless the operator supplies `--fetch`; without it the command prints the ADQL query and exits.
- Cone radius is limited to 5 degrees and rows to 1,000.
- Request timeout is 30 seconds with at most two exponential-backoff retries.
- The output is explicitly marked `unreviewed_preview_not_for_publication`.
- The command-line preview writes a local file only.
- A manually triggered GitHub Actions workflow (`.github/workflows/gaia-preview.yml`) runs the same bounded query, performs the integrity audit, builds a reproducibility manifest, and uploads the preview, audit, and manifest with a seven-day retention. It is not scheduled.
- The workflow has read-only repository permissions. It does not write to the repository, update the dashboard, merge code, or deploy Pages.
- The artifact contains public-catalogue measurements and is available to people with access to the public repository's workflow artifacts. It is not a private research store.

Example dry run:

```bash
python scripts/gaia_dr3_preview.py --ra 180 --dec 0 --radius 0.25 --limit 250
```

Explicit network preview:

```bash
python scripts/gaia_dr3_preview.py --ra 180 --dec 0 --radius 0.25 --limit 250 --fetch --output /tmp/gaia-preview.json
python scripts/gaia_dr3_preview_audit.py /tmp/gaia-preview.json --report /tmp/gaia-audit.json
```

## Reproducibility manifest

`scripts/build_ingestion_manifest.py` combines the preview and its engineering audit into a v1 manifest. It records the exact ADQL query and SHA-256 hash, source release and endpoint, retrieval start/end times, adapter and code versions, row counts, payload checksum, null fractions, and integrity result. The manifest remains scientifically unreviewed and hard-sets `publication_approved` to false. It is provenance metadata, not a scientific verdict.

## Engineering integrity audit

`scripts/gaia_dr3_preview_audit.py` checks that the preview has the expected catalogue/state/provenance labels, consistent row counts, unique source IDs, finite in-range coordinates, numeric measurement fields, non-negative reported uncertainties, and no inferred distances or altered review states. It reports null counts/fractions for important astrometric and photometric fields.

This is **engineering integrity QC only**. It does not judge whether a star is scientifically interesting, impose RUWE or parallax-SNR thresholds, classify a source, select candidates, or infer physical distance. Negative parallaxes are retained as valid catalogue measurements. Null rates are descriptive, not pass/fail scientific quality criteria.

## Astrometric interpretation boundary

The adapter deliberately does **not** compute distance as (1/\\varpi). Parallax can be noisy, zero, or negative, and inversion is biased for low signal-to-noise measurements. The preview retains parallax and its uncertainty, plus a simple signal-to-noise ratio for triage only. That ratio is not a validated quality classification.

A future distance-aware view requires a separately reviewed inference method, explicit quality criteria, uncertainty propagation, coordinate transformations, and scientific review. RUWE and other quality fields are retained as measurements; this adapter does not impose a candidate-selection cut.

## Validation

Offline unit tests cover ADQL bounds, invalid input rejection, preservation of negative parallaxes, the no-invented-distance rule, duplicate detection, field/range integrity, null-rate reporting, explicit unreviewed-state enforcement, and manifest provenance/publication safeguards. CI runs these tests without contacting Gaia. A successful offline test does not mean a live archive query has been performed or that records are ready for scientific use. The manual workflow creates a small, auditable real-data preview; its artifact remains explicitly unreviewed and is not wired into the public sky map.
