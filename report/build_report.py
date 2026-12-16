"""Builds the COM7032M report (.docx) from the real system's evidence."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))

import content_a  # noqa: E402
import content_b  # noqa: E402
import content_c  # noqa: E402
from docbuilder import Report  # noqa: E402
from its.ontology_service import OntologyService  # noqa: E402

OUT = ROOT / "COM7032M_FractionTutor_ITS_Report.docx"


def build(words="TBC"):
    test_log = (ROOT / "evidence" / "test_results.txt").read_text(encoding="utf-8")
    test_log = re.sub(r"\s+\[\s*\d+%\]", "", test_log).replace("tests/test_its.py::", "")
    ctx = {
        "fig": ROOT / "evidence" / "figures",
        "screens": ROOT / "evidence" / "screens",
        "perf": json.loads((ROOT / "evidence" / "performance.json").read_text()),
        "stats": OntologyService().stats(),
        "test_log": test_log.strip(),
        "words": words,
    }
    import math
    meds = [v["median_ms"] for k, v in ctx["perf"].items() if isinstance(v, dict) and k != "Ontology explorer"]
    ctx["max_med"] = max(meds)
    ctx["med_bound"] = int(math.ceil(max(meds) / 10.0) * 10)
    r = Report()
    content_a.build(r, ctx)
    content_b.build(r, ctx)
    content_c.build(r, ctx)
    r.save(OUT)
    return r


def body_word_count(r):
    """Words in body paragraphs from Abstract up to (not including) References; tables excluded."""
    count, on = 0, False
    for p in r.doc.paragraphs:
        if p.style.name == "Heading 1":
            if p.text.startswith("1. Introduction"):
                on = True
            elif p.text.startswith("References"):
                on = False
        if on and p.style.name not in ("Caption",) and not p.text.startswith(("SELECT", "P(L")):
            count += len(p.text.split())
    return count


if __name__ == "__main__":
    first = build()
    n = body_word_count(first)
    build(words=f"{round(n, -2):,}")
    print("saved", OUT, "body words:", n, "figures:", first.fig_n, "tables:", first.tab_n)
