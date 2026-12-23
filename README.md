# ER Clinical Copilot - BTĐ module v0.1

Files:
- `btd_calculator.py`: pure Python conversion core
- `btd_streamlit.py`: Streamlit UI, exports `render_btd()`
- `test_btd.py`: automated tests

## Installation in existing app
Copy `btd_calculator.py` and `btd_streamlit.py` beside your `app.py`.
In the existing app's navigation, add:

```python
from btd_streamlit import render_btd
# In the branch used for the BTĐ tile/page:
render_btd()
```

Do not replace `app.py` or existing score/ABG modules.
Run tests using `python -m pytest -q test_btd.py` and standalone UI using `streamlit run btd_streamlit.py`.

## Safety
Arithmetic helper only. No patient-data storage, no recommended dosing, no pump control, no auto prescribing. All concentrations except fixed manufacturer clevidipine are user-entered, not approved recipes. Nicardipine preparations vary; check actual label and site protocol. Clevidipine must not be diluted.
