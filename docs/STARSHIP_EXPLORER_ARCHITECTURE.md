# Starship Observatory — experience and data architecture

## Product intent

The public observatory should feel like an original deep-space science vessel: a calm, immersive science deck with a navigable universe window, instrument readouts, object dossiers, mission status, and guided investigations. The visual language may evoke classic science-fiction exploration, but must remain original and must not use protected franchise names, insignia, interfaces, or copied assets.

The experience serves two audiences at once:
- **Curious explorers:** wonder, immediate visual feedback, plain-language explanations, guided discovery, and safe experimentation.
- **Researchers and professionals:** stable identifiers, coordinates and reference frames, units, uncertainties, catalogue cross-identifications, data provenance, method versions, and explicit review state.

## Current implementation (honest scope)

The current public snapshot contains 48 audited AllWISE source positions. It includes 9 SIMBAD positional match rows and 98 deduplicated source/work pairs that remain unverified literature leads. Verified W1–W4 photometry is present for 24 of 48 sources. The existing 3D view is a celestial-direction sphere; the illustrative background starfield is not an astronomical catalogue. This interface update does not create new astronomical records or imply physical distances.

## Interaction model

1. **Universe window:** the map is the primary surface, designed to occupy most of the viewport on phones and desktops. Provide full-screen mode, 3D directional navigation, 2D celestial projection, search/jump-to-object, population focus, and responsive object dossiers.
2. **Instrument readout:** selecting an object reveals its identifiers, coordinates, measured properties, uncertainties, available cross-identifications, data completeness, and provenance.
3. **Mission overlays:** distinguish catalogue coverage, collected measurements, reviewed records, and research leads. A research lead is never presented as a discovery or an artificial object.
4. **Mission briefing:** teach controls and explain the difference between sky direction, physical distance, measured data, derived values, and illustrative rendering.
5. **Progressive disclosure:** beginner-friendly summaries are visible first; technical metadata and source records remain one step away.

## Navigation levels

The long-term explorer should move through a hierarchy without pretending that all scales share one coordinate system:

- **All-sky view:** angular positions and survey imagery on a celestial sphere or projection.
- **Galactic view:** Milky Way structure and stellar positions only where distance and coordinate transformations support them.
- **Local stellar neighbourhood:** measured 3D positions with uncertainty-aware distance estimates.
- **Planetary system:** host star, confirmed planets, moons, rings, and small bodies, each with its own source provenance.
- **Object dossier:** catalogue identifiers, observations, measurements, imagery, literature, and research history.

Use logarithmic/semantic scale transitions and level-of-detail loading. Do not linearly interpolate a single physical scale across the observable universe and planetary surfaces. Do not imply a 1:1 physical scale where rendering requires compression.

## Object registry contract

A persistent registry should separate object identity from observations and research interpretation:

- Stable Project Dyson object ID.
- One or more external identifiers with catalogue name, release, and exact identifier.
- Position with coordinate system, reference frame, epoch, units, and uncertainty.
- Distance/parallax as a distinct optional measurement with method and uncertainty.
- Physical properties as individually sourced measurements, not timeless object facts.
- Observation records with instrument/survey, observation epoch, bandpass, units, uncertainty, quality flags, and source URI/DOI.
- Cross-identifications with angular separation, matching method, and confidence; positional proximity is not proof of physical association.
- Research annotations linked to experiment IDs, method versions, review status, and reviewer decisions.
- Explicit null/unknown states. Missing values must never be silently imputed.

A machine-readable starting contract lives in `schemas/object-registry-v1.schema.json`.

## Data ingestion architecture and first adapter

Build adapters around standards rather than one-off page scraping:

- **Gaia Archive:** astrometry, parallax, proper motion, radial velocity, and stellar parameters.
- **IRSA / AllWISE and other infrared archives:** infrared measurements, image products, quality and contamination flags.
- **SIMBAD / VizieR / IVOA TAP:** cross-identification and catalogue federation.
- **NASA Exoplanet Archive:** confirmed and candidate exoplanet records with their status kept distinct.
- **JPL SBDB / Horizons:** solar-system small-body and ephemeris data.
- **NED:** extragalactic object context.

