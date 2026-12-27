# Run and inspect a Gaia preview from an iPhone

This is an operator guide for the **manual** GitHub Actions preview. It does not make the workflow automatic, and it does not publish Gaia records to the public sky map.

## Start a bounded preview

1. Open the public observatory repository: https://github.com/JacksonBennett2/project-dyson-observatory
2. Sign in to GitHub in Safari (or the GitHub app, then open the repository in Safari).
3. Tap **Actions**.
4. Choose **Gaia DR3 bounded preview** in the workflow list.
5. Tap **Run workflow**.
6. Keep the defaults for the first run: RA 180°, Dec 0°, radius 0.25°, maximum 250 rows. These are a small technical demonstration, not a scientifically selected region.
7. Confirm **Run workflow**. The job contacts the ESA Gaia Archive; this is the first step that retrieves live Gaia data. It may take a few minutes.

## Inspect the result

1. Open the completed workflow run.
2. Scroll to **Artifacts**.
3. Download `gaia-dr3-unreviewed-preview-audit-manifest-and-quarantine`.
4. Open the ZIP in the iPhone Files app.
5. Inspect `gaia-dr3-preview.json` (records and query), `gaia-preview-audit.json` (engineering checks), and `gaia-ingestion-manifest.json` (provenance, hashes, software version, review state). The `staging/` folder contains the same batch copied into a quarantined package with an explicit non-public status.

## What the status means

- **Integrity passed** means the file is structurally consistent with engineering checks. It does not mean the sources are astrophysically interesting or scientifically validated.
- **Quarantined / unreviewed** means records are preserved for inspection but cannot appear in the public sky map.
- **Publication approved: false** is an intentional safety lock. A separate human scientific review and release decision are required.

## ELI5

Think of this like receiving a box of star measurements at a laboratory. First we check that the labels, counts, and numbers are intact. Then we put the box in a locked inspection room. Passing the package check does not mean we have decided what the stars are, and it definitely does not put them in the public exhibit.
