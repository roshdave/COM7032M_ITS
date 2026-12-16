"""Generates report figures and performance measurements from the real system."""
import json
import sqlite3
import statistics
import sys
import tempfile
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "evidence" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

from its.ontology_service import OntologyService  # noqa: E402

BLUE, GREEN, ORANGE, GREY, INK = "#2952cc", "#1f8a4c", "#b7791f", "#9aa3b2", "#1d2433"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def box(ax, x, y, w, h, title, body, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc=color + "18", ec=color, lw=1.6))
    ax.text(x + w / 2, y + h - 0.32, title, ha="center", va="top", fontsize=10.5, weight="bold", color=color)
    ax.text(x + w / 2, y + h - 0.75, body, ha="center", va="top", fontsize=8.6, color=INK, linespacing=1.4)


def arrow(ax, x1, y1, x2, y2, label=""):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2))
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.12, label, ha="center", fontsize=7.8, color="#5b6577",
                bbox=dict(fc="white", ec="none", pad=1))


# ---------------------------------------------------------------- 1. architecture
fig, ax = plt.subplots(figsize=(11, 6.2))
ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")
box(ax, 0.3, 5.2, 4.2, 3.4, "Interface model", "Flask web UI (HTML/CSS/JS)\nDashboard & learning pathway\nPractice, graduated hints\nFeedback & explanations\nOntology explorer", BLUE)
box(ax, 5.9, 5.2, 4.2, 3.4, "Tutoring model", "Recommendation policy\n(remediate > continue > next)\nAdaptive item selection\nBug-library diagnosis\nExplanations (XAI)", ORANGE)
box(ax, 11.5, 5.2, 4.2, 3.4, "Student model", "Bayesian Knowledge Tracing\nper concept (params from OWL)\nAttempt & misconception log\nSQLite, pseudonymous ID\nExport / erase (UK GDPR)", GREEN)
box(ax, 5.9, 0.4, 4.2, 3.6, "Domain model", "fraction_tutor.owl (Protégé)\n25 classes, 31 properties\n81 individuals\nOWL 2 RL reasoning (owlrl)\nSPARQL queries (rdflib)", "#6b46c1")
box(ax, 11.5, 0.4, 4.2, 3.6, "Optional GenAI tutor", "LLM Socratic hints\nPrompt grounded in ontology\n(retrieval-augmented)\nAnswer-leak guardrail\nFallback to ontology hints", GREY)
box(ax, 0.3, 0.4, 4.2, 3.6, "Learner", "Pupil aged 10-13\n(KS2/KS3)\nWeb browser", INK)
arrow(ax, 2.4, 4.0, 2.4, 5.2, "answers, requests")
arrow(ax, 4.5, 6.9, 5.9, 6.9, "attempt")
arrow(ax, 10.1, 6.9, 11.5, 6.9, "update P(L)")
arrow(ax, 11.5, 6.2, 10.1, 6.2, "mastery")
arrow(ax, 8.0, 4.0, 8.0, 5.2, "SPARQL results")
arrow(ax, 10.1, 2.2, 11.5, 2.2, "context")
arrow(ax, 13.6, 4.0, 13.6, 5.2)
ax.text(8, 8.85, "FractionTutor: four-component ITS architecture", ha="center", fontsize=13, weight="bold", color=INK)
fig.savefig(OUT / "fig_architecture.png", dpi=180, bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- 2. Gantt chart
tasks = [
    ("1. Initiation: scope, domain choice, assumptions", 1, 1, "Plan"),
    ("2. Literature review (ITSs, ontologies, BKT, LLMs)", 1, 3, "Research"),
    ("3. Requirements & knowledge acquisition", 2, 2, "Analysis"),
    ("4. Sprint 1: ontology design in Protégé", 3, 2, "Build"),
    ("5. Sprint 2: domain service + reasoning + SPARQL", 4, 2, "Build"),
    ("6. Sprint 3: student model (BKT) + diagnosis", 6, 2, "Build"),
    ("7. Sprint 4: web UI + innovative features", 7, 2, "Build"),
    ("8. Testing (unit, integration, usability heuristics)", 8, 2, "Test"),
    ("9. Evaluation & comparison with existing ITSs", 9, 2, "Test"),
    ("10. Report writing & referencing", 9, 3, "Report"),
    ("11. Proof-reading, packaging & submission", 12, 1, "Report"),
]
colors = {"Plan": GREY, "Research": "#6b46c1", "Analysis": ORANGE, "Build": BLUE, "Test": GREEN, "Report": "#c53030"}
fig, ax = plt.subplots(figsize=(11, 5))
for i, (name, start, dur, kind) in enumerate(tasks):
    ax.barh(i, dur, left=start - 0.5, color=colors[kind], height=0.55)
ms = [(1.5, "M1 Scope\nagreed"), (3.5, "M2 Requirements\nsigned off"), (5.5, "M3 Ontology\nv1.0"),
      (8.5, "M4 Prototype\nfeature-complete"), (10.5, "M5 Evaluation\ncomplete"), (12.5, "M6\nSubmission")]
for x, label in ms:
    ax.axvline(x, color=INK, ls=":", lw=0.9)
    ax.plot(x, -0.9, marker="D", color=INK)
    ax.text(x, -1.3, label, ha="center", va="bottom", fontsize=7.5)
ax.set_yticks(range(len(tasks))); ax.set_yticklabels([t[0] for t in tasks], fontsize=8.6)
ax.invert_yaxis(); ax.set_ylim(len(tasks) - 0.4, -2.6)
ax.set_xticks(range(1, 13)); ax.set_xticklabels([f"W{w}" for w in range(1, 13)])
ax.set_xlim(0.5, 12.7); ax.grid(axis="x", color="#e3e7ee"); ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in colors.values()]
ax.legend(handles, colors.keys(), ncol=6, loc="lower center", bbox_to_anchor=(0.45, -0.17), frameon=False, fontsize=8)
ax.set_title("Project Gantt chart (12 weeks) with milestones M1-M6", fontsize=12, weight="bold", loc="left")
fig.savefig(OUT / "fig_gantt.png", dpi=180, bbox_inches="tight"); plt.close(fig)

