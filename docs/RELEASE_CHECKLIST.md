# Public observatory release checklist

This checklist is deliberately stricter than automated CI. A passing workflow does not replace human review or device testing.

## Automated checks

- [x] Public dashboard schema and snapshot validator pass.
- [x] Public/private boundary scanner passes against the exact reviewed file allowlist.
- [x] Accessibility and mobile smoke tests pass for all public pages.
- [x] Embedded JavaScript syntax checks pass.
- [x] All required public pages exist.
- [ ] Review the complete pull-request diff, including data and outbound links.

## Hands-on browser and device checks

- [ ] Open the draft preview or a locally served copy in current iOS Safari on an iPhone.
- [ ] Check narrow layouts at approximately 320, 375, 390, and 430 CSS pixels, plus landscape.
- [ ] Confirm the page has no unintended horizontal scrolling; wide measurement tables should scroll within their own containers.
- [ ] Test touch drag, pinch zoom, source selection, 3D/2D switching, focus-population controls, source search, and reset.
- [ ] Confirm the 2D sky map and source catalogue remain usable if WebGL is unavailable or disabled.
- [ ] Test keyboard-only navigation, visible focus, skip links, source selection buttons, and form labels.
- [ ] Test with VoiceOver on iOS and at least one desktop screen reader if available.
- [ ] Check that reduced-motion settings are respected.
- [ ] Confirm text and control contrast in the rendered UI, not only in CSS source.
- [ ] Verify external catalogue links open the intended public resources.

## Scientific and publication review

- [ ] Confirm the public snapshot still contains only the approved 48-source sample and reviewed measurement subset.
- [ ] Confirm the AllWISE DOI and required attribution are visible in the methodology page.
- [ ] Confirm there are no private repository URLs, private workflow runs, raw logs, credentials, personal data, or unreviewed results.
- [ ] Confirm the experiment archive labels literature records as unverified leads.
- [ ] Confirm the site does not label any source artificial or imply physical distance without validated data.
- [ ] Obtain explicit approval for the exact public snapshot and pull-request merge.
- [ ] After merge, verify GitHub Pages deployment succeeds and test the actual public URL before announcing release.

## Current status

The automated checks passed in [GitHub Actions run 52114682932](https://github.com/JacksonBennett2/project-dyson-observatory/actions/runs/52114682932) on the current draft branch. The full human review and device checks remain outstanding. Hands-on iPhone/browser, screen-reader, and deployed-site checks cannot be truthfully marked complete until a person tests the rendered preview and deployed release. No merge or deployment is authorized by this checklist.