Every adapter should emit the same normalized registry/observation format and preserve the original query, archive release, retrieval timestamp, source record, and transformation version. Prefer public TAP/ADQL or documented APIs. Use bounded retries, caching, rate limits, and incremental sync. No paid services or compute are assumed.

### Gaia DR3 preview adapter (engineering prototype)

A first, deliberately bounded ESA Gaia Archive TAP adapter is implemented in `scripts/gaia_dr3_preview.py`. It supports an ICRS cone query against `gaiadr3.gaia_source`, retaining source ID, coordinates, parallax and uncertainty, proper motions, radial velocity, G magnitude, RUWE, astrometric-solution type, and visibility-period count. The query is capped at a 5-degree radius and 1,000 rows, uses a 30-second timeout, and retries transient request failures at most twice.

The adapter is dry-run by default; an operator must explicitly pass `--fetch` before it contacts the archive. It writes only a local file marked `unreviewed_preview_not_for_publication`. CI tests the query bounds and normalization offline; CI does not contact Gaia. See `docs/GAIA_DR3_PREVIEW_ADAPTER.md` for use and interpretation limits.

**Important:** the adapter remains a separate, offline-by-default ingestion tool and does not publish data or promote research candidates. The browser-side Gaia waypoint layer described above is a separate exploratory visualization, not an approved catalogue ingestion or scientific result. Its simplified distance estimates and quality filters require further scientific review before they could be reused in research analysis.

### Gaia DR3 stellar navigation prototype (draft PR #8)

The unmerged `explore/index.html` prototype adds a browser-side nearby-star waypoint layer. It queries the public Gaia DR3 `gaiadr3.gaia_source` table for up to 250 sources with parallax above 50 mas, parallax signal-to-noise at least 10, RUWE below 1.4, G magnitude below 12, and a five-parameter astrometric solution (`astrometric_params_solved = 31`). These are explicit prototype display filters, not a validated Project Dyson scientific selection function.

For each waypoint, the prototype estimates distance as inverse parallax and propagates the formal parallax uncertainty with first-order error propagation. It propagates the catalogue ICRS position from the Gaia reference epoch to the current epoch using the reported proper-motion components. Gaia documents the astrometric reference epoch, parallax, and proper-motion fields in the DR3 source model. This simplified propagation does not apply a full space-motion model, radial-velocity perspective acceleration, or the full astrometric covariance matrix. Distances and positions are therefore navigation estimates, not precision astrometry.

Scene distances are logarithmically compressed for usability; the displayed light-year estimate is kept separate from scene geometry. AllWISE markers remain direction-only and are not cross-matched to Gaia by proximity. A Gaia waypoint is not a Project Dyson candidate and carries no claim of infrared excess or artificial activity. The layer is browser-fetched from ESA's public TAP endpoint; if the endpoint or browser CORS is unavailable, it degrades without disabling the Solar System explorer.

This is a prototype in draft PR #8, not part of the live public site. It has passed repository CI, including a dedicated JavaScript syntax check for the explorer. Browser rendering and live Gaia endpoint behavior still require manual visual/runtime validation before merge or publication.

### Named-object resolver (draft PR #8)

The same 3D prototype includes a user-entered object-name search. It calls the CDS Sesame resolver with SIMBAD selected, then places a separate waypoint from the returned J2000 coordinates. The waypoint is explicitly an angular sky position: the interface does not assign a distance, infer a Gaia cross-match, or associate the object with a Project Dyson candidate. SIMBAD supports identifier-based object lookup, while Sesame is a name-resolution service that queries astronomical databases. Browser CORS and the returned XML structure still require live runtime verification; failures are reported without disabling the other explorer layers. Resolved waypoints are selectable in the scene; selecting one opens a compact dossier with the entered identifier, resolver, returned coordinates, and explicit unknown-distance state. The dossier is a display of resolver metadata, not a new research record or a 3D placement.

