# INTELEX AI (Team Beyond Vision)
Academic elephant catalogue prototype. **Simulated data only.** No recognition or matching.

    INTELEX_AI/
      app.py  style.css  catalogue_v2.py  test_catalogue_v2.py  requirements.txt
      .streamlit/config.toml   assets/   screenshots/   TEST_NOTES.md

## Run on Windows 11 (PowerShell, inside the extracted folder)
    py -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt
    .\.venv\Scripts\python -m unittest -v test_catalogue_v2
    .\.venv\Scripts\python -m streamlit run app.py

Back up `elephant_catalogue_v2.db` before replacing an older copy. No migration is needed.
The opening is in `app.py` (the `intro` block) and `style.css` (`.intro`). It plays once per browser session;
reloading the tab starts a new session.

## Assets and limits
- Logo pieces are cut from your logo image: black made transparent, corner sparkle removed. Original kept in `assets/`.
- Elephant, card art, outlines and hologram are cropped from your design PDF. Rings are CSS.
- No reference video was attached, so motion follows the written timeline.
- A plain loading screen may appear briefly before the black opening.
- Selected upload files are cleared if you leave Add Elephant Record; typed text and choices are kept.
- Fonts are Streamlit's defaults. No editing or sign-in. Future dates are accepted.
