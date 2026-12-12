"""Builds supplement.md from the Round 2 tables (kept in supplement_base.md) plus Round 3 generated tables.
Usage: python build_supplement.py   (run after aggregate_r3.py and real_tables.py)"""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
res = ROOT / "results"
def block(text, tag):
    parts = text.split("\n\n")
    out, grab = [], False
    for ln in text.splitlines():
        if ln.strip() == tag: grab = True; continue
        if grab:
            if ln.startswith("|"): out.append(ln)
            elif out: break
    return "\n".join(out)
r3 = (res / "r3_tables.md").read_text(encoding="utf-8")
real = (res / "real_tables.md").read_text(encoding="utf-8")
base = (ROOT / "supplement_base.md").read_text(encoding="utf-8")
txt = base.replace("{{S_EQUAL}}", block(r3, "S_equal")).replace("{{T3_UNEQUAL}}", block(r3, "T3_unequal"))
r3_3 = real.split("R3_4")[0].replace("R3_3\n", ""); r3_4 = real.split("R3_4")[1]
txt = txt.replace("{{REAL3}}", r3_3.strip()).replace("{{REAL4}}", r3_4.strip())
(ROOT / "supplement.md").write_text(txt, encoding="utf-8"); print(len(txt.split()), "words")