## Catalogue ingestion manifest and reproducibility contract

The ingestion contract is defined in `schemas/ingestion-manifest-v1.schema.json` and explained in `docs/CATALOGUE_INGESTION_PIPELINE.md`. Each future batch must preserve the archive/catalogue release, exact query and query hash, retrieval timestamps, adapter/code version, cache policy, response and payload checksums, normalization transformations, row counts, integrity state, null summary, and scientific review state.

Manifest v1 deliberately fixes `publication_approved` to false. It records provenance; it does not certify scientific correctness or authorize publication. The current implementation is a schema and contract with offline tests, not yet a persistent ingestion ledger or cache service.

## Rendering and performance

- Load data by spatial/sky tiles and current view, not by downloading an entire catalogue to a phone.
- Use a spatial index and level-of-detail thresholds; cluster dense star fields at wide zoom and reveal individual objects as the camera approaches.
- Keep imagery, object positions, labels, and research overlays as separate layers.
- Only place an object in physical 3D when a defensible distance is available; otherwise keep it in angular sky coordinates.
- Use actual survey/spacecraft imagery where licensed and available. Otherwise label renderings as schematic or illustrative.
- Provide keyboard and touch navigation, reduced-motion behavior, screen-reader alternatives, and a 2D fallback.

## Dyson mission overlay

The Dyson investigation is one scientific layer over the general universe, not the identity of the universe itself. Each marker should state its exact state:

- **Catalogued:** identity/position record imported.
- **Data collected:** one or more observations ingested.
- **Reviewed:** defined QC and human review completed.
- **Research lead:** selected for follow-up under a documented method; not a discovery.
- **Ruled out / explained:** a documented natural or data-quality explanation is sufficient under the experiment's criteria.

Do not display an artificial-origin probability unless a validated, calibrated statistical method exists and is explicitly approved. Natural explanations and selection effects remain first-class parts of every dossier.

## Governance and release boundaries

This document is a product architecture, not authorization for new scientific experiments or publication of new research. The public observatory remains separate from the private research workspace. Public data exports require scientific QC and explicit publication approval. No merges, paid APIs, or paid compute are implied by this design.


## Current dossier and mission systems UI

The selected-source dossier now exposes available WISE W1–W4 photometry as a compact instrument table: wavelength, Vega magnitude, flux in mJy, signal-to-noise ratio, and the catalogue photometric-quality flag. A discrete flux-versus-wavelength plot shows measured points only; it must not be described as a continuous spectrum or interpolate missing bands. The dossier links to the source record, comparison view, AllWISE provenance, and experiment archive.

The landing page also includes a science-array panel that distinguishes current snapshot context (AllWISE, SIMBAD, OpenAlex) from planned catalogue expansions (Gaia, NASA Exoplanet Archive, JPL small-body/ephemeris data). These are not live streaming connections. An integration is only labelled active after validated, versioned records are actually ingested.
### Stellar lookup and coordinate dossier (draft PR #8)

The explorer search now checks the already-loaded Gaia DR3 nearby-star sample before invoking the general name resolver. A user can paste a Gaia DR3 source ID (with or without the `Gaia DR3` prefix) or the exact Gaia designation to jump directly to that measured stellar waypoint. This is an exact identifier lookup within the browser-loaded sample, not a SIMBAD/Gaia cross-match; a source absent from the 250-row preview cannot be found through this local lookup.

Gaia dossiers now separate catalogue coordinates (ICRS), proper motion (RA* and Dec components), reference-to-display epoch, BP−RP colour index when present, parallax and formal uncertainty, RUWE, G magnitude, and the inverse-parallax distance estimate. A copy-coordinates control exposes the displayed ICRS position. Missing colour data remains explicitly unavailable. These additions are navigation aids and do not validate the prototype selection cuts or upgrade any object to a research candidate.
### Measured-distance local stellar neighborhood (prototype)

