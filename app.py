"""FractionTutor — an ontology-driven Intelligent Tutoring System (Flask web interface).

Run:  python app.py   then open http://127.0.0.1:5000
"""
from __future__ import annotations

import json
import os
import secrets

from flask import (Flask, Response, abort, flash, jsonify, redirect, render_template, request,
                   session, url_for)

from its import llm_tutor
from its.diagnosis import check_answer, diagnose
from its.learner_model import MASTERY_THRESHOLD, bkt_update, concept_status, recommend, select_question
from its.ontology_service import get_ontology
from its.store import Store


def create_app(store: Store | None = None) -> Flask:
    app = Flask(__name__)
    app.secret_key = os.environ.get("ITS_SECRET_KEY", secrets.token_hex(32))
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
    onto = get_ontology()
    db = store or Store()

    def learner():
        lid = session.get("learner")
        if not lid:
            abort(redirect(url_for("start")))
        return lid

    def mastery_of(lid):
        stored = db.mastery(lid)
        return {cid: stored.get(cid, c.bkt["p_init"]) for cid, c in onto.concepts.items()}

    @app.template_filter("labels")
    def labels(ids):
        return ", ".join(onto.concepts[i].label for i in ids if i in onto.concepts)

    @app.context_processor
    def inject():
        return {"threshold": MASTERY_THRESHOLD, "learner_id": session.get("learner")}

    # ------------------------------------------------------------------ pages
    @app.route("/", methods=["GET", "POST"])
    def start():
        if request.method == "POST":
            name = request.form.get("pseudonym", "").strip()
            if not request.form.get("consent"):
                flash("Please tick the consent box to continue.")
            elif not db.valid_pseudonym(name):
                flash("Use 3-20 letters, numbers, - or _ (no real names, please).")
            else:
                db.ensure_learner(name)
                session["learner"] = name
                return redirect(url_for("dashboard"))
        return render_template("start.html")

    @app.route("/dashboard")
    def dashboard():
        lid = learner()
        m = mastery_of(lid)
        status = concept_status(onto, m)
        rec = recommend(onto, m, db.recent_misconceptions(lid), session.get("current"))
        attempts = db.attempts(lid)
        correct = sum(a["correct"] for a in attempts)
        streak = 0
        for a in reversed(attempts):
            if not a["correct"]:
                break
            streak += 1
        mis_counts: dict[str, int] = {}
        for a in attempts:
            for mid in json.loads(a["misconceptions"] or "[]"):
                mis_counts[mid] = mis_counts.get(mid, 0) + 1
        badges = []
        if correct >= 1:
            badges.append(("First correct answer", "star"))
        if streak >= 3:
            badges.append((f"{streak} in a row", "fire"))
        mastered = [c for c, s in status.items() if s == "mastered"]
        if mastered:
            badges.append((f"{len(mastered)} concept(s) mastered", "medal"))
        if any(m for m in mis_counts) and any(status[c] == "mastered" for c in status):
            badges.append(("Misconception buster", "shield"))
        return render_template(
            "dashboard.html", concepts=onto.concepts.values(), mastery=m, status=status, rec=rec,
            n_attempts=len(attempts), n_correct=correct, streak=streak, badges=badges,
            mis_counts=sorted(((onto.misconceptions[k], v) for k, v in mis_counts.items()), key=lambda x: -x[1]),
            onto=onto)

    @app.route("/concept/<cid>")
    def concept(cid):
        lid = learner()
        c = onto.concepts.get(cid) or abort(404)
        m = mastery_of(lid)
        return render_template(
            "concept.html", c=c, p=m[cid], status=concept_status(onto, m)[cid], onto=onto,
            example=onto.worked_example(cid), misconceptions=onto.concept_misconceptions(cid),
            dependents=onto.dependents(cid))

    @app.route("/practice/<cid>", methods=["GET"])
    def practice(cid):
        lid = learner()
        if cid not in onto.concepts:
            abort(404)
        m = mastery_of(lid)
        if concept_status(onto, m)[cid] == "locked":
            flash("That concept is locked until its prerequisites are mastered.")
            return redirect(url_for("concept", cid=cid))
        session["current"] = cid
        q = select_question(onto, cid, m[cid], db.correctly_answered(lid, cid), session.get("last_q"))
        session["last_q"] = q.id
        session["hints_used"] = 0
        return render_template("practice.html", q=q, c=onto.concepts[cid], p=m[cid], hints=[])

    @app.route("/hint/<qid>")
    def hint(qid):
        learner()
        q = onto.questions.get(qid) or abort(404)
        hints = onto.hints(q.concept)
        n = min(session.get("hints_used", 0) + 1, len(hints))
        session["hints_used"] = n
        return jsonify({"hints": hints[:n], "remaining": len(hints) - n})

    @app.route("/answer/<qid>", methods=["POST"])
    def answer(qid):
        lid = learner()
        q = onto.questions.get(qid) or abort(404)
        text = request.form.get("answer", "")[:40]
        result = check_answer(q, text)
        if not result.valid:
            flash(result.message)
            return render_template("practice.html", q=q, c=onto.concepts[q.concept],
                                   p=mastery_of(lid)[q.concept], hints=[])
        found = [] if result.correct else diagnose(q, text, onto.misconceptions)
        c = onto.concepts[q.concept]
        p_before = mastery_of(lid)[q.concept]
        # hints reduce the evidence of a correct answer: treat a heavily-hinted correct answer as a weaker signal
        hints_used = session.get("hints_used", 0)
        p_after = bkt_update(p_before, result.correct, c.bkt["p_transit"],
                             c.bkt["p_slip"], min(0.5, c.bkt["p_guess"] + 0.1 * hints_used))
        db.set_mastery(lid, q.concept, p_after)
        db.log_attempt(lid, q.id, q.concept, text, result.correct, [m.id for m in found], hints_used,
                       p_before, p_after)
        session["last_misconceptions"] = [m.id for m in found]
        m = mastery_of(lid)
        rec = recommend(onto, m, db.recent_misconceptions(lid), q.concept)
        return render_template("feedback.html", q=q, c=c, answer=text, result=result, found=found,
                               p_before=p_before, p_after=p_after, rec=rec, onto=onto,
                               mastered_now=p_before < MASTERY_THRESHOLD <= p_after,
                               hints=onto.hints(q.concept))

    @app.route("/ask/<qid>", methods=["POST"])
    def ask(qid):
        learner()
        q = onto.questions.get(qid) or abort(404)
        found = [onto.misconceptions[m] for m in session.get("last_misconceptions", []) if m in onto.misconceptions]
        return jsonify(llm_tutor.ask(onto, q, request.form.get("message", ""), found))

    @app.route("/ontology")
    def ontology():
        learner()
        defined = {k: onto.members(k) for k in
                   ("AdvancedConcept", "FoundationalConceptCandidate", "DiagnosticQuestion", "ChallengeQuestion")}
        return render_template("ontology.html", stats=onto.stats(), concepts=onto.concepts.values(),
                               defined=defined, onto=onto)

    @app.route("/my-data")
    def my_data():
        lid = learner()
        return Response(json.dumps(db.export(lid), indent=2), mimetype="application/json",
                        headers={"Content-Disposition": f"attachment; filename={lid}_data.json"})

    @app.route("/delete", methods=["POST"])
    def delete():
        lid = learner()
        db.delete(lid)
        session.clear()
        flash("Your data has been permanently deleted.")
        return redirect(url_for("start"))

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("start"))

    return app


if __name__ == "__main__":
    create_app().run(debug=False, port=int(os.environ.get("PORT", 5000)))