onto = OntologyService()

# ---------------------------------------------------------------- 3. class hierarchy
tree = {
    "owl:Thing": ["TutoringEntity"],
    "TutoringEntity": ["Concept", "Question", "Misconception", "PedagogicalResource", "DifficultyLevel", "Learner"],
    "Concept": ["FractionConcept", "AdvancedConcept*", "FoundationalConcept\nCandidate*"],
    "FractionConcept": ["Representation\nConcept", "Relation\nConcept", "Operation\nConcept", "MixedNumber\nConcept"],
    "Question": ["Identification", "Equivalence", "Simplification", "Comparison", "Addition", "Subtraction", "MixedNumber", "Diagnostic\nQuestion*", "Challenge\nQuestion*"],
    "PedagogicalResource": ["Hint", "WorkedExample"],
}
G = nx.DiGraph()
for p, cs in tree.items():
    for c in cs:
        G.add_edge(p, c)
# horizontal layered layout: x = depth, y = leaf order
depth = {"owl:Thing": 0}
for p, cs in tree.items():
    for c in cs:
        depth[c] = depth[p] + 1
leaves_order = []


def order(n):
    kids = tree.get(n, [])
    if not kids:
        leaves_order.append(n)
    for k in kids:
        order(k)


order("owl:Thing")
pos = {n: (depth[n] * 2.2, -leaves_order.index(n)) for n in leaves_order}
for n in sorted(depth, key=lambda x: -depth[x]):
    if n not in pos:
        ys = [pos[k][1] for k in tree[n]]
        pos[n] = (depth[n] * 2.2, sum(ys) / len(ys))
fig, ax = plt.subplots(figsize=(11, 8))
nx.draw_networkx_edges(G, pos, ax=ax, arrows=False, edge_color="#9aa3b2")
for n, (x, y) in pos.items():
    defined = n.endswith("*")
    ax.text(x, y, n.replace("*", "").replace("\n", ""), ha="center", va="center", fontsize=8.2,
            bbox=dict(boxstyle="round,pad=0.35", fc="#fff7e0" if defined else "#eef2fb",
                      ec=ORANGE if defined else BLUE, lw=1.1))
ax.axis("off")
ax.set_title("FractionTutor ontology: class hierarchy (orange = defined classes classified by the reasoner)",
             fontsize=11.5, weight="bold", loc="left")
ax.set_ylim(-len(leaves_order) + 0.4, 0.8); ax.set_xlim(-1.2, 4 * 2.2 + 1.4)
fig.savefig(OUT / "fig_class_hierarchy.png", dpi=180, bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- 4. prerequisite graph
P = nx.DiGraph()
for cid, c in onto.concepts.items():
    P.add_node(cid)
    for pr in c.prerequisites:
        P.add_edge(pr, cid)
layers = {"C_FractionMeaning": (0, 0), "C_EquivalentFractions": (1, 0.9), "C_AddingLikeFractions": (1, -0.9),
          "C_SimplifyingFractions": (2, 1.6), "C_ComparingFractions": (2, 0.4), "C_AddingUnlikeFractions": (2, -0.9),
          "C_SubtractingUnlikeFractions": (3, -1.5), "C_MixedNumbers": (3, 0.4)}
lvl_col = {"Beginner": GREEN, "Intermediate": BLUE, "Advanced": ORANGE}
fig, ax = plt.subplots(figsize=(11, 4.8))
ax.set_xlim(-0.5, 3.5); ax.set_ylim(-2.1, 2.2); ax.axis("off")
artists = {}
for cid, (x, y) in layers.items():
    c = onto.concepts[cid]
    label = c.label.replace(" with ", "\nwith ").replace(" and ", "\nand ").replace("Understanding ", "Understanding\n")
    artists[cid] = ax.text(x, y, f"{c.order}. {label}", ha="center", va="center", fontsize=8,
                           bbox=dict(boxstyle="round,pad=0.45", fc="white", ec=lvl_col[c.level], lw=1.8))
fig.canvas.draw()
for u, v in P.edges():
    ax.annotate("", xy=(0, 0.5), xycoords=artists[v], xytext=(1, 0.5), textcoords=artists[u],
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2, shrinkA=4, shrinkB=4,
                                connectionstyle="arc3,rad=0.0"))