The Gaia DR3 nearby-star layer now places each accepted source in a three-dimensional Cartesian neighborhood using its propagated sky direction and inverse-parallax distance from the Solar System origin. The scene conversion is linear at 6 display units per parsec, so relative radial spacing is no longer the previous logarithmically compressed shell. The Solar System visualization remains separately compressed for usability; the two scales are not physically commensurate. Camera travel follows the resulting 3D waypoint, with a close approach offset adjusted for distance.

The displayed distance remains an estimate based on inverse parallax, with first-order propagated formal uncertainty. The marker's central position uses the point estimate; uncertainty is not yet rendered as a 3D volume. Gaia coordinates are propagated using the existing simplified proper-motion treatment, not full covariance or a complete space-motion solution. This is a local-neighborhood prototype limited to the current bright, high-parallax-SNR query sample (up to 250 rows and 20 pc), not a complete or volume-complete stellar census.

### Point-and-click local star catalog (draft PR #8)

The 3D explorer now includes an optional local-star catalog panel populated only from the Gaia DR3 waypoint records already loaded by the browser. It sorts those records by the same inverse-parallax distance estimate used for the 3D placement, supports filtering by the displayed Gaia designation or exact source ID, and lets a visitor select a row to travel to the corresponding waypoint and open its dossier. The list reports the number of loaded waypoints and makes the current map scale explicit (6 display units per parsec); it also states that the Solar System remains separately compressed.

The catalog does not perform another archive query, create new records, or broaden the Gaia sample. It is a navigation aid over the existing limited preview, not a complete local-star directory. A browser session in which Gaia TAP is unavailable shows an empty/unavailable state while preserving the other explorer controls.

### Selected-star radial distance uncertainty overlay (draft PR #8)

When a Gaia waypoint is selected, the explorer now draws a highlighted radial segment spanning the point estimate plus/minus the first-order parallax-derived distance uncertainty. The dossier reports the corresponding approximate 1σ range in light-years and explicitly says this is radial only: it does not visualize angular-position uncertainty or the full Gaia astrometric covariance. The overlay is removed when another destination or non-Gaia object is selected. This is an educational uncertainty cue, not a confidence volume or precision 3D error model.

### Guided discovery tour (draft PR #8)

The explorer now offers a short, optional seven-stop guided route: Earth, Moon, Mars, Jupiter, Saturn, Neptune, and the nearest star in the Gaia DR3 preview currently loaded by the browser. Solar System stops use the existing ephemeris-driven navigation and dossier readouts; the final stop selects the nearest available Gaia waypoint and opens its catalogue dossier. If the Gaia preview is unavailable, the tour explains that the stellar stop cannot be visited rather than fabricating a destination.

The tour copy distinguishes live ephemeris positions, compressed visual navigation distances, and Gaia inverse-parallax distance estimates. It does not create additional astronomical objects, assert unverified exoplanets, or change the underlying research sample. The planet science descriptions are introductory educational summaries; the live displayed position/distance comes from the existing ephemeris calculation.


### Complete Solar System discovery route (draft PR #8)

The optional guided tour now includes Earth, the Moon, all eight planets, and a final nearby-star stop when Gaia DR3 data has loaded. The Mercury, Venus, and Uranus stops add concise introductory science notes, with NASA Solar System Exploration named as the reference source. Planetary navigation continues to use the existing ephemeris-driven destination controls; the scene remains visually compressed and is not a physical-scale model. The final Gaia stop still selects only the nearest star in the current browser-loaded preview and explicitly describes its inverse-parallax distance estimate and incomplete sample. No additional archive query, astronomical record, or research result is created by the tour.


### Interstellar camera transition (draft PR #8)

Selecting a Gaia DR3 local-star waypoint now uses a longer, eased camera flight with a subtle arc and a temporary accessible transit notice. The notice explicitly identifies this as a visual camera transition between separately scaled map regions, not real-time spacecraft travel. The endpoint remains the star's inverse-parallax 3D waypoint; the camera approach distance is bounded for usability. The selected-star dossier and radial parallax-uncertainty cue remain visible. No additional catalogue records or external queries are introduced.


