# Public Observatory Data Model

This document defines the target public data contract. It does not itself authorize importing new research data.

## Core entities

### Sky object
- `object_id`: stable observatory identifier; never rely on row order.
- `catalogue_ids[]`: catalogue name, release, identifier, match method, angular separation, match confidence/status.
- `position`: right ascension, declination, coordinate reference frame/equinox, epoch, units, positional uncertainty.
- `distance`: optional value, unit, method, uncertainty, and quality flags. Omit when unavailable; never infer.
- `object_classification`: catalogue-reported label, source, and review status. Keep reported classifications separate from observatory interpretation.

### Measurement
- `measurement_id`, `object_id`, `quantity`, `value`, `unit`, `uncertainty`, `bandpass/instrument`, `epoch`, `quality_flags`, `source_catalogue`, `source_release`, `source_record_url`.
- Preserve upper limits, missingness, and quality flags explicitly. Do not convert absent values into zero.

### Research run
- `experiment_id`, title, status, dates, repository/run URL, question, method summary, input dataset versions, output artifact links, limitations, review status, publication status.
- Candidate selection, natural-source associations, and scientific conclusions must be separate fields and concepts.

### Provenance
- Every derived value should identify its input records, transformation, software/version, parameters, and generation timestamp.
- Every public dataset snapshot should include schema version, generation time, source commit/run, and a concise change log.

## Visualization semantics
- **Measured layer:** directly sourced catalogue or survey records.
- **Derived layer:** computed from measured records; expose method and uncertainty.
- **Illustrative layer:** visual atmosphere only; must never be counted, queried, or presented as astronomical observations.
- **Interpretation layer:** hypotheses or classifications; show evidence level and review status.

## Coordinate and geometry rules
- RA/Dec are angular sky directions, not Cartesian physical distances.
- The celestial sphere may place directions on a unit sphere for navigation.
- A physical 3D scene must use validated distance estimates and uncertainty; it must not silently substitute arbitrary radii.
- Store coordinate frame, epoch, and units with positions. Transformations must be explicit and reproducible.
- Preserve source identifiers and coordinate precision.

## Public release safeguards
- Only reviewed, explicitly approved public snapshots may be copied from private research.
- No credentials, access tokens, private raw logs, private notes, or unreviewed candidate records.
- Keep citations and licence/attribution information with each source dataset.
- Validate schema, required fields, finite coordinate values, units, and referential integrity before deployment.