handles = [plt.Line2D([], [], marker="s", ls="", color=v, label=k) for k, v in lvl_col.items()]
ax.legend(handles=handles, loc="lower left", frameon=False, fontsize=8.5)
ax.set_title("Asserted hasPrerequisite relations (arrow = 'is prerequisite of'); the reasoner adds the transitive closure",
             fontsize=10.5, weight="bold", loc="left")
fig.savefig(OUT / "fig_prerequisites.png", dpi=180, bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- 5. mastery trajectory from the demo session
db = sqlite3.connect(str(ROOT / "data" / "its.db"))
rows = db.execute("SELECT question, concept, answer, correct, misconceptions, p_before, p_after FROM attempts "
                  "WHERE learner='blue_fox' ORDER BY id").fetchall()
fig, ax = plt.subplots(figsize=(10, 4.2))
series = {}
for i, (q, c, a, ok, mis, pb, pa) in enumerate(rows, start=1):
    series.setdefault(c, []).append((i, pb, pa, ok, json.loads(mis)))
cols = [BLUE, GREEN, ORANGE]
for (c, pts), col in zip(series.items(), cols):
    xs = [pts[0][0] - 1] + [p[0] for p in pts]
    ys = [pts[0][1]] + [p[2] for p in pts]
    ax.plot(xs, ys, marker="o", color=col, label=onto.concepts[c].label)
    for i, pb, pa, ok, mis in pts:
        if mis:
            ax.annotate(onto.misconceptions[mis[0]].label, (i, pa), textcoords="offset points", xytext=(6, -14),
                        fontsize=7.5, color="#c53030")
ax.axhline(0.95, color=INK, ls="--", lw=0.9); ax.text(0.2, 0.965, "mastery threshold 0.95", fontsize=8)
ax.set_xlabel("Attempt number"); ax.set_ylabel("P(mastery), BKT"); ax.set_ylim(0, 1.05)
ax.set_xticks(range(0, len(rows) + 1))
ax.legend(frameon=False, fontsize=8.5, loc="center right"); ax.grid(color="#eef0f3")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.set_title("Mastery estimates during the scripted walkthrough (learner 'blue_fox', 11 attempts)",
             fontsize=11, weight="bold", loc="left")
fig.savefig(OUT / "fig_mastery_trajectory.png", dpi=180, bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- 6. performance
from app import create_app  # noqa: E402
from its.store import Store  # noqa: E402

t0 = time.perf_counter(); OntologyService(); load_time = time.perf_counter() - t0
app = create_app(Store(Path(tempfile.mkdtemp()) / "perf.db")); app.config["TESTING"] = True
client = app.test_client()
client.post("/", data={"pseudonym": "perf_user", "consent": "1"})
routes = {"Dashboard": ("get", "/dashboard", None), "Concept page": ("get", "/concept/C_EquivalentFractions", None),
          "Practice (question selection)": ("get", "/practice/C_FractionMeaning", None),
          "Submit answer (check+diagnose+BKT)": ("post", "/answer/Q01", {"answer": "3/5"}),
          "Hint request": ("get", "/hint/Q01", None), "Ontology explorer": ("get", "/ontology", None)}
perf = {"ontology_load_and_reasoning_s": round(load_time, 2)}
for name, (m, url, data) in routes.items():
    ts = []
    for _ in range(30):
        t = time.perf_counter()
        r = client.post(url, data=data) if m == "post" else client.get(url)
        ts.append((time.perf_counter() - t) * 1000)
        assert r.status_code == 200, (url, r.status_code)
    perf[name] = {"median_ms": round(statistics.median(ts), 1), "p95_ms": round(sorted(ts)[int(0.95 * len(ts)) - 1], 1)}
(ROOT / "evidence" / "performance.json").write_text(json.dumps(perf, indent=2))
print(json.dumps(perf, indent=2))
print("trajectory rows:", rows)