### Exact Gaia-linked exoplanet system dossier (draft PR #8)

Selecting a loaded Gaia DR3 nearby star now triggers a bounded, single-host lookup against the NASA Exoplanet Archive TAP service. The query matches the Gaia DR3 source ID as an exact trailing identifier in the `gaia_dr3_id` field of the Planetary Systems Composite Parameters (`pscomppars`) table, tolerating the archive's optional display prefix and excludes records flagged as controversial (`pl_controv_flag = 0`). The dossier displays only returned planet names and archive-supplied discovery/parameter fields (discovery year, method, orbital period, radius, mass, and semi-major axis when available). It links directly to the exact archive query.

A successful empty response is worded as “no records returned for this exact identifier,” not as evidence that the star has no planets. It may reflect archive coverage or cross-identification limits. A failed request is separately labelled unavailable and is never treated as an empty result. The request is initiated only when a Gaia star dossier is opened; a sequence guard prevents a slow response for a previously selected star from overwriting the current dossier.

No planetary bodies or orbits are drawn from assumptions. This is a convenience lookup, not a complete host-star census, a Gaia-to-archive independent cross-match, or a Project Dyson candidate assessment. The NASA Exoplanet Archive documents Gaia DR3 host identifiers in its Planetary Systems tables and supports TAP queries; browser CORS and live endpoint behavior still require runtime validation. The lookup uses public archive access and introduces no paid service.


### Fast Travel and light-travel-time readout (draft PR #8)

The navigation toolbar includes a Fast Travel toggle. When enabled, the next destination selection performs an immediate camera transition and presents a persistent readout. Where both the prior destination and selected destination have known 3D positions, their separation is calculated in parsecs from the underlying Gaia stellar coordinates or the current Astronomy Engine geocentric planetary vectors, then converted to light-years. The readout also converts that distance to the equivalent light-travel time at c and explains that this is a camera/map transition, not spacecraft propulsion or a real-time journey.

The physical origin is updated after both cinematic and fast camera travel, allowing consecutive trips to report leg-by-leg distance rather than always measuring from Earth. For named-object resolver positions and AllWISE sky-direction markers, physical distance remains unknown; Fast Travel explicitly reports that no light-year value can be inferred. The Solar System visual scene compresses distances, but the travel calculation uses the underlying ephemeris AU vectors rather than rendered scene spacing. Star-to-star separation uses the Gaia distance-scaled 3D positions and remains subject to their catalogue distance/astrometric uncertainties. This is an educational navigation readout, not a spacecraft trajectory or an uncertainty-complete astrometric solution.


### Planetary surface and axial-tilt visual pass

The Earth-centered explorer now assigns equirectangular surface texture maps to Mercury, Saturn, Uranus, and Neptune in addition to the existing mapped worlds. The renderer also inclines each planet's spin axis using approximate reference axial tilts (including Venus's retrograde orientation and Uranus's extreme tilt); Saturn's ring plane follows its tilted equator. These are visual orientation cues, not a precision attitude/rotation ephemeris. The scene still exaggerates planetary radii and compresses Solar System distances for navigation, and surface textures are illustrative map products rather than live spacecraft imagery. Texture requests remain optional: the explorer's existing texture-loader fallback leaves a rendered body if an image cannot load. No new astronomical data or research candidates are created.


### Gaia DR3 all-sky background and Enterprise flight mode

The 3D explorer replaces its decorative random background star points with a browser-side Gaia DR3 bright-star sky sample (up to 4,000 rows, G magnitude < 8.5, five-parameter astrometric solutions). Catalogue RA/Dec are projected to a common distant sky shell for visual orientation; this is explicitly an angular sky-direction layer, not a physical 3D distance map. Proper motions are propagated approximately from each source's Gaia reference epoch to the current epoch. The existing nearby-star layer remains separate and retains its parallax-derived distance waypoints. If the Gaia TAP request fails, the app reports that the real background is unavailable and does not substitute synthetic stars.

