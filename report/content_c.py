"""5. Conclusion, 6. References, Appendices."""


def build(r, ctx):
    r.h1("5. Conclusion")
    r.h2("5.1 Summary of the Solution and Achievement of Objectives")
    r.p("This project designed, built and evaluated **FractionTutor**, an ontology-driven Intelligent "
        "Tutoring System for eight fraction knowledge components at Key Stage 2/3. An OWL 2 ontology encodes "
        "the domain, including prerequisites, items, hints, worked examples, misconceptions and learner-model "
        "parameters, with restrictions, property characteristics, a property chain and defined classes. A Python "
        "web application retrieves all of its content from the reasoned ontology through SPARQL and adds a "
        "BKT learner model, a bug-library diagnoser, an explainable recommender and an optional grounded "
        "generative-AI tutor. Table %d summarises how each objective was met." % r.next_tab())
    r.table(["Objective", "Outcome", "Status"], [
        ["O1 Review 5+ systems", "Six systems critically reviewed and compared (Section 3)", "Met"],
        ["O2 Requirements", "15 functional and 8 non-functional requirements, MoSCoW-prioritised, incl. security and privacy", "Met"],
        ["O3 Ontology", "25 classes, 31 properties, 81 individuals; restrictions, defined classes, property chain; 2,011 inferred triples", "Met"],
        ["O4 Ontology-driven UI", "All tutoring content from SPARQL; no hard-coded content", "Met"],
        ["O5 Innovation", "Four features: diagnosis, explainable pathway, dashboard/gamification, grounded LLM tutor", "Exceeded"],
        ["O6 Verification", "49/49 tests pass; every learner action median < %d ms" % ctx["med_bound"], "Met"],
        ["O7 Evaluation", "Functional walkthrough, heuristic evaluation, comparison, strengths and limitations", "Met (user study proposed)"],
    ], widths_cm=[3.6, 10.2, 2.6], caption="Achievement of objectives")
    r.h2("5.2 Key Findings")
    r.bullets([
        "**Ontologies are practical as the live 'brain' of a tutor, not only as documentation.** With OWL 2 RL materialisation at start-up, reasoning costs under three seconds once, and every query afterwards takes milliseconds.",
        "**A misconception catalogue attached to concepts gives reusable diagnosis.** Ten documented error patterns were detected reliably by eight rules, with explicit guards against false positives. This cuts the per-problem authoring that limits example-tracing tutors.",
        "**Interpretability is a feature.** Because BKT parameters and prerequisites are explicit, each recommendation could be explained to the learner, which none of the reviewed commercial systems offers in this form.",
        "**Generative AI fits best as a subordinate layer.** Grounding, an output guardrail and a deterministic fallback let the tutor benefit from dialogue without depending on it.",
    ])
    r.h2("5.3 Reflection and Lessons Learnt")
    r.p("This reflection uses Rolfe's *What? So what? Now what?* framework.")
    r.p("**What?** The most significant technical challenges were environmental rather than algorithmic. The "
        "planned runtime reasoner (HermiT) requires Java, which was not available on the development machine. "
        "Risk R3 had anticipated this, and the contingency of moving to the OWL 2 RL profile with a pure-Python "
        "reasoner worked. It also improved portability (NFR8). The second challenge was a serialiser that "
        "silently dropped axioms (R4), which was caught only because a round-trip check had been made part of "
        "the Definition of Done.")
    r.p("**So what?** Three lessons follow. First, *choose the OWL profile deliberately*: expressivity has a "
        "cost, and the RL profile was enough for every inference the tutor needs, while full DL reasoning stays "
        "useful at design time. Second, *the Open World Assumption matters in practice*: a restriction such as "
        "'at least three questions per concept' documents intent but does not validate data, so closed-world "
        "checks belong in tests (or SHACL). Third, *test early and automatically*: the integration tests "
        "found a template defect within seconds, and the risk register turned two problems that could have "
        "derailed the project into routine changes. On the non-technical side, writing competency questions "
        "before modelling kept the ontology focused, and fixing the scope at Milestone M1 stopped the project "
        "from growing to include decimals and percentages, which would have diluted its depth.")
    r.p("**Now what?** In future projects I would set up the reasoner and toolchain in the first week (a "
        "'walking skeleton'), and plan the user study and ethics application in parallel with development rather "
        "than afterwards, because the lack of learner data is the main limit on the conclusions I can draw.")
    r.h2("5.4 Recommendations and Future Work")
    r.numbered([
        "**Classroom evaluation** (Section 4.11.5): a controlled pilot measuring learning gain, SUS usability and diagnosis precision. This is the highest priority.",
        "**Parameter learning:** fit BKT parameters per concept with expectation-maximisation from logs, and compare BKT with DKT or performance-factor models for accuracy versus interpretability.",
        "**Item templates in the ontology:** model question *templates* with operand constraints (e.g. denominators sharing a factor) so that unlimited, misconception-sensitive questions can be generated.",
        "**Step-level tutoring and visual representations:** add number-line and area-model interactions (Rau, Aleven and Rummel, 2015) and capture intermediate steps (e.g. common denominator) for finer diagnosis.",
        "**Teacher dashboard:** aggregate pseudonymous class data into a misconception heat-map, to support grouping and intervention.",
        "**SHACL validation and SWRL rules:** validate closed-world constraints and express some tutoring rules declaratively, moving more pedagogy from Python into the knowledge base.",
        "**Production hardening:** Docker deployment, HTTPS, accessibility audit with ARIA progress bars, and a formal DPIA with a partner school.",
    ])

    # ------------------------------------------------------------------ References
    r.h1("References")
    from references import REFS
    for ref in REFS:
        r.reference(ref)

    # ------------------------------------------------------------------ Appendices
    r.h1("Appendices")
    r.h2("Appendix A: Statement and Log of AI Use")
    r.p("Generative AI was used extensively in this project, and this statement records that use openly. "
        "**Claude (Anthropic), working as an agentic coding assistant in Claude Code**, generated the large "
        "majority of the artefact and the first draft of this report from the assessment brief. The author "
        "supplied the brief, chose the topic scope, directed the work, ran and inspected the outputs, and is "
        "responsible for the final submission. The table below logs each stage.")
    r.table(["Stage", "Tool", "What the AI produced", "Verification carried out"], [
        ["Brief analysis and planning", "Claude (Anthropic)", "Analysis of the brief, topic choice (fractions, KS2/3), project plan and Gantt chart", "Checked against the marking criteria"],
        ["Ontology", "Claude (Anthropic)", "build_ontology.py and fraction_tutor.owl (classes, properties, 81 individuals)", "Opened in Protégé 5.6.9; HermiT reported it consistent (Figures in 4.6.1); owlrl inferences cross-checked"],
        ["Application code and tests", "Claude (Anthropic)", "Flask UI, BKT learner model, diagnosis, store, LLM tutor, 49 pytest tests", "All 49 tests run and passed (Appendix D); walkthrough run in a browser and screenshotted"],
        ["Figures and evidence", "Claude (Anthropic)", "make_figures.py, performance measurements, browser and Protégé screenshots", "Generated from the running system, not mocked"],
        ["Report", "Claude (Anthropic)", "Draft text, tables and references for all sections", "Key references checked online (titles, volumes, pages, DOIs) and corrected where wrong"],
        ["In the product", "Anthropic Messages API (optional)", "Socratic hints for learners (Section 4.8.4)", "Answer-leak guardrail and ontology fallback; off by default"],
    ], widths_cm=[2.6, 2.8, 5.6, 5.4], font_size=8.5)

    r.h2("Appendix B: Source Code and Artefact Listing")
    r.p("All artefacts are in the submission folder `COM7032M_ITS/` (also suitable for a GitHub repository):")
    r.code("""COM7032M_ITS/
  app.py                      Flask application (routes, sessions)
  requirements.txt            rdflib, owlrl, flask, pytest, matplotlib
  ontology/
    fraction_tutor.owl        OWL 2 ontology (RDF/XML) - open in Protege
    build_ontology.py         reproducible source of the ontology
  its/
    ontology_service.py       parsing, OWL 2 RL reasoning, SPARQL accessors
    diagnosis.py              answer parsing/checking, misconception bug library
    learner_model.py          BKT, concept status, recommendation, item selection
    store.py                  pseudonymous SQLite store, export, erasure
    llm_tutor.py              grounded LLM tutor with guardrail and fallback
  templates/, static/         user interface
  tests/test_its.py           49 automated tests
  evidence/                   screenshots, figures, test log, performance data""")
    r.p("**Listing B1: Bayesian Knowledge Tracing update (its/learner_model.py)**", align_justify=False)
    r.code('''def bkt_update(p_known, correct, p_transit, p_slip, p_guess):
    if correct:
        num = p_known * (1 - p_slip)
        den = num + (1 - p_known) * p_guess
    else:
        num = p_known * p_slip
        den = num + (1 - p_known) * (1 - p_guess)
    posterior = num / den if den else p_known
    return posterior + (1 - posterior) * p_transit''')
    r.p("**Listing B2: Misconception diagnosis core (its/diagnosis.py)**", align_justify=False)
    r.code('''def diagnose(q, answer_text, misconceptions):
    ans = parse(answer_text); target = _p(q.answer).value; found = []
    for mid in q.misconceptions:                 # from ft:targetsMisconception
        m = misconceptions[mid]
        for num, den in PREDICTORS[m.rule](q):   # rule named by ft:detectionRule
            predicted = Fraction(num, den)
            if predicted == target:
                continue                         # misconception would not cause an error
            if (ans.num, ans.den) == (num, den):
                found.append(m); break
    return found''')
    r.p("**Listing B3: Loading and reasoning over the ontology (its/ontology_service.py)**", align_justify=False)
    r.code('''self.asserted = Graph(); self.asserted.parse(owl_path, format="xml")
self.graph = Graph(); [self.graph.add(t) for t in self.asserted]
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(self.graph)   # OWL 2 RL''')

    r.h2("Appendix C: Installation and User Guide")
    r.numbered([
        "Install Python 3.11 or later. In the project folder run `pip install -r requirements.txt`.",
        "(Optional) Regenerate the ontology: `python ontology/build_ontology.py`. To inspect or edit it, open `ontology/fraction_tutor.owl` in Protégé 5.6 and run HermiT (Reasoner > Start reasoner).",
        "Run the tests: `python -m pytest -v` (expected: 49 passed).",
        "Start the tutor: `python app.py` and open http://127.0.0.1:5000 in a browser.",
        "(Optional) Enable the generative-AI tutor by setting the environment variable `ANTHROPIC_API_KEY` (and optionally `ITS_LLM_MODEL`) before starting. Without it the tutor uses ontology hints.",
        "Using the tutor: enter a nickname, tick consent, then follow the recommendation on the dashboard. On a question, type answers such as `3/4` or `1 1/2`; use 'Show a hint' or ask the tutor; read the feedback and press 'Next question'. Use 'Download my data' or 'Delete' on the dashboard to exercise your data rights.",
    ])

    r.h2("Appendix D: Automated Test Results")
    r.p("Output of `python -m pytest -v` (49 passed):", align_justify=False)
    r.code(ctx["test_log"])

    r.h2("Appendix E: Evaluation Instrument (System Usability Scale)")
    r.p("Proposed for the learner pilot (Brooke, 1996). Responses on a 5-point scale from 'strongly "
        "disagree' (1) to 'strongly agree' (5); wording simplified for ages 10-13 and to be checked with a teacher.")
    r.numbered([
        "I would like to use FractionTutor often.",
        "FractionTutor was more complicated than it needed to be.",
        "FractionTutor was easy to use.",
        "I would need an adult to help me use FractionTutor.",
        "The different parts of FractionTutor (hints, feedback, dashboard) worked well together.",
        "Some things in FractionTutor did not make sense together.",
        "Most people my age would learn to use FractionTutor quickly.",
        "FractionTutor was awkward to use.",
        "I felt confident using FractionTutor.",
        "I needed to learn a lot of things before I could use FractionTutor.",
    ])
    r.p("Scoring: for odd items subtract 1 from the response; for even items subtract the response from 5; "
        "sum and multiply by 2.5 to give 0-100. A score above 68 is conventionally considered above average.")

    r.h2("Appendix F: Additional SPARQL Queries")
    r.p("**CQ2/CQ3: inferred prerequisite chain and dependants of a concept**", align_justify=False)
    r.code("""SELECT ?pre WHERE { ft:C_MixedNumbers ft:hasPrerequisite ?pre . }       # inferred (transitive)
SELECT ?dep WHERE { ft:C_FractionMeaning ft:isPrerequisiteOf ?dep . }  # inferred (inverse)""")
    r.p("**CQ5/CQ6: misconceptions a question can reveal, with diagnostic rule and remediation**", align_justify=False)
    r.code("""SELECT ?m ?label ?rule ?remediation WHERE {
  ft:Q22 ft:targetsMisconception ?m .
  ?m rdfs:label ?label ; ft:detectionRule ?rule ; ft:remediationText ?remediation . }""")
    r.p("**CQ7: ordered hints for a concept**", align_justify=False)
    r.code("""SELECT ?text ?n WHERE {
  ft:C_SimplifyingFractions ft:hasHint ?h . ?h ft:hintText ?text ; ft:hintOrder ?n .
} ORDER BY ?n""")
    r.p("**CQ8: individuals classified into defined classes by the reasoner**", align_justify=False)
    r.code("""SELECT ?q WHERE { ?q a ft:ChallengeQuestion . }      # Q04 Q08 Q13 Q17 Q21 Q25 Q29 Q33 Q34
SELECT ?c WHERE { ?c a ft:AdvancedConcept . }        # C_MixedNumbers, C_SubtractingUnlikeFractions""")
