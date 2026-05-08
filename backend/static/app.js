const els = {
  file: document.getElementById("file"),
  sequence: document.getElementById("sequence"),
  translate: document.getElementById("translate"),
  clear: document.getElementById("clear"),
  output: document.getElementById("output"),
  meta: document.getElementById("meta"),
};

function setMeta(meta) {
  if (!meta) {
    els.meta.textContent = "";
    return;
  }
  const invalid = meta.invalidChars ? `Invalid chars removed: ${meta.invalidChars}` : "No invalid chars removed";
  const remainder = meta.remainder ? `Remainder (not translated): ${meta.remainder}` : "No remainder";
  els.meta.textContent = `${invalid} • Cleaned length: ${meta.cleanedLength} • Codons: ${meta.codonsTranslated} • ${remainder}`;
}

async function translate() {
  els.output.textContent = "Translating…";
  setMeta(null);

  try {
    let res;
    const file = els.file.files && els.file.files[0];

    if (file) {
      const form = new FormData();
      form.append("file", file);
      res = await fetch("/api/translate", { method: "POST", body: form });
    } else {
      const sequence = els.sequence.value || "";
      res = await fetch("/api/translate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sequence }),
      });
    }

    if (!res.ok) {
      const txt = await res.text();
      throw new Error(`Request failed (${res.status}): ${txt}`);
    }

    const data = await res.json();
    els.output.textContent = data.aminoAcids || "";
    setMeta(data.meta);
  } catch (e) {
    els.output.textContent = "";
    setMeta(null);
    alert(e?.message || String(e));
  }
}

function clearAll() {
  els.file.value = "";
  els.sequence.value = "";
  els.output.textContent = "";
  setMeta(null);
}

els.translate.addEventListener("click", translate);
els.clear.addEventListener("click", clearAll);

