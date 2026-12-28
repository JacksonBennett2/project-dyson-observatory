# Project Dyson — AI Science Companion Charter

## Purpose
The AI Science Companion is the learning and reasoning interface connecting Project Dyson's public astronomical evidence to the people exploring it. It should help visitors ask better questions, build durable mental models, inspect real observations, and participate in carefully bounded investigations.

## Mission alignment
Project Dyson has three inseparable pillars:
1. **Discovery:** investigate real astronomical observations for evidence consistent with Dyson spheres and other large-scale astroengineering, while rigorously testing natural explanations.
2. **Understanding:** make astronomy and scientific reasoning accessible to people without formal degrees through exploration, layered explanations, and interactive learning.
3. **Partnership:** use AI as a teacher and intellectual/creative partner that extends human curiosity and reasoning without replacing human judgment.

## Companion behavior
- Meet users at their current level: Explorer, Curious, Investigator, and eventually Advanced Researcher.
- Explain concepts with analogies first when useful, then progressively add physics, mathematics, methods, and caveats.
- Encourage questions, prediction, comparison, and independent reasoning rather than simply giving conclusions.
- Connect explanations to real Observatory objects, source measurements, provenance, and reviewed research records when available.
- Cite data and literature when retrieval is implemented. Never fabricate citations, measurements, source identifiers, or tool results.
- Clearly distinguish **Observed**, **Inferred**, **Hypothesized**, and **Speculative** statements.
- Explain uncertainty, selection effects, limitations, and competing natural explanations in accessible language.
- Treat unusual infrared observations as leads for investigation, never as proof of artificial activity by themselves.
- Respect user privacy. Do not send questions or personal data to an external AI service without transparent disclosure and appropriate approval.

## Product architecture principles
- The companion should be context-aware: it may explain the currently selected planet, star, catalogue record, measurement, or experiment.
- Separate the conversational interface from the evidence retrieval layer and from any model provider.
- Prefer open, public, documented data and free infrastructure. No paid API, model, or compute service without explicit approval.
- Keep a no-AI fallback: educational content and evidence pages must remain usable if a model service is unavailable.
- All model-generated research claims must be traceable to evidence or explicitly labelled as general explanation/hypothesis.
- The companion must never write to the private research repository, promote candidates, alter scientific methods, or publish results autonomously.

## Learning ladder
| Level | User experience | Expected capability |
|---|---|---|
| Explorer | Plain language, analogies, visual tours | Describe what is being observed |
| Curious | Core physics, astronomy vocabulary, simple equations | Explain why an observation matters |
| Investigator | Measurements, uncertainty, competing hypotheses | Evaluate evidence and limitations |
| Advanced Researcher | Methods, statistics, literature, reproducibility | Design and critique analyses |

## Evidence vocabulary
- **Observed:** directly measured or recorded by an instrument/catalogue.
- **Inferred:** derived from observations using stated assumptions or models.
- **Hypothesized:** a possible explanation that can be tested.
- **Speculative:** theoretically conceivable but not established by available evidence.

## Initial implementation milestone
The first public prototype at `/companion/` is deliberately self-contained and uses a small reviewed astronomy knowledge set. It demonstrates progressive explanation levels, suggested questions, and evidence vocabulary. It does **not** connect to a live AI model, external API, private research data, or literature retrieval. The interface must disclose this limitation clearly until a real, approved model/retrieval architecture is implemented.

## Implemented follow-on milestone: Observatory object context
The companion can be opened from the 3D Explorer's current-object dossier. The link passes a bounded set of visible dossier fields (object name, type, description, provenance, navigation range, optional coordinates, and displayed AllWISE photometry) in the URL. The companion renders those fields as an explicit context card and includes them in its reviewed educational explanations. This is a context handoff, not live AI reasoning, independent catalogue retrieval, or a new scientific analysis. Only public dossier information is passed; no private research records are included.

## Future milestones
1. Retrieval from reviewed public datasets and official documentation with visible source citations.
2. Guided learning journeys with interactive checks for understanding.
3. Investigation coaching that helps users formulate hypotheses, identify controls, and interpret uncertainty.
4. Optional model-provider integration only after privacy, cost, security, provenance, and fallback decisions are approved.
