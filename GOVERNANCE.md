# Illustrative decision record

**Disposition: offline evaluation only.** The proposed reviewer would allow methodology research and withhold operational use. No authorisation, stakeholder sign-off or compliance determination has occurred.

## Risk register

| Failure and consequence | Detection | Current control | Proposed owner and remaining evidence |
|---|---|---|---|
| Median replacement masks a laboratory outage and increases error | Compare paired errors and missing field counts | Withhold incomplete panels in simulation | Data engineer verifies units and feed status, tests alert and recovery |
| Review queues delay one group disproportionately | Compare referral fractions, waiting times and resolutions | Scenario analysis measures fractions only | Operations lead defines capacity and acceptable waits before a pilot |
| Wide intervals create false confidence | Inspect width and empirical coverage together | Report both, restrict use | Domain lead defines meaningful tolerances |
| Classification cutoff conceals missed positives | Threshold sweep with confusion counts | No automatic threshold recommendation | Statistician agrees loss function and locks threshold before external evaluation |
| Underrepresented groups receive worse estimates | MAE gaps, intervals and intersections | Flag inconclusive evidence | Research lead requires sufficient sample sizes for a specified precision |
| Pipeline or population changes invalidate results | Re-run frozen evidence on new versions | Reproducible tests and review record | Quality lead retains versions and agrees pause and revalidation triggers |

## Evidence mapping

[NIST AI RMF Core](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/)

- Govern — Record the decision, proposed owners, unresolved risks and sign-off requirements.
- Map — Define intended scope, downstream decisions and consequences in METHODS.md.
- Measure — Inspect evidence.json, sensitivity.csv, tests and the technical appendix.
- Manage — Apply review rules, retain offline restrictions, track unresolved actions and require a new decision for a change of use.

[EMA and FDA guiding principles of good AI practice in drug development](https://www.ema.europa.eu/en/documents/other/guiding-principles-good-ai-practice-drug-development_en.pdf)

| Review topic | Prototype evidence | Missing before any real use |
|---|---|---|
| Human oversight and risk | Deferral rule and simulated burden | Human factors, accountable operators and escalation testing |
| Context and data | Purpose, exclusions, attribution and split protocol | Verified provenance, data rights, representative cohort and domain review |
| Model development and performance | Fixed baselines, uncertainty, stress tests, subgroup checks | Independent validation and predefined criteria |
| Lifecycle and communication | Rebuild workflow, decision brief and model cards | Approved change control, ongoing monitoring and user feedback |

[EU AI Act assessment questions](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng) for a future change of use. Who provides and deploys the system, where and for what intended purpose? Does product legislation apply? Which classification, oversight, record keeping and incident obligations follow? Refer those questions to qualified legal and quality reviewers. No risk category is assigned here.

## Proposed review process

If any required data feed fails, pause affected predictions, log reason and version, request data correction and independently verify recovery. Record queue duration and group-specific review rates. Escalate unexpected disparities or deteriorating performance to the review chair. Resume only after validation against agreed criteria and documented approval. These are proposed controls, not implemented production monitoring.
