"""Automated test suite for FractionTutor (pytest). Test IDs match the test table in the report."""
import pytest

from its.diagnosis import check_answer, diagnose, parse
from its.learner_model import MASTERY_THRESHOLD, bkt_update, concept_status, recommend, select_question
from its.ontology_service import get_ontology


@pytest.fixture(scope="session")
def onto():
    return get_ontology()


# ---------------------------------------------------------------- ontology (TO)
def test_TO1_ontology_loads_with_expected_content(onto):
    s = onto.stats()
    assert s["concepts"] == 8 and s["questions"] == 34 and s["misconceptions"] == 9
    assert s["inferred_triples"] > 0


def test_TO2_every_concept_has_three_or_more_questions_hints_and_example(onto):
    for cid in onto.concepts:
        assert len(onto.questions_for(cid)) >= 3
        assert onto.hints(cid)
        assert onto.worked_example(cid)


def test_TO3_transitive_prerequisites_inferred(onto):
    chain = onto.concepts["C_SubtractingUnlikeFractions"].all_prerequisites
    assert onto.concepts["C_SubtractingUnlikeFractions"].prerequisites == ["C_AddingUnlikeFractions"]
    assert {"C_FractionMeaning", "C_EquivalentFractions", "C_AddingLikeFractions"} <= set(chain)


def test_TO4_inverse_property_inferred(onto):
    assert "C_MixedNumbers" in onto.dependents("C_FractionMeaning")


def test_TO5_defined_classes_classified(onto):
    assert onto.members("AdvancedConcept") == ["C_MixedNumbers", "C_SubtractingUnlikeFractions"]
    assert "Q33" not in onto.members("DiagnosticQuestion")
    assert "Q01" in onto.members("DiagnosticQuestion")


def test_TO6_property_chain_inferred(onto):
    from its.ontology_service import FT
    req = {str(o).split("#")[1] for o in onto.graph.objects(FT.Q26, FT.requiresKnowledgeOf)}
    assert "C_FractionMeaning" in req


def test_TO7_prerequisite_graph_is_acyclic(onto):
    for cid, c in onto.concepts.items():
        assert cid not in c.all_prerequisites


def test_TO8_all_answers_parse_and_operands_valid(onto):
    for q in onto.questions.values():
        assert parse(q.answer) is not None, q.id
        assert check_answer(q, q.answer).correct, q.id


# ---------------------------------------------------------------- answer checking (TA)
@pytest.mark.parametrize("text,expected", [("3/4", (3, 4)), (" 2 1/3 ", (7, 3)), ("5", (5, 1)), ("6/8", (6, 8))])
def test_TA1_parser_valid(text, expected):
    p = parse(text)
    assert (p.num, p.den) == expected


@pytest.mark.parametrize("text", ["", "abc", "3/0", "1//2", "<script>"])
def test_TA2_parser_rejects_invalid(text):
    assert parse(text) is None


def test_TA3_equivalent_answer_accepted_for_any_form(onto):
    r = check_answer(onto.questions["Q20"], "4/8")
    assert r.correct and "simplifies" in r.message


def test_TA4_simplest_form_required(onto):
    assert not check_answer(onto.questions["Q12"], "9/12").correct
    assert check_answer(onto.questions["Q12"], "3/4").correct


def test_TA5_improper_form_required(onto):
    assert not check_answer(onto.questions["Q30"], "2 1/3").correct
    assert check_answer(onto.questions["Q30"], "7/3").correct


def test_TA6_mixed_number_accepted_for_mixed_addition(onto):
    assert check_answer(onto.questions["Q33"], "3 5/6").correct


# ---------------------------------------------------------------- diagnosis (TD)
@pytest.mark.parametrize("qid,wrong,expected", [
    ("Q01", "3/5", "M_PartPart"),
    ("Q05", "11/12", "M_AdditiveEquivalence"),
    ("Q05", "2/12", "M_NumeratorOnlyScaling"),
    ("Q12", "9/12", "M_IncompleteSimplification"),
    ("Q14", "1/5", "M_LargerDenominator"),
    ("Q22", "2/5", "M_AddAcross"),
    ("Q22", "2/6", "M_DenominatorOnlyConversion"),
    ("Q18", "3/10", "M_AddAcross"),
    ("Q26", "2/1", "M_SubtractAcross"),
    ("Q30", "3/3", "M_MixedWholeAdded"),
])
def test_TD1_misconceptions_detected(onto, qid, wrong, expected):
    q = onto.questions[qid]
    assert not check_answer(q, wrong).correct
    assert expected in [m.id for m in diagnose(q, wrong, onto.misconceptions)]


def test_TD2_no_false_diagnosis_for_random_error(onto):
    assert diagnose(onto.questions["Q22"], "7/9", onto.misconceptions) == []


