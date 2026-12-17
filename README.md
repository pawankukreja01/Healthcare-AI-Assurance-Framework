# Healthcare AI assurance | When should a model defer?

A reproducible, offline portfolio assessment of two supervised learning tasks. The review asks whether positive aggregate performance survives missing inputs, unequal data availability and changes in the decision threshold. Neither model is suitable for patient decisions on this evidence.

**Start with [Review.pdf](Review.pdf)** for the decision and technical appendix. Download [Dashboard.html](Dashboard.html) and open it locally in a browser with JavaScript enabled. All results are embedded. No server, account, uploads or patient identifiers are needed. The dashboard lets you switch between six partial outages and 19 thresholds for each classifier, inspect calibration and download aggregate evidence.

## Findings from the core run

| Question | Evidence | Decision |
| --- | --- | --- |
| Could imputation conceal a failure? | Removing six serum inputs raised progression MAE from 42.77 to 49.32 points. All 20 additional splits showed an increase. | Flag the outage before scoring. Test recovery time. |
| Who would wait? | When 28 missing panels were deliberately assigned to older records first, 28/53 aged 50+ and 0/58 younger records were withheld. | Track review time and group-specific burden. This scenario was constructed. |
| Did review improve the model? | Predictions on identical retained rows were unchanged. | Report coverage and error together. No post-review outcome was observed. |
| Does a different threshold help? | Logistic regression missed 4/53 positive samples at 0.50 and 2/53 at 0.30 with one false alarm at each. | Do not optimise on the test set. Validate a frozen choice on fresh data. |

## Rebuild

Python 3.12. Use a clean virtual environment. On Windows activate with .venv\\Scripts\\activate in cmd. On macOS or Linux use the commands below. Installation requires package access. Subsequent core runs use only local data.

~~~sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python run.py
node test_dashboard.js
~~~

The last step uses Node.js for a simulated control test and is optional. No npm packages are required. run.py replaces Dashboard.html, Review.pdf, evidence.json and sensitivity.csv. The narrative assumes the supplied datasets and fixed configuration. Revisit it after changing the protocol. Small floating-point differences are possible across platforms.

## Evidence map

- audit.py and review.py implement the regression model card, stress tests, linear SHAP and selective scoring.
- classification.py fits four classifiers. Malignant is always the positive class. Confusion counts, probability metrics and noise tests are in evidence.json.
- sensitivity.py generates the 20 repeated holdouts in sensitivity.csv.
- report.py and template.html produce the printable report and interactive dashboard.
- [METHODS.md](METHODS.md) contains model cards, uncertainty assumptions and sources. [GOVERNANCE.md](GOVERNANCE.md) maps risks to ownership and evidence.
- test_audit.py and test_assessment.py cover partition separation, score definitions, thresholds, coverage counts, group accounting, review flags and SHAP reconstruction. test_dashboard.js checks simulated controls against exported evidence. It does not test browser layout.
- .github/workflows/check.yml is configured for repository checks. Dockerfile supports an optional container build with docker build -t healthcare-audit . followed by docker run --rm healthcare-audit. Neither Docker nor hosted CI was executed here.

## Optional extensions

The supplied results use scikit-learn, including its multilayer perceptron and histogram gradient boosting. Optional dependencies are excluded from the verified results. In a separate environment install requirements-extra.txt, run python run.py --extra to include PyTorch and XGBoost, then python crosscheck.py to cross-check group MAE using Fairlearn. These extensions were syntax-checked only. They require separate execution and review. Run python run.py to restore the core reports.

## Scope and attribution

This is an AI-assisted educational prototype. The code and initial analysis were generated with ChatGPT. No GSK data, affiliation, external validation or regulatory approval. The repository contains aggregate results and loaders for public datasets. Credit the original dataset authors as described in METHODS.md.
