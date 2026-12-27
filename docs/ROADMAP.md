# Project Dyson Observatory — Product Roadmap

## Mission
Build a public, scientifically careful, accessible virtual astronomy laboratory. Visitors should be able to explore real astronomical objects, inspect source measurements and provenance, understand research methods, and follow the experiments that produced the public findings.

The observatory is a research and education interface, not a claim that any candidate is artificial. Natural explanations, survey limitations, uncertainty, and reproducibility remain visible throughout.

## Product principles
1. **Real data is distinguishable from visual context.** Every rendered layer is labelled as measured, derived, illustrative, or user-interface decoration.
2. **Every result has provenance.** Preserve source catalogue, source identifier, coordinates and frame, units, uncertainty, retrieval/version information, processing method, and links to source material wherever available.
3. **No invented physical distance.** Sky coordinates define direction. 3D physical placement requires validated distance/parallax and uncertainty.
4. **Research is reproducible.** Each experiment page records question, hypothesis, inputs, methods, software/version, outputs, limitations, and review status.
5. **Public release is governed.** Private research remains private. A curated public snapshot is prepared only after scientific QC and explicit publication approval. Never publish raw logs, credentials, private notes, or unreviewed candidate details.
6. **Accessible by default.** Mobile-first, keyboard-operable, readable, explanatory, fast, and respectful of reduced-motion preferences.
7. **Free infrastructure first.** No paid APIs, hosting, compute, or data services without explicit approval.

## Delivery phases

### Phase 1 — Observatory foundation (current)
- Establish the public information architecture and visual system.
- Improve the mobile 3D sky explorer and distinguish the sample from decorative background.
- Define versioned schemas for objects, measurements, catalogue cross-matches, research runs, and provenance.
- Create the experiment archive and object-detail page patterns.
- Add validation and accessibility checks for public snapshots.
- Document the boundary between the public observatory and private research repository.

**Exit criteria:** a visitor can navigate the site, understand what is measured versus illustrative, inspect an audited source, and open the research record supporting its context.

### Phase 2 — Scientific object explorer
- Add catalogue-aware layers only when actual records and provenance are available.
- Support filtering, selection, coordinate readout, source details, uncertainty, and cross-identifications.
- Provide a clear 2D all-sky view alongside 3D navigation for precise comparison and accessibility.
- Add survey footprints and coverage metadata.

### Phase 3 — Research archive and reproducibility
- Publish experiment pages with versioned outputs and methods.
- Link objects to the experiments that selected or analysed them.
- Provide downloadable, documented public tables where licensing permits.
- Add research timeline and transparent change history.

### Phase 4 — Learning experience
- Guided tours and explainers for coordinates, infrared astronomy, parallax, uncertainty, selection effects, and natural-source identification.
- Beginner, intermediate, and advanced explanations of the same evidence.
- Example investigations built only from reviewed public data.

### Phase 5 — Publication workflow and ongoing updates
- Design a reviewed export pipeline from private research to the public repository.
- Require explicit publication approval for every public snapshot or material update.
- Only after the observatory product is complete, automate data collection and research workflows that generate new reviewed content.

## Current scope boundary
**We are deliberately prioritizing the observatory product before expanding automated research/data collection.** Existing approved research is preserved; this roadmap does not authorize new scientific experiments, candidate promotion, or publication of additional results. Product engineering may use already-public, already-approved data.

## First release milestones
- [x] Immersive mobile-first science-deck interface, full-screen mode, mission briefing, and responsive source dossier implemented; hands-on iPhone/Safari and desktop usability testing remains a release gate.
- [ ] Data and decorative layers are unmistakably differentiated.
- [x] A 2D coordinate map is available as an alternate view.
- [x] Initial source detail view exposes available catalogue fields, snapshot provenance, and scientific caveats without overstating associations.
- [x] Initial experiment archive lists the reviewed E019 public record.
- [x] Dashboard snapshot schema is versioned and a validation workflow checks it on pull requests.
- [x] Object dossier displays verified WISE W1–W4 magnitudes, uncertainties, fluxes, SNR, quality flags, and contamination flags for 24 of 48 audited sources; the remaining records remain explicitly incomplete.
- [x] Object dossier includes logarithmic infrared flux-versus-wavelength plots with measurement uncertainty bars and clear non-model-fit caveats.
- [x] Population comparison lab overlays two verified W1–W4 spectra on shared logarithmic axes with uncertainty bars and source-level provenance.
- [x] Sky-map source selection links directly to object dossiers, verified-band availability, the experiment archive, and a preselected cross-population spectrum comparison when sufficient measurements exist.
- [x] Sky-map source finder and jump-to-source controls are available alongside the 3D/2D explorer.
- [x] Scientific methodology and transparency guide documents sample design, AllWISE photometry, quality controls, cross-identification limits, literature discovery, and candidate-review safeguards.
- [x] Public/private release boundary is documented, enforced by an explicit path allowlist, and scanned for credentials and private execution links.
- [x] Gaia DR3 preview has a bounded manual query workflow and an engineering-only integrity audit; live records remain unreviewed and unpublished.
- [x] Catalogue ingestion manifest v1 defines source/query/retrieval/cache/processing/result/review provenance, with publication approval hard-set false in v1.\n- [x] Gaia preview staging preserves integrity-passed batches in an immutable local quarantine package; it cannot mark data public or scientifically reviewed.\n- [x] Mobile guided missions connect source discovery, infrared comparison, and research-method inspection.\n- [x] iPhone operator guide documents the manual Gaia Actions workflow and artifact inspection steps.
- [x] Static accessibility and mobile-readiness smoke tests cover all public pages; hands-on device/browser testing remains a release checklist item.