def test_TD3_no_diagnosis_where_misconception_gives_right_answer(onto):
    # For Q17 (3/5 vs 5/8) the larger-denominator heuristic happens to give the right answer
    assert diagnose(onto.questions["Q17"], "3/5", onto.misconceptions) == []


# ---------------------------------------------------------------- learner model (TL)
def test_TL1_bkt_correct_increases_incorrect_decreases():
    assert bkt_update(0.5, True, 0.15, 0.1, 0.2) > 0.5
    assert bkt_update(0.5, False, 0.0, 0.1, 0.2) < 0.5


def test_TL2_three_correct_answers_reach_mastery_from_default_prior():
    p = 0.2
    for _ in range(3):
        p = bkt_update(p, True, 0.15, 0.10, 0.20)
    assert p >= MASTERY_THRESHOLD


def test_TL3_new_learner_starts_at_root_concept(onto):
    rec = recommend(onto, {}, [])
    assert rec.concept_id == "C_FractionMeaning" and rec.reasons


def test_TL4_locking_follows_prerequisites(onto):
    st = concept_status(onto, {"C_FractionMeaning": 0.99})
    assert st["C_FractionMeaning"] == "mastered"
    assert st["C_EquivalentFractions"] == "unlocked" and st["C_AddingLikeFractions"] == "unlocked"
    assert st["C_AddingUnlikeFractions"] == "locked"


def test_TL5_remediation_recommended_after_misconception(onto):
    m = {"C_FractionMeaning": 0.99, "C_EquivalentFractions": 0.99, "C_AddingLikeFractions": 0.6}
    rec = recommend(onto, m, ["M_AddAcross"])
    assert rec.kind == "remediate" and rec.concept_id == "C_AddingLikeFractions"


def test_TL6_adaptive_question_difficulty(onto):
    assert select_question(onto, "C_SimplifyingFractions", 0.1, set()).difficulty == 1
    assert select_question(onto, "C_SimplifyingFractions", 0.9, set()).difficulty == 3


def test_TL7_completion_when_all_mastered(onto):
    rec = recommend(onto, {c: 0.99 for c in onto.concepts}, [])
    assert rec.kind == "complete"


# ---------------------------------------------------------------- integration via the web UI (TI)
@pytest.fixture()
def client(tmp_path):
    from app import create_app
    from its.store import Store
    app = create_app(Store(tmp_path / "test.db"))
    app.config["TESTING"] = True
    return app.test_client()


def login(client, name="tester_1"):
    return client.post("/", data={"pseudonym": name, "consent": "1"}, follow_redirects=True)


def test_TI1_consent_and_pseudonym_validation(client):
    assert b"consent box" in client.post("/", data={"pseudonym": "abc"}).data
    assert b"no real names" in client.post("/", data={"pseudonym": "a b", "consent": "1"}).data
    assert b"Your learning dashboard" in login(client).data


def test_TI2_protected_pages_require_login(client):
    assert client.get("/dashboard").status_code == 302


def test_TI3_full_learning_loop(client):
    login(client)
    page = client.get("/practice/C_FractionMeaning").data
    assert b"What fraction" in page
    r = client.post("/answer/Q01", data={"answer": "3/5"}).data
    assert b"Part-part confusion" in r and b"How to fix it" in r
    r = client.post("/answer/Q01", data={"answer": "3/8"}).data
    assert b"Correct!" in r


def test_TI4_locked_concept_redirects(client):
    login(client)
    r = client.get("/practice/C_MixedNumbers", follow_redirects=True)
    assert b"locked" in r.data


def test_TI5_hints_are_graduated(client):
    login(client)
    client.get("/practice/C_SimplifyingFractions")
    h1 = client.get("/hint/Q09").get_json()
    h2 = client.get("/hint/Q09").get_json()
    assert len(h1["hints"]) == 1 and len(h2["hints"]) == 2


def test_TI6_tutor_falls_back_without_api_key(client, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    login(client)
    d = client.post("/ask/Q22", data={"message": "help"}).get_json()
    assert d["source"] == "ontology" and d["text"]


def test_TI7_invalid_input_handled(client):
    login(client)
    r = client.post("/answer/Q01", data={"answer": "<b>x</b>"}).data
    assert b"Please enter a fraction" in r and b"<b>x</b>" not in r


def test_TI8_data_export_and_erasure(client):
    login(client, "eraser")
    client.post("/answer/Q01", data={"answer": "3/8"})
    exported = client.get("/my-data").get_json()
    assert exported["learner"] == "eraser" and len(exported["attempts"]) == 1
    client.post("/delete")
    assert client.get("/dashboard").status_code == 302


def test_TI9_ontology_explorer(client):
    login(client)
    assert b"Classified by the reasoner" in client.get("/ontology").data
