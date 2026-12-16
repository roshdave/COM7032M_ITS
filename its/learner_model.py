"""Learner (student) model: Bayesian Knowledge Tracing (Corbett and Anderson, 1994) plus an
explainable pedagogical policy that recommends the next concept using the ontology's
inferred prerequisite graph."""
from __future__ import annotations

from dataclasses import dataclass

MASTERY_THRESHOLD = 0.95


def bkt_update(p_known: float, correct: bool, p_transit: float, p_slip: float, p_guess: float) -> float:
    """One BKT step: Bayesian posterior given the observation, then the learning transition."""
    if correct:
        num = p_known * (1 - p_slip)
        den = num + (1 - p_known) * p_guess
    else:
        num = p_known * p_slip
        den = num + (1 - p_known) * (1 - p_guess)
    posterior = num / den if den else p_known
    return posterior + (1 - posterior) * p_transit


@dataclass
class Recommendation:
    concept_id: str | None
    reasons: list[str]
    kind: str  # 'remediate' | 'continue' | 'next' | 'complete'


def concept_status(onto, mastery: dict[str, float]) -> dict[str, str]:
    """mastered / unlocked / locked for every concept."""
    status = {}
    for cid, c in onto.concepts.items():
        p = mastery.get(cid, c.bkt["p_init"])
        if p >= MASTERY_THRESHOLD:
            status[cid] = "mastered"
        elif all(mastery.get(pr, 0) >= MASTERY_THRESHOLD for pr in c.all_prerequisites):
            status[cid] = "unlocked"
        else:
            status[cid] = "locked"
    return status


def recommend(onto, mastery: dict[str, float], recent_misconceptions: list[str],
              current: str | None = None) -> Recommendation:
    status = concept_status(onto, mastery)
    label = lambda c: onto.concepts[c].label  # noqa: E731

    # 1. Remediation: a misconception diagnosed recently whose home concept is not yet mastered
    for mid in recent_misconceptions:
        m = onto.misconceptions.get(mid)
        if not m:
            continue
        homes = [local_c for local_c, c in onto.concepts.items()
                 if mid in [x.id for x in onto.concept_misconceptions(local_c)]]
        for home in sorted(homes, key=lambda h: onto.concepts[h].order):
            if status[home] != "mastered" and status[home] != "locked":
                return Recommendation(home, [
                    f"You recently showed the misconception '{m.label}'.",
                    f"The ontology links this misconception to '{label(home)}' "
                    f"(hasCommonMisconception), and your mastery there is "
                    f"{mastery.get(home, onto.concepts[home].bkt['p_init']):.0%}.",
                    "Practising it now targets the root cause before moving on."], "remediate")

    # 2. Keep going on the current concept if it is unlocked but not yet mastered
    if current and status.get(current) == "unlocked":
        p = mastery.get(current, onto.concepts[current].bkt["p_init"])
        return Recommendation(current, [
            f"Your estimated mastery of '{label(current)}' is {p:.0%}; the mastery threshold is {MASTERY_THRESHOLD:.0%}.",
            "A few more correct answers will confirm mastery."], "continue")

    # 3. Next unlocked concept in curriculum order
    unlocked = [c for c in onto.concepts if status[c] == "unlocked"]
    if unlocked:
        nxt = min(unlocked, key=lambda c: onto.concepts[c].order)
        c = onto.concepts[nxt]
        reasons = []
        if c.all_prerequisites:
            reasons.append("All prerequisites are mastered: " +
                           ", ".join(label(p) for p in c.all_prerequisites) +
                           " (prerequisite chain inferred by the reasoner from the transitive hasPrerequisite property).")
        else:
            reasons.append(f"'{c.label}' has no prerequisites, so it is the natural starting point.")
        reasons.append(f"It is the earliest unlocked concept in the curriculum order (position {c.order}).")
        reasons.append(f"Current mastery estimate: {mastery.get(nxt, c.bkt['p_init']):.0%}.")
        return Recommendation(nxt, reasons, "next")

    return Recommendation(None, ["Every concept is mastered. Well done!"], "complete")


def select_question(onto, concept_id: str, p_known: float, answered_correctly: set[str],
                    last_question: str | None = None):
    """Adaptive item selection: match question difficulty to the mastery estimate and avoid repeats."""
    target = 1 if p_known < 0.5 else 2 if p_known < 0.8 else 3
    pool = [q for q in onto.questions_for(concept_id) if q.id not in answered_correctly and q.id != last_question]
    if not pool:  # all answered correctly: allow repeats except the last one
        pool = [q for q in onto.questions_for(concept_id) if q.id != last_question] or onto.questions_for(concept_id)
    return min(pool, key=lambda q: (abs(q.difficulty - target), q.difficulty, q.id))
