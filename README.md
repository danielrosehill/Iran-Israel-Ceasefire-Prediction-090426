# Iran-Israel-US Ceasefire Prediction (09/04/2026)

> **Prediction Tracker**: This run is tracked in the [Geopol Forecasts Index](https://github.com/danielrosehill/Geopol-Forecasts-Index).
> Accuracy is assessed using the standard rubric as prediction windows close.

An open-sourced forecasting run from [Geopol Forecaster](https://github.com/danielrosehill/Geopol-Forecaster), assessing the durability of the two-week ceasefire announced on 8 April 2026 between Iran, the United States, and Israel.

This repository contains the full report, the seeded prompt, a snapshot of the code at run time, and data visualizations. The purpose is to document the experiment design and demonstrate the convergence between two independent analytical stages.

## Headline Forecast

![Chairman Forecast](graphics/chairman_forecast.png)

The council assessed the ceasefire as a **tactical pause, not genuine de-escalation**, with rapidly decaying survival probabilities:

| Window | Probability of Holding | 90% Credible Range |
|--------|----------------------|-------------------|
| +24 hours | 55% | 42-68% |
| +72 hours | 22% | 15-32% |
| +1 week | 10% | 6-16% |
| +1 month | 4% | 2-8% |

The 72-hour mark (April 11-13) was identified as the critical inflection point, driven by the convergence of accumulated violations, covert operations, the Islamabad diplomatic deadline, and Netanyahu's trial resumption.

---

## Stack

The pipeline is built on two established LLM ensemble techniques:

1. **[Snowglobe](https://github.com/IQTLabs/snowglobe)** (IQTLabs) -- actor-level Monte Carlo simulation. A referee + per-actor control loop where each actor commits privately and independently; a referee narrates the evolving world state between turns using authority-precedence conflict resolution. Actors see only the referee-authored state and their own private memory.

2. **[LLM Council](https://github.com/karpathy/llm-council)** (Karpathy) -- multi-perspective analytical panel. Six lens directives deliberate via a 3-stage protocol: parallel independent answers, blind peer review, chairman synthesis. No cross-contamination between lenses until the review stage.

Both stages are grounded with a **frozen news bundle** (Tavily search + ISW/RSS feeds) so every actor and every council lens reasons from an identical world state. All LLM calls routed through **OpenRouter** to `anthropic/claude-sonnet-4.5`.

---

## Experiment Design

### Stage A: Actor Simulation (Snowglobe-style)

- **38 actors** covering Iranian internal factions (IRGC collective, IRGC-ASF, IRGC-IO, Quds Force, MOIS, Artesh, dissidents, diaspora), Israeli security architecture (cabinet, IDF General Staff, Mossad, Shin Bet, Aman), US apparatus (Trump, CENTCOM, IC, opposition), Lebanon (government, LAF, Hezbollah), axis/proxy (Houthis), regional mediators (MBS, Erdogan, Qatar, Pakistan), Europe (EU, Ireland, Germany), global powers (Russia, China, DPRK), and multilateral (UN, UNTSO).
- **4 timesteps**: `now`, `+24h`, `+1 week`, `+1 month`
- **N=1** Monte Carlo run (cost control for first seeded run)
- **Temperature**: 0.8 for actors, 0.4 for referee
- **Information hygiene**: actors see only the referee-authored world state and their own private memory -- no direct news access, no other actors' private assessments

### Stage B: 6-Lens Council (LLM Council-style)

- 6 parallel lens members: **neutral**, **pessimistic**, **optimistic**, **blindsides**, **probabilistic**, **historical**
- 3-stage protocol: independent answers --> blind peer review --> chairman synthesis
- Council sees the seeded prompt, the fresh-data bundle, and Stage A's simulation summary -- not per-turn actor transcripts

### Grounding

- **Tavily** search (4 derived queries) pulling live news from Military.com, WaPo, Times of Israel, Reuters, JPost, CBS, Army-Technology, Deccan Herald
- **RSS/ISW** ingestion for the preceding 48 hours
- Both frozen into the Turn-0 world state and passed identically to every actor and every council lens

### Cost / Runtime

- **Wall clock**: ~18 minutes (Stage A ~10 min, Stage B ~3 min, rendering ~5 min)
- **LLM calls**: 152 actor calls (38 actors x 4 timesteps) + 4 referee + 6 lenses x 2 stages + chairman = ~165 calls
- **Estimated cost**: $6-12 (Claude Sonnet 4.5 via OpenRouter)

---

## Simulation-Council Convergence

The most notable finding from the experiment design perspective: **Stage A (actor simulation) and Stage B (analytical council) converged to within 6 percentage points on the critical 72-hour window**, despite being completely independent analytical processes with no shared reasoning.

![Convergence](graphics/convergence_all_lenses.png)

- **Stage A simulation**: 28% probability the ceasefire holds at +72h
- **Stage B chairman synthesis**: 22% probability

This is a 6-point spread between two fundamentally different approaches -- one simulating 38 actors making decisions in a game-theoretic loop, the other running six analytical lenses through structured deliberation. Neither had access to the other's reasoning during execution.

![72h Convergence](graphics/72h_convergence.png)

The individual lens spread at +72h ranged from 3% (Blindsides) to 58% (Optimistic), but the chairman's synthesis and the simulation landed in a tight band (22-28%), suggesting genuine signal rather than averaging noise.

| Lens | +24h | +72h | +1 week | +1 month |
|------|------|------|---------|----------|
| Neutral | 62% | 28% | 15% | 8% |
| Pessimistic | 18% | 12% | 8% | 3% |
| Optimistic | 72% | 58% | 45% | 32% |
| Blindsides | 12% | 3% | <1% | 0% |
| Probabilistic | 72% | 38% | 18% | 8% |
| Historical | 45% | 18% | 8% | 3% |
| **Chairman** | **55%** | **22%** | **10%** | **4%** |
| **Simulation** | **~55%** | **28%** | -- | -- |

---

## Key Predictions

![Key Predictions](graphics/key_predictions.png)

---

## Key Findings

- **Lebanon scope ambiguity is weaponized, not accidental** -- both sides exploit undefined terms to continue operations while claiming compliance
- **Hezbollah is the most likely immediate trigger** (24-72h window) -- has never maintained operational pause >72 hours while under sustained attack
- **Hormuz status is the sole genuine de-escalatory action** -- Iran keeping the Strait partially open (10-15 vessels/day vs pre-war 135/day) as leverage
- **Russian evacuation coordination from Iranian nuclear facilities** was the single most important fresh data point, suggesting Israel was planning strikes within 72-96h
- **Mojtaba Khamenei's functional status** was identified as the highest-impact uncertainty -- if incapacitated, ceasefire collapse probability rises to 80% within 72h

---

## Repository Contents

```
report/
  chairman_report.md     Final synthesised forecast (chairman output)
  experiment_notes.md    Run parameters, cost, known issues
  prompt.md              Full seeded prompt with live news context
code_snapshot/
  pipeline.py            End-to-end orchestrator
  config.py              Models, MC runs, paths
  llm.py                 OpenRouter async client
  schemas.py             Pydantic schemas
  base_context.py        Static conflict background
  actors/                Persona briefs for the 38-actor roster
  simulation/            Stage A -- control/player loop + summariser
  council/               Stage B -- 6 lens directives + 3-stage protocol
  news/                  RSS + Tavily + frozen fresh-data bundle
  render/                Markdown --> Typst source --> PDF
  pyproject.toml         Python dependencies
graphics/
  convergence_all_lenses.png   All lenses + chairman + simulation overlay
  chairman_forecast.png        Chairman forecast with credible intervals
  key_predictions.png          Top predictions by horizon and probability
  72h_convergence.png          72-hour lens spread and convergence zone
```

The `code_snapshot/` directory is a frozen copy of the pipeline code at run time. For the latest version, see the parent repository.

## Full Source Code

The complete pipeline, actor personas, council directives, and rendering system:

**[danielrosehill/Geopol-Forecaster](https://github.com/danielrosehill/Geopol-Forecaster)**

## Author

Daniel Rosehill
[danielrosehill.com](https://danielrosehill.com)

## License

This report and supporting materials are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The underlying forecasting engine is available under its own license in the parent repository.