Enterprise Mode adds an optional stylized, original science-vessel model and chase-camera piloting controls. Desktop keyboard controls: W/S forward/reverse, A/D yaw, arrow up/down pitch, arrow left/right yaw, Q/E roll; holding Space engages warp and moves forward at a faster scene-navigation speed, with streak effects and a speed readout. Touch devices receive an on-screen directional pad and hold-to-warp control. This is an interactive navigation mode, not a spacecraft simulator: scene units are visual map units, no real velocity or travel time is implied, and the ship's design is an illustrative fictional vessel. Planetary radii are enlarged for visibility while their scene distances remain compressed; catalogue and ephemeris values remain separate from rendered scale.


## Directional science scanner
- A fixed center reticle represents the current camera/ship sightline. The Scan control casts a ray from the camera through that reticle and checks the nearest loaded Solar System body, Gaia nearby-star waypoint, resolved named-object waypoint, or AllWISE research marker.
- The scan animation runs through signal acquisition, catalogue reading, and data verification before opening the matching dossier.
- Planet scans show the existing ephemeris-backed object description and navigation distance when available. Gaia scans open the Gaia dossier and exact-host NASA Exoplanet Archive lookup. Named-object scans expose resolver coordinates only. AllWISE scans expose the public catalogue record and explicitly state that it is not evidence of a Dyson sphere.
- A scan with no loaded catalogue object in the reticle reports that no object was identified; it does not fabricate a result.
- The scan is a visual navigation/lookup interaction, not a simulated spectrograph, physical signal detection, or new scientific measurement. It reports existing source data and provenance only.


## Physical-scale Solar System and interstellar navigation frames
- The Solar System now uses a linear geocentric AU coordinate frame: 1 AU = 4,225 scene units. Earth radius is 0.18 scene units, so the AU conversion is tied to Earth's physical radius; planetary radii use the same multiplier and actual mean-radius ratios. The Sun is rendered at 109.1 Earth radii at its ephemeris-derived Earth-relative direction. Planet positions come from Astronomy Engine geocentric vectors and are updated every 60 seconds.
- This makes Earth–Moon spacing, planet-to-planet distances, and planet diameter comparisons physically proportional within the Solar System frame. The camera uses a wide clipping range and deep zoom so the true scale can be explored; objects will naturally become tiny when viewed from far away.
- Nearby Gaia DR3 stars use a separate linear parsec frame at 6 scene units per parsec, with parallax-derived distance and uncertainty. The Solar System and interstellar neighborhood are separate local coordinate frames because a single float-based browser scene cannot simultaneously render Earth-radius objects and parsec-scale distances at one usable precision. Switching frames is an explicit cinematic scale transition, not a claim that the two scene-unit scales are identical.
- Gaia nearby-star marker diameters use Gaia DR3 GSP-Phot radius estimates when available, with one common visual multiplier. Their rendered markers remain magnified symbols for visibility; the dossier gives the radius estimate in solar radii. Missing stellar radii are left unavailable.
- Gaia all-sky background points are camera-following direction markers, not distance waypoints. They provide the star-filled sky without assigning false depth.
- Enterprise course-setting supports measured-distance Gaia waypoints and direction-only AllWISE survey vectors. A Gaia route uses its parallax-derived 3D waypoint and reports the catalogue distance estimate. An AllWISE route reaches only a visualization of the measured sky direction; its physical distance and target identity remain unknown.
- The public Project Dyson snapshot contains 48 AllWISE source positions, not 48 confirmed stars. Some SIMBAD positional matches are classified as galaxies or active-galaxy objects, and catalogue proximity does not prove physical association. The flight deck therefore calls these Project Dyson survey targets, never confirmed Dyson spheres or automatically confirmed stars.
- The scanner is an animated camera-axis raycast with catalogue lookup. It can identify the Sun, Solar System bodies, loaded Gaia nearby stars, resolved named-object waypoints, and AllWISE survey markers. It reveals existing measurements and source provenance; it is not a new observation or spectroscopic measurement.
