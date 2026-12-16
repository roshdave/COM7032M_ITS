"""4. Development and Evaluation of the ITS."""


def build(r, ctx):
    F, S, perf, st = ctx["fig"], ctx["screens"], ctx["perf"], ctx["stats"]

    r.h1("4. Development and Evaluation of the Intelligent Tutoring System")
    r.p("This section follows the four marking components of the brief: **4a** description and "
        "requirements (4.1 to 4.5), **4b** ontology development (4.6), **4c** user interface, innovation and "
        "evaluation (4.7, 4.8 and 4.11), and **4d** integration and functionality (4.9 and 4.10). Section 4.12 "
        "covers legal, social, ethical and professional issues.")

    # ------------------------------------------------------------------ 4a
    r.h2("4.1 Domain Description and Target Users")
    r.p("The domain is the eight fraction knowledge components introduced in Section 1.2. The primary users "
        "are **learners aged 10 to 13** who are consolidating fractions. Many hold whole-number misconceptions "
        "and need short practice sessions with immediate, encouraging feedback. Secondary users are **teachers**, "
        "who need to see which misconceptions are present and to extend content without programming. A third "
        "group is **content authors and knowledge engineers**, who maintain the ontology in Protégé. "
        "Two personas guided the design. *Amira (11)* is confident with whole numbers but adds fractions 'across'; "
        "she needs her error named and explained. *Mr Shah* teaches Year 7 and wants the tool to free him to work "
        "with small groups, and he wants to understand why the system sends each pupil where it does.")
    r.h2("4.2 Knowledge Acquisition")
    r.p("Without access to learner data, knowledge was elicited from authoritative documents, following the "
        "first steps of Noy and McGuinness's (2001) ontology-development method: determine scope, consider reuse, "
        "enumerate terms, define classes and properties, then create instances. Sources were: the National "
        "Curriculum programmes of study for Years 4 to 6 (Department for Education, 2013) for scope and "
        "sequencing; the IES practice guide on fractions instruction (Siegler et al., 2010) for "
        "recommended representations and common difficulties; research on whole-number bias (Ni and Zhou, 2005) and "
        "procedural bugs (Brown and Burton, 1978) for the misconception catalogue; and worked-example research "
        "(Sweller and Cooper, 1985) for the design of examples. Existing ontologies were considered for reuse, "
        "but no openly available OWL ontology of fraction misconceptions was found, so a purpose-built ontology "
        "was created with a generic upper layer (`TutoringEntity`, `Concept`, `Question`, `Misconception`) that "
        "other mathematics topics could reuse.")
    r.p("The scope of the ontology was fixed by **competency questions**, which are questions the knowledge base "
        "must be able to answer (Noy and McGuinness, 2001). Each is implemented as a SPARQL query used by the "
        "application (Table %d)." % r.next_tab())
    r.table(["ID", "Competency question", "Answered by"], [
        ["CQ1", "What concepts exist, in what curriculum order and at what difficulty?", "Concept query (ontology service)"],
        ["CQ2", "Which concepts must be mastered before concept X, directly and indirectly?", "hasPrerequisite (transitive, inferred)"],
        ["CQ3", "Which concepts does X unlock?", "isPrerequisiteOf (inverse, inferred)"],
        ["CQ4", "Which questions assess X, and how difficult are they?", "assessesConcept, difficultyScore"],
        ["CQ5", "What misconceptions are common for X, and how are they remediated?", "hasCommonMisconception, remediationText"],
        ["CQ6", "Which misconceptions can a given question reveal, and by which diagnostic rule?", "targetsMisconception, detectionRule"],
        ["CQ7", "What hints (in order) and worked example support X?", "hasHint, hintOrder, hasWorkedExample"],
        ["CQ8", "Which items are 'challenge' or 'diagnostic' items, and which concepts are advanced?", "Defined classes classified by the reasoner"],
    ], widths_cm=[1.2, 9.6, 5.6], caption="Competency questions that define the ontology's scope")
    r.h2("4.3 Requirements")
    r.p("Requirements were derived from the personas, the literature gap (Section 3.6) and the brief. They "
        "were prioritised with MoSCoW. Table %d lists functional requirements with their implementation status; "
        "Table %d lists non-functional requirements." % (r.next_tab(), r.next_tab() + 1))
    r.table(["ID", "Functional requirement", "Priority", "Status / tests"], [
        ["FR1", "Load the OWL ontology and apply reasoning at start-up; all tutoring content comes from the ontology.", "Must", "Done / TO1-TO8"],
        ["FR2", "Learner starts with a pseudonym and explicit consent; no real names collected.", "Must", "Done / TI1"],
        ["FR3", "Present concept explanations and worked examples.", "Must", "Done / TI9, manual"],
        ["FR4", "Select practice questions adapted to estimated mastery, avoiding repeats.", "Must", "Done / TL6"],
        ["FR5", "Check answers in different forms (exact, simplest, improper, any equivalent) with input validation.", "Must", "Done / TA1-TA6, TI7"],
        ["FR6", "Diagnose misconceptions from wrong answers and show remediation.", "Must", "Done / TD1-TD3, TI3"],
        ["FR7", "Update a per-concept mastery estimate (BKT) after each answer.", "Must", "Done / TL1-TL2"],
        ["FR8", "Lock concepts until prerequisites are mastered (inferred chain).", "Must", "Done / TL4, TI4"],
        ["FR9", "Recommend the next activity and explain why.", "Should", "Done / TL3, TL5, TL7"],
        ["FR10", "Provide graduated hints on request.", "Should", "Done / TI5"],
        ["FR11", "Progress dashboard: mastery, accuracy, streak, badges, misconception history.", "Should", "Done / TI1, manual"],
        ["FR12", "Optional Generative-AI tutor grounded in the ontology, with offline fallback.", "Could", "Done / TI6"],
        ["FR13", "Learner can download (access) and delete (erase) their data.", "Should", "Done / TI8"],
        ["FR14", "Ontology explorer showing statistics, inferred prerequisites and classifications.", "Could", "Done / TI9"],
        ["FR15", "Teacher dashboard aggregating a class; drag-and-drop visual representations.", "Won't (this release)", "Future work"],
    ], widths_cm=[1.2, 9.4, 2.4, 3.4], caption="Functional requirements (MoSCoW) and status", font_size=8.5)
    r.table(["ID", "Non-functional requirement", "Measure / target", "Result"], [
        ["NFR1 Performance", "Interactive actions feel instantaneous.", "Median server time < 200 ms", "Met: max median %.1f ms for learner actions (Table %d)" % (max(v["median_ms"] for k, v in perf.items() if isinstance(v, dict) and k != "Ontology explorer"), r.next_tab() + 7)],
        ["NFR2 Usability", "Simple for 10-13-year-olds.", "No major issues in heuristic evaluation", "Met (Section 4.11.2)"],
        ["NFR3 Accessibility", "Follows WCAG 2.1 principles.", "Labels, contrast, keyboard use, no colour-only meaning", "Largely met (Section 4.11.2)"],
        ["NFR4 Security", "Resistant to common web attacks.", "OWASP Top 10 controls (Table %d)" % (r.next_tab() + 2), "Met for prototype scope"],
        ["NFR5 Privacy", "UK GDPR and ICO Children's Code.", "Pseudonymous, minimised, erasable data", "Met (Section 4.12)"],
        ["NFR6 Maintainability", "Content changes need no code changes.", "Zero tutoring text in Python code", "Met: all text in OWL"],
        ["NFR7 Reliability", "Works offline; LLM failure is harmless.", "Fallback path tested", "Met (TI6)"],
        ["NFR8 Portability", "Runs on Windows, macOS and Linux.", "Pure-Python dependencies", "Met (no Java at runtime)"],
    ], widths_cm=[2.9, 4.6, 4.4, 4.5], caption="Non-functional requirements", font_size=8.5)
    r.h2("4.4 System Architecture")
    r.p("Figure %d shows the architecture, which maps one-to-one onto the four ITS models. The **domain model** "
        "is the ontology plus an `OntologyService` that parses it with rdflib, materialises OWL 2 RL "
        "inferences with owlrl and exposes SPARQL-backed accessors. The **student model** (BKT) and attempt "
        "history are kept in SQLite. This is a deliberate decision not to store learner data as ontology "
        "individuals, for reasons of privacy, write performance and keeping the open-world domain knowledge "
        "separate from closed-world learner records. The **tutoring model** contains the diagnosis, recommendation and "
        "item-selection logic. The **interface** is a Flask web application. Table %d lists the technology stack."
        % (r.next_fig(), r.next_tab()))
    r.figure(F / "fig_architecture.png", "FractionTutor architecture mapped to the four classic ITS components")
    r.table(["Layer", "Technology", "Justification"], [
        ["Ontology authoring", "Protégé 5.6 + HermiT", "De facto standard OWL editor (Musen, 2015); DL reasoner for consistency and classification."],
        ["Ontology access", "rdflib 7 (SPARQL 1.1)", "Mature Python RDF library; W3C SPARQL (Harris and Seaborne, 2013)."],
        ["Runtime reasoning", "owlrl (OWL 2 RL)", "Pure Python, so no Java is needed; covers transitivity, inverses, property chains and hasValue/someValuesFrom classification."],
        ["Web interface", "Flask 3, Jinja2, HTML/CSS/JS", "Lightweight; auto-escaping templates; runs anywhere."],
        ["Learner data", "SQLite", "Zero-configuration, file-based, parameterised queries."],
        ["Generative AI (optional)", "LLM via HTTPS API", "Socratic hints grounded in ontology context; configurable model."],
        ["Testing", "pytest", "Unit + integration tests with Flask's test client."],
    ], widths_cm=[3.4, 3.8, 9.2], caption="Technology stack")
    r.h2("4.5 Deployment, Security and Best Practice")
    r.p("The prototype runs as a local web server (`python app.py`). For a school deployment, the same code "
        "would be served by a production WSGI server (e.g. Waitress or Gunicorn) behind an HTTPS reverse proxy, "
        "packaged as a Docker image, with secrets supplied through environment variables and the SQLite file on "
        "an encrypted, backed-up volume. Because the ontology is loaded read-only and reasoning happens once at "
        "start-up (about %.1f s), the application scales horizontally: each instance holds its own inferred graph. "
        "Table %d maps implemented security controls to the OWASP Top 10 (OWASP Foundation, 2021)." % (perf["ontology_load_and_reasoning_s"], r.next_tab()))
    r.table(["OWASP risk", "Control implemented in FractionTutor"], [
        ["A01 Broken access control", "Every learner route requires a session; learners can only reach their own data; data export and erasure use the session identity, never a URL parameter."],
        ["A02 Cryptographic failures", "Session cookies are signed with a secret key from the environment (random by default); no passwords are stored because none are collected; HTTPS is required in deployment."],
        ["A03 Injection", "SQL uses parameterised queries; SPARQL queries take concept IDs only from the ontology; Jinja2 auto-escaping prevents XSS (verified by test TI7)."],
        ["A04 Insecure design", "Threat-modelled data flows; data minimisation; LLM output passes an answer-leak guardrail; system works without the LLM."],
        ["A05 Security misconfiguration", "Debug mode off; HttpOnly and SameSite=Lax cookies; API keys only in server environment variables."],
        ["A07 Identification failures", "Pseudonym format validated (3-20 safe characters); no account recovery data held."],
        ["A09 Logging and monitoring", "Attempt log for learning analytics; free-text answers truncated to 40 characters to prevent log abuse."],
    ], widths_cm=[4.2, 12.2], caption="Security controls mapped to the OWASP Top 10", font_size=8.5)

    # ------------------------------------------------------------------ 4b
    r.h2("4.6 Ontology Design (Protégé / OWL 2)")
    r.h3("4.6.1 Overview and class hierarchy")
    r.p("The ontology (`fraction_tutor.owl`, namespace `http://www.semanticweb.org/com7032m/fraction-tutor#`) "
        "contains **%d classes, %d object properties, %d data properties and %d named individuals** (%d asserted "
        "triples). Figure %d shows the class hierarchy. Under a single root `TutoringEntity`, the six top-level "
        "classes (`Concept`, `Question`, `Misconception`, `PedagogicalResource`, `DifficultyLevel`, `Learner`) are "
        "declared **pairwise disjoint**, as are the seven question types and the four concept categories. This "
        "means modelling errors such as typing an individual as both a hint and a question are caught by the "
        "reasoner. Four **defined classes** (orange) have necessary *and* sufficient conditions, so the reasoner "
        "places individuals in them automatically rather than an author asserting membership by hand."
        % (st["classes"], st["object_properties"], st["data_properties"], st["individuals"], st["asserted_triples"], r.next_fig()))
    r.figure(F / "fig_class_hierarchy.png", "Ontology class hierarchy (question subclasses are named <Type>Question in the ontology)", width_cm=14.5)
    P = F.parent / "protege"
    r.p("The ontology was opened in **Protégé 5.6.9** and classified with the bundled **HermiT 1.4.3** reasoner. "
        "HermiT reported the ontology **consistent** (no unsatisfiable classes; `owl:Nothing` has no named "
        "subclasses) and its inferences agree with those computed at run time by owlrl. Figure %d shows the "
        "inferred hierarchy: `AdvancedConcept` is a defined class (equivalent to `Concept and (hasDifficultyLevel "
        "value Advanced)`), and HermiT places the two Advanced concepts in it automatically (yellow rows are "
        "inferred, not asserted)." % r.next_fig())
    r.figure(P / "p1_inferred_class_hierarchy.jpg", "Protégé 5.6.9 after running HermiT: inferred class hierarchy and the defined class AdvancedConcept with its inferred instances", width_cm=15.5)
    r.p("Figure %d shows the individual *Adding fractions with different denominators*. HermiT infers its "
        "membership of `FoundationalConceptCandidate`, the transitive prerequisite *Understanding fractions* "
        "(only the direct prerequisites were asserted), and the inverse `isAssessedBy` / `isPrerequisiteOf` "
        "assertions. Figure %d shows a DL query for the defined class `DiagnosticQuestion`: 33 of the 34 "
        "questions are classified as diagnostic, because Q33 targets no misconception."
        % (r.next_fig(), r.next_fig() + 1))
    r.figure(P / "p2_inferred_individual.jpg", "HermiT inferences for one concept individual: inferred type, transitive prerequisite and inverse properties (highlighted)", width_cm=15.5)
    r.figure(P / "p3_dl_query.jpg", "DL query in Protégé: HermiT retrieves 33 instances of the defined class DiagnosticQuestion", width_cm=15.5)
    r.h3("4.6.2 Object and data properties")
    r.p("Object properties model the pedagogical relationships (Table %d). Property **characteristics** carry "
        "real meaning: `hasPrerequisite` is *transitive*, so asserting only direct prerequisites (9 assertions) "
        "is enough for the reasoner to infer the full chains. `isPrerequisiteOf` and `isAssessedBy` are declared "
        "as *inverses*, so they never have to be maintained by hand. `requiresKnowledgeOf` is defined by a "
        "**property chain** `assessesConcept o hasPrerequisite`, so every question automatically knows all the "
        "background concepts it relies on." % r.next_tab())
    r.table(["Object property", "Domain -> Range", "Characteristics / axioms", "Purpose"], [
        ["hasPrerequisite", "Concept -> Concept", "Transitive", "Learning-order dependencies"],
        ["isPrerequisiteOf", "Concept -> Concept", "Inverse of hasPrerequisite; transitive", "What a concept unlocks"],
        ["assessesConcept", "Question -> Concept", "Exactly 1 per question (restriction)", "Evidence for the student model"],
        ["isAssessedBy", "Concept -> Question", "Inverse of assessesConcept", "Item bank per concept"],
        ["hasDifficultyLevel", "TutoringEntity -> DifficultyLevel", "Functional", "Beginner, Intermediate or Advanced"],
        ["targetsMisconception", "Question -> Misconception", "Universal restriction on Question", "Which errors an item can reveal"],
        ["hasCommonMisconception", "Concept -> Misconception", "Inverse: isMisconceptionOf", "Misconception catalogue per concept"],
        ["hasHint / hasWorkedExample", "Concept -> Hint / WorkedExample", "Existential restriction (some Hint)", "Scaffolding resources"],
        ["requiresKnowledgeOf", "Question -> Concept", "Property chain: assessesConcept o hasPrerequisite", "Inferred background knowledge"],
    ], widths_cm=[3.6, 3.7, 4.6, 4.5], caption="Object properties", font_size=8.5)
    r.p("Twenty **data properties** with XSD ranges hold content and parameters, for example `definitionText`, "
        "`questionText`, `correctAnswer`, `answerForm` (exact, simplest, improper or any), `difficultyScore`, "
        "`hintText` and `hintOrder`, `remediationText` and `detectionRule`. Unusually, the four **BKT "
        "parameters** (`bktPInit`, `bktPTransit`, `bktPSlip`, `bktPGuess`) are stored as functional data "
        "properties of each concept. A knowledge engineer can therefore recalibrate the learner model, for "
        "example raising the guess rate for comparison questions where a learner has a 50% chance of picking "
        "correctly, without changing any code.")
    r.h3("4.6.3 Restrictions and defined classes")
    r.p("Table %d lists the main class axioms in Manchester syntax, as they appear in Protégé." % r.next_tab())
    r.table(["Class", "Axiom (Manchester syntax)", "Type"], [
        ["Question", "SubClassOf: assessesConcept exactly 1 Concept", "Qualified cardinality"],
        ["Question", "SubClassOf: hasDifficultyLevel exactly 1 DifficultyLevel", "Qualified cardinality"],
        ["Question", "SubClassOf: targetsMisconception only Misconception", "Universal"],
        ["Concept", "SubClassOf: hasPrerequisite only Concept", "Universal"],
        ["FractionConcept", "SubClassOf: hasHint some Hint", "Existential"],
        ["FractionConcept", "SubClassOf: isAssessedBy min 3 Question", "Qualified min cardinality"],
        ["Misconception", "SubClassOf: isMisconceptionOf some Concept", "Existential"],
        ["DifficultyLevel", "EquivalentTo: {Beginner, Intermediate, Advanced}", "Enumeration (oneOf)"],
        ["AdvancedConcept", "EquivalentTo: Concept and (hasDifficultyLevel value Advanced)", "Defined (hasValue)"],
        ["FoundationalConceptCandidate", "EquivalentTo: Concept and (isPrerequisiteOf some Concept)", "Defined (existential)"],
        ["DiagnosticQuestion", "EquivalentTo: Question and (targetsMisconception some Misconception)", "Defined (existential)"],
        ["ChallengeQuestion", "EquivalentTo: Question and (hasDifficultyLevel value Advanced)", "Defined (hasValue)"],
    ], widths_cm=[3.8, 9.3, 3.3], caption="Key class axioms and restrictions", font_size=8.5)
    r.h3("4.6.4 Individuals (ABox) and the prerequisite structure")
    r.p("The ABox contains 8 concept individuals (typed by category), 34 questions (4 to 5 per concept across "
        "three difficulty levels), 9 misconceptions, 19 ordered hints, 8 worked examples and 3 difficulty levels. "
        "Each misconception has a description written for learners, remediation text and the identifier of its "
        "diagnostic rule. Figure %d shows the asserted prerequisite graph, which is a directed acyclic graph "
        "(checked by test TO7)." % r.next_fig())
    r.figure(F / "fig_prerequisites.png", "Asserted prerequisite structure of the eight knowledge components")
    r.h3("4.6.5 Reasoning results")
    r.p("At start-up the OWL 2 RL reasoner adds **%d inferred triples** to the %d asserted ones in about %.1f s. "
        "Inferences that the tutor actually uses include: (i) full prerequisite chains, for example *Mixed "
        "numbers* depends on five concepts although only two are asserted; (ii) the inverse `isPrerequisiteOf` "
        "links that drive 'what this unlocks'; (iii) `requiresKnowledgeOf` triples from the property chain; and "
        "(iv) classification into defined classes. The reasoner classified *Subtracting unlike fractions* and "
        "*Mixed numbers* as `AdvancedConcept`, five concepts as `FoundationalConceptCandidate`, 33 of the 34 "
        "questions as `DiagnosticQuestion` (Q33 targets no misconception) and nine as `ChallengeQuestion`. "
        "None of these were asserted by hand."
        % (st["inferred_triples"], st["asserted_triples"], perf["ontology_load_and_reasoning_s"]))
    r.p("A representative SPARQL query used by the tutor (CQ1, retrieving concepts with their BKT "
        "parameters) is shown below. Further queries are listed in Appendix F.")
    r.code("""SELECT ?c ?label ?order ?level ?pi ?pt ?ps ?pg WHERE {
  ?c a ft:FractionConcept ; rdfs:label ?label ; ft:curriculumOrder ?order ;
     ft:hasDifficultyLevel ?level ;
     ft:bktPInit ?pi ; ft:bktPTransit ?pt ; ft:bktPSlip ?ps ; ft:bktPGuess ?pg .
} ORDER BY ?order""")

    # ------------------------------------------------------------------ 4c
    r.h2("4.7 Implementation of the User Interface and Tutoring Logic")
    r.p("The application is about 950 lines of Python, HTML and CSS (excluding the ontology builder and tests), split into small, single-purpose modules "
        "(Table %d). Each ITS model is in its own module, so each can be tested and replaced on its own."
        % r.next_tab())
    r.table(["Module", "ITS role", "Responsibility"], [
        ["ontology/build_ontology.py", "Domain (authoring)", "Reproducible source of the OWL file; regenerates fraction_tutor.owl"],
        ["its/ontology_service.py", "Domain model", "Parse OWL, OWL 2 RL closure, SPARQL accessors, statistics"],
        ["its/diagnosis.py", "Tutoring model", "Parse answers (fractions, mixed numbers), check answer forms, bug-library diagnosis"],
        ["its/learner_model.py", "Student and tutoring model", "BKT update, concept status, explainable recommendation, adaptive item selection"],
        ["its/store.py", "Student model persistence", "Pseudonymous SQLite store, data export and erasure"],
        ["its/llm_tutor.py", "Interface (dialogue)", "Grounded prompt construction, LLM call, guardrail, fallback"],
        ["app.py + templates/", "Interface", "Routes, sessions, pages: start, dashboard, concept, practice, feedback, explorer"],
        ["tests/test_its.py", "Quality assurance", "49 unit and integration tests"],
    ], widths_cm=[4.4, 3.6, 8.4], caption="Module structure", font_size=8.5)
    r.p("**Answer checking.** Answers are parsed into a numerator and denominator *without reducing them*, so "
        "the system can tell 9/12 from 3/4. The ontology's `answerForm` sets the rule: *exact* (e.g. completing "
        "2/3 = ?/12 requires 8/12), *simplest* (lowest terms), *improper* (no mixed number) or *any* "
        "(any equivalent value, with a tip if it could be simplified).")
    r.p("**Learner model.** After each answer, BKT computes the posterior probability that the learner knows "
        "the concept and then applies the learning transition (Corbett and Anderson, 1994):")
    r.code("""P(L|correct)   = P(L)(1-S) / [ P(L)(1-S) + (1-P(L))G ]
P(L|incorrect) = P(L)S     / [ P(L)S     + (1-P(L))(1-G) ]
P(L)next       = P(L|obs) + (1 - P(L|obs)) T""")
    r.p("Here L is mastery, S slip, G guess and T transit. A concept counts as mastered at P(L) >= 0.95. "
        "As a novel extension, each hint used raises the effective guess parameter by 0.1 (capped at 0.5), so a "
        "correct answer given after heavy scaffolding counts as weaker evidence of mastery. This follows the "
        "reasoning behind help-adjusted knowledge tracing.")
    r.p("**Tutoring policy.** The recommender applies three explainable rules in priority order: (1) "
        "**remediate**: if a misconception was diagnosed in the last three attempts and its home concept "
        "(via `hasCommonMisconception`) is unlocked but not mastered, go there; (2) **continue**: keep practising "
        "the current concept until it is mastered; (3) **next**: otherwise choose the earliest unlocked concept in "
        "curriculum order, where 'unlocked' means every concept in the *inferred* prerequisite chain is mastered, "
        "which is the 'outer fringe' of Knowledge Space Theory. Item selection maps mastery to a target "
        "difficulty (P < 0.5 gives level 1, P < 0.8 gives level 2, otherwise level 3) and picks the closest "
        "unanswered item, never repeating the previous question.")
    r.p("Figures %d to %d show the main screens of the running system, captured during a scripted walkthrough "
        "by a test learner ('blue_fox')." % (r.next_fig(), r.next_fig() + 3))
    r.figure(S / "02_dashboard_new.jpg", "Dashboard for a new learner: explained recommendation and learning pathway with locked concepts", width_cm=14)
    r.figure(S / "08_concept.jpg", "Concept page: definition, worked example, misconceptions and the inferred prerequisite chain, all retrieved from the ontology", width_cm=14)
    r.figure(S / "03_practice_hints.jpg", "Practice page with graduated hints and the tutor chat (offline fallback answer shown)", width_cm=14)
    r.figure(S / "05_feedback_mastered.jpg", "Correct answer: BKT update to 99% mastery, badge, and an explained recommendation to move on", width_cm=14)

    r.h2("4.8 Innovative Features")
    r.p("The brief requires at least one innovative feature. Four were implemented, each addressing a "
        "limitation found in the literature review.")
    r.h3("4.8.1 Misconception-driven diagnostic feedback (bug library)")
    r.p("Each misconception in the ontology names a `detectionRule` (e.g. ADD_ACROSS, LARGER_DENOM, "
        "MIXED_WHOLE_ADD). For a wrong answer, the diagnoser runs the rules for every misconception the "
        "question `targetsMisconception`. Each rule predicts the answer a learner holding that misconception "
        "would give. If the learner's answer matches, and the prediction differs from the correct answer, the "
        "misconception is diagnosed, and its learner-friendly description and remediation are retrieved from "
        "the ontology (Figure %d). Two safeguards prevent false diagnoses: a rule is ignored when the faulty "
        "procedure happens to give the right answer (e.g. comparing 3/5 and 5/8, where the larger denominator is "
        "also the larger fraction, test TD3), and random errors produce no diagnosis (TD2). Unlike ASSISTments "
        "or the Fractions Tutor, the misconception knowledge is defined once per concept and reused by every "
        "question, so new questions get diagnosis without extra authoring." % r.next_fig())
    r.figure(S / "04_feedback_misconception.jpg", "Diagnosis of the part-part misconception (3/5 instead of 3/8) with remediation and a remediation-first recommendation", width_cm=14)
    r.h3("4.8.2 Explainable adaptive learning pathway")
    r.p("Every recommendation has a 'Why this recommendation?' panel generated from the rule that fired and "
        "the ontology facts it used, for example: *'You recently showed the misconception Adding across. The "
        "ontology links this misconception to Adding fractions with the same denominator (hasCommonMisconception), "
        "and your mastery there is 66%%.'* This puts Conati et al.'s (2021) findings on explainable ITS into "
        "practice, and gives teachers such as Mr Shah an audit trail that DKT-style or proprietary systems "
        "cannot (Figure %d)." % r.next_fig())
    r.figure(S / "06_dashboard_progress.jpg", "Dashboard after 11 attempts: remediation recommendation with explanation, progress statistics, badges and misconception history", width_cm=14)
    r.h3("4.8.3 Progress dashboard with light gamification")
    r.p("The dashboard visualises per-concept mastery bars and locked/unlocked/mastered status, and shows "
        "accuracy, the current streak and badges (first correct answer, streaks of three or more, concepts "
        "mastered, 'misconception buster'). Gamification elements were kept deliberately light and tied to "
        "*learning* rather than speed, using game design elements in a non-game context (Deterding et al., 2011) "
        "while avoiding leaderboards that could demotivate weaker learners.")
    r.h3("4.8.4 Grounded Generative-AI Socratic tutor")
    r.p("Learners can type a question to the tutor. If an LLM API key is configured, the system builds a "
        "**retrieval-augmented prompt** from the ontology (concept definition, worked example, hints, the "
        "current question and any diagnosed misconception) and instructs the model to reply in at most three "
        "sentences, ask a guiding question and *never give the final answer*. A server-side **guardrail** checks "
        "whether the reply contains the correct answer and, if so, replaces it with the ontology's first hint. "
        "If no key is set, or the API fails or times out, the ontology hint is returned instead (test TI6). The "
        "generative component therefore adds flexible dialogue while the symbolic model remains the source of "
        "truth, which is the design principle recommended by UK and UNESCO guidance (Department for Education, "
        "2023; UNESCO, 2023). This answers the hallucination and answer-giving risks identified for LLM tutors "
        "in Section 3.3.6.")

    # ------------------------------------------------------------------ 4d
    r.h2("4.9 Ontology-Interface Integration and Functionality")
    r.p("The interface contains no hard-coded tutoring content. Table %d traces each UI element to its ontology "
        "source. Submitting an answer runs this sequence: the Flask route reads the `Question` object (built from "
        "SPARQL results) -> `check_answer` applies its `answerForm` -> `diagnose` runs the rules named by its "
        "`targetsMisconception` links -> BKT updates with the concept's ontology parameters -> the "
        "recommender walks the inferred prerequisite graph -> the template renders remediation text and "
        "explanations from the ontology." % r.next_tab())
    r.table(["UI element", "Ontology source"], [
        ["Learning pathway (order, levels, 'needs')", "curriculumOrder, hasDifficultyLevel, hasPrerequisite (asserted)"],
        ["Lock / unlock status", "hasPrerequisite (inferred transitive closure)"],
        ["Concept page text and worked example", "definitionText, hasWorkedExample/exampleText"],
        ["'Builds on' and 'Unlocks'", "Inferred hasPrerequisite and isPrerequisiteOf"],
        ["Question, answer rules and difficulty", "questionText, operandA/B, correctAnswer, answerForm, difficultyScore"],
        ["Hints (graduated)", "hasHint, hintText, hintOrder"],
        ["Misconception diagnosis and remediation", "targetsMisconception, detectionRule, misconceptionDescription, remediationText"],
        ["Mastery model parameters", "bktPInit, bktPTransit, bktPSlip, bktPGuess"],
        ["LLM prompt context", "All of the above for the current concept and question"],
        ["Ontology explorer", "Statistics, inferred chains, defined-class membership"],
    ], widths_cm=[6.4, 10], caption="Traceability of interface elements to ontology content", font_size=8.5)
    r.figure(S / "09_ontology_explorer.jpg", "Ontology explorer page showing knowledge-base statistics and asserted versus inferred prerequisites", width_cm=14)
    r.p("**Responsiveness.** Each route was timed 30 times with Flask's test client (Table %d). Every learner "
        "action had a median below %d ms, so integration with the ontology adds no noticeable delay: reasoning "
        "is paid once at start-up and all queries then run on the in-memory graph. The ontology explorer is "
        "slower (median %.0f ms) because it runs counting queries over the whole inferred graph. That is "
        "acceptable for an occasional page and could be cached." % (r.next_tab(), ctx["med_bound"], perf["Ontology explorer"]["median_ms"]))
    rows = [[k, f'{v["median_ms"]:.1f}', f'{v["p95_ms"]:.1f}'] for k, v in perf.items() if isinstance(v, dict)]
    r.table(["Action (route)", "Median (ms)", "95th percentile (ms)"], rows, widths_cm=[8.4, 4, 4],
            caption="Measured server response times (30 requests each; ontology load and reasoning at start-up: %.2f s)" % perf["ontology_load_and_reasoning_s"])

    # ------------------------------------------------------------------ testing
    r.h2("4.10 Testing")
    r.p("Testing followed a layered strategy. **Unit tests** cover the ontology (structure and inferences), "
        "the answer parser and checker, each misconception rule, and the BKT and recommendation logic. "
        "**Integration tests** drive the whole application through Flask's test client, from consent to "
        "practice, diagnosis, hints, the LLM fallback, data export and erasure. **System testing** was carried "
        "out manually in a browser (Figures %d to %d). All tests run automatically with `pytest`. The result: "
        "**49 tests, 49 passed, 0 failed** (Appendix D). Table %d summarises coverage, and Table %d shows "
        "representative cases." % (5, 11, r.next_tab(), r.next_tab() + 1))
    r.table(["Group", "IDs", "No. of tests", "What is verified", "Result"], [
        ["Ontology", "TO1-TO8", "8", "Content counts; every concept has 3+ questions, hints and an example; transitive, inverse and chain inferences; defined-class classification; acyclic prerequisites; all answers valid", "8/8 pass"],
        ["Answer checking", "TA1-TA6", "13", "Fractions, mixed numbers and integers parsed; invalid input rejected (incl. zero denominators, HTML); each answerForm enforced", "13/13 pass"],
        ["Diagnosis", "TD1-TD3", "12", "All 8 rule types detect their misconception (10 cases); no false positives for random errors or coincidentally correct rules", "12/12 pass"],
        ["Learner model", "TL1-TL7", "7", "BKT direction and mastery after 3 correct; root-concept start; locking; remediation priority; adaptive difficulty; completion", "7/7 pass"],
        ["Integration", "TI1-TI9", "9", "Consent and pseudonym validation; access control; full learning loop; locked redirect; graduated hints; LLM fallback; XSS-safe invalid input; export/erasure; explorer", "9/9 pass"],
        ["**Total**", "", "**49**", "", "**49/49**"],
    ], widths_cm=[2.4, 2, 1.7, 8.2, 2.1], caption="Test summary and requirement coverage", font_size=8.5)
    r.table(["ID", "Input / action", "Expected result", "Actual"], [
        ["TD1", "Q22 '1/2 + 1/3', answer 2/5", "Incorrect; 'Adding across' diagnosed", "Pass"],
        ["TD1", "Q22, answer 2/6", "'Converting the denominator only' diagnosed", "Pass"],
        ["TD1", "Q30 '2 1/3 as improper', answer 3/3", "'Whole number added to numerator' diagnosed", "Pass"],
        ["TD2", "Q22, answer 7/9 (random)", "Incorrect, no misconception claimed", "Pass"],
        ["TD3", "Q17 '3/5 or 5/8', answer 3/5", "Incorrect; 'larger denominator' NOT diagnosed (rule would give the right answer)", "Pass"],
        ["TA4", "Q12 'simplify 18/24', answer 9/12", "Marked incorrect (not lowest terms)", "Pass"],
        ["TL2", "Three correct answers from P(L0) = 0.2", "P(L) >= 0.95 (mastered)", "Pass (0.977)"],
        ["TL5", "Mastery 0.6 on 'adding like', recent ADD_ACROSS", "Recommendation kind = remediate", "Pass"],
        ["TI4", "Open practice for 'Mixed numbers' as a new learner", "Redirect with 'locked' message", "Pass"],
        ["TI7", "Answer '<b>x</b>'", "Validation message; markup not rendered", "Pass"],
        ["TI8", "Download data, then delete", "JSON with 1 attempt; session cleared; data removed", "Pass"],
    ], widths_cm=[1.2, 5.4, 7.4, 2.4], caption="Selected test cases", font_size=8.5)
    r.p("**Defects found and fixed.** Testing surfaced real defects during development, which shows the "
        "value of the test-first quality process. (1) The rdflib 'pretty' RDF/XML serialiser silently dropped "
        "assertions on blank-node lists (affecting `AllDisjointClasses` members and the property chain). A "
        "round-trip check (parse the saved file and compare triple counts) caught this, and switching to the "
        "standard serialiser fixed it, with 1,151 triples written and 1,151 re-read. (2) The first version of the "
        "dashboard used a Jinja filter that does not exist. Eight integration tests failed immediately, and a "
        "custom `labels` filter fixed the problem before any manual testing.")

    # ------------------------------------------------------------------ evaluation
    r.h2("4.11 Evaluation")
    r.h3("4.11.1 Functionality")
    r.p("All eight 'Must' requirements, all five 'Should' requirements and both 'Could' requirements were "
        "implemented and verified (Table 10). The system was also evaluated through a scripted walkthrough as a "
        "learner who makes three typical errors. Figure %d plots the BKT estimates. Each diagnosed error "
        "slightly *reduces* mastery and triggers a remediation recommendation. Consecutive correct answers raise "
        "mastery quickly, and *Understanding fractions* is mastered after three correct answers following one error. "
        "*Equivalent fractions* is then unlocked automatically by the inferred prerequisite rule, as specified." % r.next_fig())
    r.figure(F / "fig_mastery_trajectory.png", "BKT mastery estimates over 11 attempts of the walkthrough, with diagnosed misconceptions")
    r.h3("4.11.2 Usability")
    r.p("A **heuristic evaluation** against Nielsen's (1994) ten usability heuristics was carried out by the "
        "AI assistant (Appendix A) on every screen of the running system, using severity ratings from 0 (no problem) to 4 (catastrophe). Table %d "
        "summarises the findings. No major (3) or catastrophic (4) problems were found. The cosmetic and minor "
        "issues are listed with proposed fixes. An inspection by the system's own builder is inherently biased and is no substitute for real users, so a learner study using "
        "the System Usability Scale (Brooke, 1996) is proposed in Section 4.11.5 and Appendix E." % r.next_tab())
    r.table(["Heuristic", "Evidence in FractionTutor", "Severity", "Issue / proposed fix"], [
        ["H1 Visibility of system status", "Mastery bars, % values, before-to-after BKT change, lock status", "0", "-"],
        ["H2 Match with real world", "Child-friendly language ('pieces', 'pizza'); UK English", "1", "Some terms (e.g. 'BKT') are technical; hide them behind 'more info'"],
        ["H3 User control and freedom", "Dashboard links on every page; review idea before practising", "1", "Add a 'skip question' option"],
        ["H4 Consistency and standards", "One colour code (green mastered, blue unlocked, grey locked) and button styles", "0", "-"],
        ["H5 Error prevention", "Input format hint; length limit; locked concepts cannot be opened", "1", "Add an on-screen fraction keypad for tablets"],
        ["H6 Recognition rather than recall", "Worked examples and hints available beside each question", "0", "-"],
        ["H7 Flexibility and efficiency", "Recommended path for novices; free navigation for confident learners", "1", "Keyboard shortcut for 'Next question'"],
        ["H8 Aesthetic and minimalist design", "Card layout; one task per screen", "0", "-"],
        ["H9 Help users with errors", "Named misconception, why it was diagnosed, how to fix it, correct answer", "0", "-"],
        ["H10 Help and documentation", "Concept pages; tutor chat; user guide (Appendix C)", "1", "Add a first-use guided tour"],
    ], widths_cm=[3.6, 6.2, 1.5, 5.1], caption="Heuristic evaluation (severity 0-4)", font_size=8.5)
    r.p("**Accessibility** was reviewed against WCAG 2.1 principles (W3C, 2018). The form fields have "
        "labels, flash messages use `role=alert`, status is shown by text as well as colour, the main text has "
        "high contrast, and the whole flow can be completed with the keyboard alone. The custom progress bars lack "
        "ARIA `progressbar` attributes, and the mastery bars use colour fills that should be checked with a "
        "contrast analyser. Both are recorded as future work.")
    r.h3("4.11.3 Comparison with existing AI-based tutoring systems")
    r.p("Table %d positions FractionTutor against the reviewed systems on the features that motivated the "
        "design (Section 3.6)." % r.next_tab())
    r.table(["Capability", "MATHia", "Fractions Tutor", "ASSISTments", "ALEKS", "Khanmigo", "FractionTutor"], [
        ["Open, standards-based domain model", "No", "No", "Partial (skill tags)", "No", "No", "**Yes (OWL 2)**"],
        ["Automatic reasoning over domain", "Rules", "No", "No", "Yes (knowledge space)", "No", "**Yes (OWL 2 RL)**"],
        ["Misconception diagnosis", "Yes (buggy rules)", "Per problem", "Teacher-authored", "Limited", "Implicit (LLM)", "**Yes, reusable per concept**"],
        ["Interpretable learner model", "Yes (BKT)", "Yes (BKT)", "Heuristic", "Yes", "No", "**Yes (BKT, params in OWL)**"],
        ["Explains its recommendations", "Limited", "No", "No", "Partial", "Conversational", "**Yes (rule + ontology facts)**"],
        ["Natural-language dialogue", "No", "No", "No", "No", "Yes", "**Optional, grounded**"],
        ["Step-level tutoring", "Yes", "Yes", "Scaffolds", "No", "Yes", "No (answer-level)"],
        ["Visual representations", "Yes", "Yes (strong)", "Some", "Yes", "Some", "No (text only)"],
        ["Evidence of learning gains", "RCT", "Experiments", "RCT", "Studies", "Emerging", "Not yet tested"],
        ["Content scale", "Very large", "Medium", "Very large", "Very large", "Very large", "Small (34 items)"],
    ], widths_cm=[3.8, 1.9, 2.0, 2.1, 2.1, 2.0, 2.5], caption="Feature comparison with existing systems", font_size=7.8)
    r.p("The comparison shows that the prototype's contribution is architectural rather than scale. It shows "
        "that diagnostic depth comparable to bug-rule tutors can be obtained from an open ontology at low "
        "authoring cost, and combined with interpretable adaptation and safe generative dialogue. It does not yet "
        "match the mature systems on step-level tutoring, visual representations, content volume or empirical "
        "evidence of learning.")
    r.h3("4.11.4 Strengths and limitations")
    r.p("**Strengths.** (1) A clear separation of knowledge from code: every word a learner sees can be "
        "edited in Protégé. (2) Reasoning that the tutor actually uses, not reasoning for its own sake: "
        "transitive prerequisites, inverses, a property chain and defined-class classification all drive "
        "behaviour. (3) Precise, explainable diagnosis with guards against false positives. (4) Interpretable, "
        "configurable learner modelling. (5) Safe, optional generative AI. (6) Strong engineering quality: 49 "
        "passing tests, fast responses, privacy by design and no runtime Java dependency.")
    r.p("**Limitations.** (1) **Small item bank** (34 questions): an engaged learner will see repeats. "
        "Parameterised question templates would remove this limit. (2) **BKT parameters are expert estimates**, not "
        "fitted to data; they should be learned with expectation-maximisation once logs exist. (3) **Answer-level, "
        "not step-level diagnosis**: misconceptions that do not produce a distinctive final answer go undetected, "
        "and a coincidental match could cause a false diagnosis, so the feedback is worded 'possible misconception'. "
        "(4) **Open-world semantics**: OWL cannot *enforce* the 'min 3 questions' restriction under the Open World "
        "Assumption; it is checked as a closed-world test (TO2) instead, a known gap between OWL and "
        "data validation that SHACL could close. (5) **OWL 2 RL** does not cover all OWL 2 DL entailments "
        "(e.g. reasoning by cases), which is why design-time HermiT checks are kept. (6) **No classroom "
        "evaluation** yet, so learning effectiveness is unproven. (7) Text-only interaction omits the visual "
        "fraction models that Rau, Aleven and Rummel (2015) show to be valuable.")
    r.h3("4.11.5 Proposed learner evaluation")
    r.p("A two-week pilot with two Year 6/7 classes is proposed, after ethical approval and parental "
        "consent. It would use: a pre-test and post-test of 12 fraction items, including misconception-sensitive "
        "distractors, with normalised learning gain compared against a worksheet-practice control; the "
        "**System Usability Scale** (Brooke, 1996; Appendix E); a short teacher interview on the usefulness of the "
        "explanations; and log analysis (diagnosis precision checked by a teacher, time to mastery, hint use) "
        "to fit the BKT parameters.")

    # ------------------------------------------------------------------ LSEP
    r.h2("4.12 Legal, Social, Ethical and Professional Considerations")
    r.p("**Data protection (legal).** The users are children, so the UK GDPR and Data Protection Act 2018, "
        "and the ICO's *Age Appropriate Design Code* (Information Commissioner's Office, 2020), apply. The design "
        "follows data-protection-by-design: only a self-chosen pseudonym is collected (the input rejects spaces "
        "and is labelled 'not your real name'); data is limited to what is needed for adaptation (answers, "
        "correctness, mastery, diagnosed misconceptions); free text is truncated; there are no third-party "
        "trackers; and learners can **download** their data (right of access) and **delete** it permanently "
        "(right to erasure). Consent is explicit and in plain language. In a school deployment, the school would "
        "be the data controller, and a Data Protection Impact Assessment would be completed before use.")
    r.p("**Generative AI (legal, ethical).** When the optional LLM is enabled, the question context and the "
        "learner's typed message are sent to a third-party processor. The prompt never includes the pseudonym or "
        "history, the feature is off by default, and a data processing agreement would be required. Following "
        "DfE (2023) guidance, the LLM is not used for assessment decisions, its output is constrained and checked, "
        "and the learner is told when a reply is AI-generated ('Tutor (AI):').")
    r.p("**Fairness, transparency and wellbeing (social, ethical).** Algorithmic systems can disadvantage "
        "groups that are under-represented in their design data (Baker and Hawn, 2022). FractionTutor's rules are "
        "transparent and its parameters inspectable, so unfairness can be audited. Diagnoses are framed as "
        "'possible' to avoid labelling a child, and gamification rewards learning, not rank, to avoid "
        "demotivating weaker learners. The system supports rather than replaces the teacher (assumption A3), "
        "consistent with the human-oversight principle in UNESCO (2023) guidance. Accessibility is considered "
        "in Section 4.11.2.")
    r.p("**Professional.** The work follows the BCS Code of Conduct (BCS, 2022): acting in the public interest "
        "(privacy and safety of children), professional competence (testing and evidence-based claims) and "
        "honesty about limitations (Section 4.11.4). All third-party libraries used (rdflib, owlrl, Flask, "
        "matplotlib, pytest) are under permissive open-source licences, and their use is acknowledged. All "
        "sources are cited in York St John Harvard style, and the use of AI tools in preparing this submission is "
        "declared in Appendix A.")
