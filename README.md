# ER Clinical Copilot — MVP 0.1

A compact, Vietnamese-language, adult emergency-department **research/demo** Streamlit app based on the user's six-tile reference UI.

## Active modules
1. Scores: GCS, qSOFA, NEWS2 (Scale 1/2), CURB-65.
2. ABG: pH classification, component screening, Winter's formula for metabolic acidosis, anion gap, albumin-adjusted AG and delta ratio.
3. Infusion rate: concentration conversion and mcg/kg/min <-> mL/h. **No drug doses or compounding recipes are prescribed.**

Inactive placeholders: Medications, ECG Quick, Emergency protocols.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Cloud
New GitHub repository -> deploy `app.py` from `main`. No API key or Secrets needed. Do not upload patient identifiers or keys.

## Clinical boundaries
- Research and training only. Do not use unvalidated software to set a drug pump, prescribe medication, triage patients, or make clinical decisions.
- NEWS2 SpO2 Scale 2 only when specifically selected by an appropriately qualified clinician; use NEWS2 alongside clinical judgment.
- qSOFA alone is not a sepsis screening/diagnostic rule-out tool.
- GCS when a component cannot be assessed needs special notation; do not record it as 1 by default.
- ABG algorithms are simplified; interpret clinical course, chronicity and chemistry/ABG discrepancies.
- Infusion assumes entered mg refers to the same defined active amount as the written order and final volume is correct. Independent double-check and local drug SOP required.
- Scoring and calculator engines have unit tests, but **not clinical validation**. Before clinical deployment require independent pharmacist/clinician review, acceptance tests, versioned clinical references, governance, and safe release procedure.

## References (verify latest and local SOP)
- Royal College of Physicians NEWS2: https://www.rcp.ac.uk/improving-care/resources/national-early-warning-score-news-2/
- NEWS2 full report: https://www.rcp.ac.uk/media/a4ibkkbf/news2-final-report_0_0.pdf
- Merck Manual, Acid-Base Disorders: https://www.merckmanuals.com/professional/nephrology/acid-base-regulation-and-disorders/acid-base-disorders
- NICE pneumonia severity scores CURB65 guidance: https://www.nice.org.uk/guidance/ng250

## Automated test
```bash
python -m unittest discover -s tests -v
```
