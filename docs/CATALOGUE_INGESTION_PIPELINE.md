# Catalogue ingestion pipeline contract

## Purpose and boundary

This document defines the engineering contract for bringing public astronomy catalogue data into the observatory. It is a design and validation foundation, not a running continuous ingestion service and not authorization to publish new records.

The first implementation remains the bounded, manually triggered Gaia DR3 preview. No scheduled polling, bulk catalogue mirroring, candidate selection, distance inference, or public-map ingestion is enabled by this contract.

## Pipeline stages

1. **Declare** — identify archive, catalogue/release, documented endpoint, data license, query interface, and bounded parameters.
2. **Retrieve** — execute only an explicitly approved query. Apply archive-aware request limits, bounded retries, and timeouts. Never retry indefinitely.
3. **Cache** — use a deterministic cache key derived from archive, release, normalized query, and adapter version. Cache only when source terms permit it. Record refresh policy and payload checksum. A cache hit must retain the original retrieval provenance.
4. **Preserve** — retain the source response or a reproducible reference to it, retrieval timestamps, query text/hash, source release, and code commit.
5. **Normalize** — map source fields into versioned object/observation contracts without silently imputing missing values or overwriting original measurements.
6. **Validate** — perform structural, identity, coordinate, type, range, duplicate, and checksum checks. Engineering integrity checks must be kept distinct from scientific quality criteria.
7. **Quarantine** — isolate failed or incomplete batches. Do not blend partial or failed results into a trusted catalogue layer.
8. **Review** — require scientific review for method-dependent interpretations, cross-identifications, distance estimates, and research annotations.
9. **Publish** — require a separate, explicit human publication decision. Ingestion success or an integrity pass never implies publication approval.

## Manifest

Every ingestion batch should have one immutable manifest conforming to `schemas/ingestion-manifest-v1.schema.json`. It records:

- Source archive, catalogue, release, endpoint, and license context.
- Query interface, coordinate system, parameters, exact query text where applicable, and SHA-256 query hash.
- Retrieval start/end timestamps, adapter version, code commit, cache policy/key, and response checksum.
- Normalization version, transformations, and whether distance inference or scientific selection cuts were applied.
- Row and unique-object counts, payload checksum, integrity state, artifact reference, and descriptive null fractions.
- Scientific review state and an explicit publication flag that remains false until a separately governed release process exists.

A manifest is provenance, not a certificate of scientific correctness. Checksums establish byte-level identity, not astronomical validity.

## Cache and incremental synchronization

- Key cache entries by archive + catalogue release + canonical query + adapter version.
- Prefer immutable release identifiers; never silently substitute a newer release.
- Record ETag/Last-Modified when a source supplies them, but do not assume every archive supports conditional requests.
- Use bounded TTLs only for endpoints without immutable releases. Record the TTL and last validation time.
- For incremental sync, persist source-specific watermarks only when the archive documents stable update semantics. Otherwise use explicit full bounded queries or release snapshots.
- Keep raw responses, normalized payloads, and review annotations separate. Never overwrite an earlier batch; create a new batch/version.
- Respect source rate limits, terms, and licensing. Use free public endpoints; no paid API or compute is assumed.

## Failure and recovery policy

- Retry only transient network/service failures, with a small bounded retry count and backoff.
- Do not retry invalid query syntax, schema violations, authentication failures, or policy/rate-limit responses indefinitely.
- Preserve failed batch metadata and error category; quarantine partial results.
- Re-running an identical query should be idempotent at the batch level and should not duplicate object identities.
- A changed query, source release, adapter, or normalization version creates a distinct batch.

## Scientific safeguards

- Preserve negative, zero, and low-significance parallax values as catalogue measurements; do not turn them into naive inverse-parallax distances.
- Do not use RUWE, signal-to-noise, or other thresholds as candidate-selection rules unless a separately reviewed scientific method defines them.
- A positional cross-match is an association hypothesis, not proof of physical identity.
- Keep observed, derived, illustrative, and unknown values visibly distinct.
- A green integrity result means the payload is structurally coherent; it does not mean the data are scientifically reviewed or publication-ready.

## Current implementation status

Implemented:
- Bounded, dry-run-by-default Gaia DR3 TAP preview adapter.\n- Fail-closed local staging utility that verifies preview checksum and manifest safeguards, then creates an immutable quarantined batch with public-map eligibility fixed false.\n- iPhone operator guide for manually running the preview and inspecting artifacts.
- Engineering-only preview integrity audit.
- Offline unit tests and manual preview workflow with temporary artifacts.

Not yet implemented:
- Persistent content-addressed cache.
- General multi-catalogue adapter interface.
- Incremental synchronization and source-specific watermarks.
- Durable ingestion ledger and immutable batch storage.
- Registry population, spatial tiling, or map-layer ingestion.

These are product engineering milestones. Any new scientific method, candidate promotion, or public research release remains subject to explicit approval.
