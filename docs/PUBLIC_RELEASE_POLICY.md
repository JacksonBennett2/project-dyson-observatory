# Public release boundary and publication policy

## Purpose

The public observatory is a curated educational and research interface. It is not a mirror of the private research workspace. Only data and explanations that have passed scientific review and explicit publication approval may be placed in this repository.

## Allowed public content

The current release allowlist is enforced by `scripts/check_public_boundary.py`. New paths must be reviewed and deliberately added to that allowlist before they can enter a release.

Allowed content is limited to:
- The public observatory HTML pages and their reviewed static data.
- The versioned public dashboard schema and snapshot validator.
- Public-facing documentation, roadmap, and publication policy.
- The GitHub Pages and validation workflow definitions.
- The public-boundary and accessibility smoke-test scripts.

## Prohibited content

Never add:
- Credentials, passwords, API keys, access tokens, private keys, cookies, or authentication headers.
- Private research notebooks, working datasets, raw query results, internal execution logs, or unpublished artifacts.
- Private notes, internal correspondence, personal data, or unreviewed candidate classifications.
- Direct links to private repository files, private workflow runs, or private artifact downloads.
- Data copied from a private research workspace before scientific QC and explicit publication approval.

A public record may identify a reviewed experiment by its public-facing experiment label (for example, E019), but must not expose private run IDs or private execution URLs. Public data provenance should link to the originating public catalogue or publication, not to an internal working directory.

## Snapshot requirements

- The public dashboard is a deliberately small, curated export with a versioned schema.
- Each source must retain stable identity, sky coordinates, selection role, and provenance for any included measurements.
- Missing measurements remain missing; no values are fabricated or silently replaced with zero.
- Catalogue proximity is not described as physical association without independent validation.
- The public pages must state that the sky globe is directional, not distance-scaled.
- Literature matches remain unverified leads until a human has checked relevance.
- No source is labelled artificial or promoted as a candidate without the separate scientific-governance approval.

## Release procedure

1. Review every changed path and confirm it is in the public allowlist.
2. Run the snapshot validator, public-boundary scanner, HTML accessibility smoke tests, and JavaScript syntax checks.
3. Inspect the complete public diff, including dashboard data and every external link.
4. Confirm that all measurement links resolve to public source catalogues or publications.
5. Complete scientific QC and approve the exact snapshot for publication.
6. Obtain explicit human approval before merging or deploying.

Passing automated checks is a technical safeguard, not scientific approval. The checks cannot guarantee that every sentence or scientific interpretation is correct. A human must review the public diff before release.

## Current release-specific notes

- The public snapshot contains 48 audited source records; 24 have reviewed AllWISE W1–W4 photometry in this release.
- The AllWISE catalogue reference is the public source-catalogue DOI: https://doi.org/10.26131/IRSA1.
- Internal experiment execution URLs and run identifiers are not part of the public interface.
- The separate research workspace remains outside this repository and is not deployed by the GitHub Pages workflow.
