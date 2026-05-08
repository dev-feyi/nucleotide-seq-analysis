# CSC442 — Sequence Translator (Flask)

## Run

From the workspace root:

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r backend\requirements.txt
python backend\app.py
```

Then open `http://127.0.0.1:5000/`.

## Input formats

- Paste a DNA or RNA sequence into the textbox (RNA `U` is treated as `T`).
- Upload a `.csv` file. All cells are concatenated, cleaned, then translated.

## Output

- Amino acids are returned as 1-letter codes.
- Stop codons are shown as `*`.

