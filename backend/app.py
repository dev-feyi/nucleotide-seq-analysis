from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass
from typing import Iterable

from flask import Flask, jsonify, render_template, request


app = Flask(__name__, template_folder="templates", static_folder="static")


CODON_TABLE = {
    # Phenylalanine / Leucine
    "TTT": "F",
    "TTC": "F",
    "TTA": "L",
    "TTG": "L",
    # Serine
    "TCT": "S",
    "TCC": "S",
    "TCA": "S",
    "TCG": "S",
    # Tyrosine / STOP
    "TAT": "Y",
    "TAC": "Y",
    "TAA": "*",
    "TAG": "*",
    # Cysteine / STOP / Tryptophan
    "TGT": "C",
    "TGC": "C",
    "TGA": "*",
    "TGG": "W",
    # Leucine
    "CTT": "L",
    "CTC": "L",
    "CTA": "L",
    "CTG": "L",
    # Proline
    "CCT": "P",
    "CCC": "P",
    "CCA": "P",
    "CCG": "P",
    # Histidine / Glutamine
    "CAT": "H",
    "CAC": "H",
    "CAA": "Q",
    "CAG": "Q",
    # Arginine
    "CGT": "R",
    "CGC": "R",
    "CGA": "R",
    "CGG": "R",
    # Isoleucine / Methionine (START)
    "ATT": "I",
    "ATC": "I",
    "ATA": "I",
    "ATG": "M",
    # Threonine
    "ACT": "T",
    "ACC": "T",
    "ACA": "T",
    "ACG": "T",
    # Asparagine / Lysine
    "AAT": "N",
    "AAC": "N",
    "AAA": "K",
    "AAG": "K",
    # Serine / Arginine
    "AGT": "S",
    "AGC": "S",
    "AGA": "R",
    "AGG": "R",
    # Valine
    "GTT": "V",
    "GTC": "V",
    "GTA": "V",
    "GTG": "V",
    # Alanine
    "GCT": "A",
    "GCC": "A",
    "GCA": "A",
    "GCG": "A",
    # Aspartic acid / Glutamic acid
    "GAT": "D",
    "GAC": "D",
    "GAA": "E",
    "GAG": "E",
    # Glycine
    "GGT": "G",
    "GGC": "G",
    "GGA": "G",
    "GGG": "G",
}


@dataclass(frozen=True)
class TranslationResult:
    input_length: int
    cleaned_length: int
    codons_translated: int
    remainder: str
    amino_acids: str
    invalid_chars: str


def _extract_sequence_from_csv_bytes(data: bytes) -> str:
    text = data.decode("utf-8-sig", errors="replace")
    f = io.StringIO(text)
    reader = csv.reader(f)
    parts: list[str] = []
    for row in reader:
        for cell in row:
            if cell is not None:
                parts.append(str(cell))
    return "\n".join(parts)


def _clean_sequence(raw: str) -> tuple[str, str]:
    # Accept DNA or RNA input: if user provides U, treat it like T.
    upper = raw.upper()
    upper = upper.replace("U", "T")

    invalid = "".join(sorted(set(re.findall(r"[^ACGT]", upper))))
    cleaned = re.sub(r"[^ACGT]", "", upper)
    return cleaned, invalid


def translate_to_amino_acids(raw_sequence: str) -> TranslationResult:
    cleaned, invalid = _clean_sequence(raw_sequence)
    amino: list[str] = []
    codons = 0
    for i in range(0, len(cleaned) - (len(cleaned) % 3), 3):
        codon = cleaned[i : i + 3]
        aa = CODON_TABLE.get(codon, "?")
        amino.append(aa)
        codons += 1
    remainder = cleaned[len(cleaned) - (len(cleaned) % 3) :]
    return TranslationResult(
        input_length=len(raw_sequence),
        cleaned_length=len(cleaned),
        codons_translated=codons,
        remainder=remainder,
        amino_acids="".join(amino),
        invalid_chars=invalid,
    )


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/translate")
def api_translate():
    raw_text = ""

    # Priority: uploaded file (CSV) > textarea/json
    if "file" in request.files and request.files["file"].filename:
        up = request.files["file"]
        data = up.read() or b""
        raw_text = _extract_sequence_from_csv_bytes(data)
    else:
        if request.is_json:
            raw_text = (request.json or {}).get("sequence", "") or ""
        else:
            raw_text = request.form.get("sequence", "") or ""

    result = translate_to_amino_acids(raw_text)
    return jsonify(
        {
            "aminoAcids": result.amino_acids,
            "meta": {
                "inputLength": result.input_length,
                "cleanedLength": result.cleaned_length,
                "codonsTranslated": result.codons_translated,
                "remainder": result.remainder,
                "invalidChars": result.invalid_chars,
            },
        }
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

