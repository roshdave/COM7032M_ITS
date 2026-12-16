"""Front matter, 1. Introduction, 2. Project Plan, 3. Critical Literature Review."""
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

from docbuilder import GREY, NAVY


def build(r, ctx):
    F = ctx["fig"]
    d = r.doc

    # ------------------------------------------------------------------ abstract
    r.h1("Abstract")
    r.p("Fractions are one of the most persistent stumbling blocks in school mathematics. Learners "
        "carry whole-number reasoning into fraction tasks and develop systematic misconceptions that "
        "teachers struggle to diagnose individually in large classes (Ni and Zhou, 2005; Siegler et al., 2013). "
        "This report presents **FractionTutor**, a prototype Intelligent Tutoring System (ITS) for learners aged "
        "10 to 13 that covers eight fraction knowledge components, from the meaning of a fraction to mixed numbers. "
        "The domain model is an OWL 2 ontology engineered for Protégé (25 classes, 11 object properties, 20 data "
        "properties and 81 individuals) that encodes concepts, prerequisites, questions, hints, worked examples and "
        "nine documented misconceptions. A Python/Flask application loads the ontology, applies OWL 2 RL reasoning "
        "(2,011 inferred triples) and retrieves all tutoring content through SPARQL. Four innovative features "
        "extend the learning experience: (i) misconception-driven diagnostic feedback based on a bug library; "
        "(ii) an explainable adaptive pathway driven by Bayesian Knowledge Tracing and the inferred prerequisite "
        "graph; (iii) a progress dashboard with light gamification; and (iv) an optional large-language-model "
        "Socratic tutor grounded in ontology content, with an answer-leak guardrail and a deterministic fallback. "
        "All 49 automated unit and integration tests pass, the server responds in a median of under %d ms for "
        "every learner action, and a heuristic usability evaluation found no major problems. A critical comparison "
        "with MATHia, the Fractions Tutor, ASSISTments, ALEKS, Squirrel AI and Khanmigo shows that the prototype "
        "combines transparent, standards-based knowledge representation with modern adaptive and generative "
        "techniques. Its main limitations are the small item bank, untuned learner-model parameters and the absence "
        "of a classroom user study, which is proposed as future work." % ctx["med_bound"])

    r.h1("Contents")
    r.toc()

    # ------------------------------------------------------------------ 1 Introduction
    r.h1("1. Introduction")
    r.h2("1.1 Background and Problem Context")
    r.p("One-to-one human tutoring is the most effective form of instruction known. Bloom (1984) reported that "
        "tutored students outperformed classroom-taught students by about two standard deviations: the "
        "'2 sigma problem'. Providing a human tutor for every learner is not economically feasible, which has "
        "motivated four decades of research into Intelligent Tutoring Systems: software that models the domain, "
        "the learner and good teaching, and adapts instruction to each individual (Nwana, 1990; Woolf, 2009). "
        "Meta-analyses show that well-designed ITSs approach the effectiveness of human tutors. VanLehn (2011) found "
        "intelligent tutoring systems achieved an effect size of about 0.76 against no tutoring, close to the 0.79 "
        "found for human tutors, and both Ma et al. (2014) and Kulik and Fletcher (2016) report positive effects "
        "across many studies.")
    r.p("Fractions are a strong candidate for intelligent tutoring. Fraction knowledge in late primary school "
        "uniquely predicts later algebra and overall mathematics achievement (Siegler et al., 2013), yet "
        "many learners never reach secure understanding. The main cause is *whole-number bias*: the tendency "
        "to apply natural-number rules to fractions (Ni and Zhou, 2005). This produces predictable errors such as "
        "1/2 + 1/3 = 2/5 ('adding across') or 'one-fifth is bigger than one-third because 5 is bigger than 3'. "
        "These errors are *systematic*: each comes from a consistent but faulty rule. Brown and Burton (1978) "
        "showed that such procedural 'bugs' can be modelled and diagnosed automatically. A tutor that recognises "
        "the specific misconception behind an answer, rather than just marking it wrong, can give targeted "
        "remediation that a busy teacher with thirty pupils rarely has time to provide.")
    r.h2("1.2 Choice and Scope of the Application Domain")
    r.p("The brief notes that domains such as 'Mathematics' are too broad and asks for a narrow, solvable "
        "sub-problem. This project therefore focuses on **fractions as taught in England at upper Key Stage 2 "
        "and lower Key Stage 3** (Department for Education, 2013), divided into eight knowledge components "
        "(KCs) that form a prerequisite structure: (1) understanding fractions; (2) equivalent fractions; "
        "(3) simplifying fractions; (4) comparing fractions; (5) adding fractions with the same denominator; "
        "(6) adding fractions with different denominators; (7) subtracting fractions with different denominators; "
        "and (8) mixed numbers and improper fractions. Multiplication and division of fractions, decimals and "
        "percentages are deliberately excluded to keep the ontology deep rather than broad.")
    r.p("**Assumptions.** The following assumptions were made to clarify and bound the project:")
    r.bullets([
        "**A1** Learners are aged 10 to 13, can read at age-expected level, and use the system on a laptop or tablet browser.",
        "**A2** Learners answer in typed fraction notation (e.g. `3/4`, `1 1/2`). Visual and drag-and-drop representations are out of scope for the prototype.",
        "**A3** The system supplements a teacher; it does not replace classroom instruction or summative assessment.",
        "**A4** Knowledge components and misconceptions are taken from the curriculum and published research, not discovered from learner data, because no dataset was available.",
        "**A5** The prototype is deployed in a controlled setting (local server or school intranet) and stores only pseudonymous data.",
        "**A6** A generative-AI service is optional. The ITS must remain fully functional without internet access or an API key.",
    ])
    r.h2("1.3 AI Techniques Underpinning the ITS and Rationale")
    r.p("An ITS is conventionally described by four interacting models: domain, student, tutoring and "
        "interface (Nwana, 1990; Woolf, 2009). Table 1 sets out the AI technique chosen for each, the "
        "alternatives considered, and the reason for each choice. The underlying principle is *transparency*: "
        "every adaptive decision should be explainable to a learner, a teacher and an examiner.")
    r.table(["Component", "Technique chosen", "Alternatives considered", "Rationale"], [
        ["Domain model", "OWL 2 ontology (description logic) authored for Protégé; queried with SPARQL 1.1",
         "Relational database; hard-coded rules; knowledge graph without formal semantics",
         "An ontology is a formal, shared specification of a conceptualisation (Gruber, 1993). OWL supports "
         "machine reasoning (transitivity, inverses, property chains, classification), separates knowledge from code, "
         "can be edited by domain experts in Protégé and is a W3C standard that other systems can reuse "
         "(Mizoguchi and Bourdeau, 2000; W3C OWL Working Group, 2012)."],
        ["Reasoning", "OWL 2 RL forward-chaining materialisation (owlrl) at runtime; HermiT DL reasoner in Protégé for design-time consistency checks",
         "HermiT/Pellet at runtime; no reasoning",
         "OWL 2 RL is designed for scalable rule-based reasoning (Motik et al., 2012) and runs in-process in Python "
         "without a Java runtime. Full DL reasoning (Motik, Shearer and Horrocks, 2009) is used where it adds value: "
         "consistency and classification while authoring."],
        ["Student model", "Bayesian Knowledge Tracing (BKT), with per-concept parameters stored in the ontology",
         "Deep Knowledge Tracing (DKT); simple percentage correct; Elo rating",
         "BKT (Corbett and Anderson, 1994) is interpretable, needs no training data and fits a small item bank. "
         "DKT (Piech et al., 2015) can be more accurate but needs large datasets and is opaque."],
        ["Diagnosis", "Bug library of misconception rules (Brown and Burton, 1978)",
         "Model tracing with full production rules; constraint-based modelling; LLM classification",
         "Fraction misconceptions are well documented and produce predictable wrong answers, so a rule per misconception "
         "is precise, cheap and explainable. Full model tracing (Anderson et al., 1995) would require step-level input."],
        ["Tutoring model", "Explainable rule-based policy over the inferred prerequisite graph (remediate, then continue, then next); difficulty-matched item selection",
         "Reinforcement learning policy; fixed linear sequence",
         "This approach follows knowledge-space ideas (Doignon and Falmagne, 1985) that a learner is ready for items whose "
         "prerequisites are mastered. Rules give guaranteed, explainable behaviour without the training data an RL policy would need."],
        ["Interface / interaction", "Web UI (Flask) with graduated hints, worked examples and an optional LLM Socratic tutor using retrieval-augmented prompting",
         "Desktop Java Swing UI; unconstrained chatbot",
         "A browser interface needs no installation in schools. Grounding the LLM in ontology content (Lewis et al., 2020) "
         "and blocking answer leakage reduces hallucination risk (Ji et al., 2023)."],
    ], widths_cm=[2.3, 3.8, 3.4, 6.9], caption="AI techniques selected for each ITS component, with alternatives and rationale", font_size=8.5)
    r.h2("1.4 Aim and Objectives")
    r.p("**Aim:** to design, implement and critically evaluate a prototype ontology-driven ITS that teaches "
        "fraction concepts adaptively and diagnoses learners' misconceptions.")
    r.table(["ID", "Objective (SMART)", "Evidence in report"], [
        ["O1", "Critically review at least five existing ITSs or AI-based learning systems for mathematics/fractions by Week 3.", "Section 3"],
        ["O2", "Specify functional and non-functional requirements, including security and privacy, by Week 3.", "Section 4.3"],
        ["O3", "Build an OWL 2 ontology in Protégé covering 8 concepts, 30+ questions and 8+ misconceptions, with restrictions and defined classes, by Week 5.", "Section 4.6"],
        ["O4", "Implement a Python UI that retrieves all tutoring content from the ontology through SPARQL, by Week 8.", "Sections 4.7 and 4.9"],
        ["O5", "Implement at least one innovative feature (four delivered) by Week 8.", "Section 4.8"],
        ["O6", "Verify the system with automated tests (target: every functional requirement covered; 100% pass) and measure responsiveness (target: median < 200 ms).", "Section 4.10"],
        ["O7", "Evaluate functionality, usability, strengths and limitations, and compare with existing systems, by Week 10.", "Section 4.11"],
    ], widths_cm=[1.2, 11, 4.2], caption="Project objectives")
    r.h2("1.5 Significance and Report Structure")
    r.p("The project contributes a working, transparent and reusable tutoring architecture. Teachers and "
        "curriculum experts can extend the knowledge in Protégé without programming. Learners receive "
        "explanations both of *what* went wrong (the misconception) and of *why* the system recommends what it "
        "does. The design also shows how generative AI can be added to an ITS safely: subordinate to a "
        "verifiable symbolic model rather than replacing it. Section 2 sets out the project plan. Section 3 "
        "critically reviews existing systems. Section 4 describes requirements, ontology, implementation, "
        "integration, testing and evaluation. Section 5 concludes with reflections and recommendations.")

    # ------------------------------------------------------------------ 2 Project plan
    r.h1("2. Project Plan")
    r.h2("2.1 Project Objectives and Deliverables")
    r.p("The project objectives (O1 to O7, Table 2) were turned into four deliverables, each with an "
        "acceptance criterion so that completion could be judged objectively (Table 3).")
    r.table(["ID", "Deliverable", "Acceptance criterion"], [
        ["D1", "Domain ontology `fraction_tutor.owl`", "Opens in Protégé 5.6; HermiT reports it consistent; answers competency questions CQ1 to CQ8 (Section 4.2)."],
        ["D2", "FractionTutor web application", "All 'Must' requirements implemented; all content retrieved from D1 at runtime."],
        ["D3", "Automated test suite and evidence", "Every functional requirement traced to at least one test; 100% pass; performance measured."],
        ["D4", "This report", "Sections 1 to 6 of the brief covered; York St John Harvard referencing; submitted via Turnitin."],
    ], widths_cm=[1.2, 5, 10.2], caption="Deliverables and acceptance criteria")
    r.h2("2.2 Development Methodology")
    r.p("A **hybrid** approach was adopted. The project has a fixed deadline and deliverables, which suits "
        "a plan-driven *Waterfall* outer frame with phase gates (initiation, analysis, build, test, report). "
        "Inside the build phase, however, requirements for an adaptive tutor are uncertain until something "
        "can be tried. Construction was therefore organised as four Scrum-style sprints of one to two weeks, "
        "each ending with a working increment and a short review (Schwaber and Sutherland, 2020). A product "
        "backlog of user stories was prioritised with MoSCoW (Must, Should, Could, Won't), and sprint scope was "
        "renegotiated at each review. This keeps the predictability of milestone planning (Project Management "
        "Institute, 2021) while allowing the learner-model and feedback design to evolve as the prototype was tested.")
    r.table(["Sprint", "Goal", "Key backlog items (user stories)", "Increment / review outcome"], [
        ["S1 (W3-4)", "Domain model", "As a teacher I want concepts, prerequisites and misconceptions modelled so that content is editable without code.", "Ontology v1.0, consistent in Protégé; competency questions drafted."],
        ["S2 (W4-5)", "Ontology service", "As the tutor I need SPARQL access to inferred knowledge so that prerequisites and classifications are always up to date.", "rdflib + owlrl service; transitive chains and defined classes verified by tests TO1-TO8."],
        ["S3 (W6-7)", "Learner model and diagnosis", "As a learner I want feedback that names my mistake so that I know how to fix it.", "BKT, bug library for 9 misconceptions; tests TD1-TD3 and TL1-TL7."],
        ["S4 (W7-8)", "Interface and innovations", "As a learner I want a dashboard that tells me what to do next and why.", "Flask UI, hints, dashboard, GenAI tutor, data-rights pages; integration tests TI1-TI9."],
    ], widths_cm=[1.9, 2.6, 6.9, 5], caption="Sprint plan and outcomes", font_size=8.5)
    r.h2("2.3 Roles and Responsibilities")
    r.p("This is an individual assignment, but separating the *roles* the developer performs helps make sure "
        "no responsibility is overlooked and the right stakeholders are consulted at each stage. Table 5 is "
        "a RACI matrix (Responsible, Accountable, Consulted, Informed).")
    r.table(["Activity", "Project manager (student)", "Knowledge engineer (student)", "Developer / tester (student)", "Module tutor", "Teacher adviser / pilot learners"], [
        ["Scope, plan, risk register", "A/R", "C", "C", "C", "I"],
        ["Knowledge acquisition", "A", "R", "I", "I", "C"],
        ["Ontology design (Protégé)", "A", "R", "C", "I", "C"],
        ["Application development", "A", "C", "R", "I", "I"],
        ["Testing and quality assurance", "A", "C", "R", "I", "I"],
        ["Usability and pedagogical evaluation", "A", "C", "R", "C", "C"],
        ["Ethics, data protection, compliance", "A/R", "C", "R", "C", "I"],
        ["Report and submission", "A/R", "C", "C", "I", "I"],
    ], widths_cm=[4.2, 2.4, 2.4, 2.4, 2.2, 2.8], caption="RACI matrix (A = accountable, R = responsible, C = consulted, I = informed)", font_size=8.5)
    r.h2("2.4 Work Breakdown, Milestones and Timeline")
    r.p("The work breakdown structure has eleven work packages across twelve weeks, with six milestones "
        "that act as phase gates (Figure %d, Table 6). Literature review, requirements and ontology design overlap "
        "on purpose: competency questions from the review feed straight into the ontology. Testing starts "
        "during Sprint 4 rather than after it." % r.next_fig())
    r.figure(F / "fig_gantt.png", "Project Gantt chart showing work packages, sprints and milestones M1-M6")
    r.table(["Milestone", "Week", "Definition of done"], [
        ["M1 Scope agreed", "1", "Domain narrowed to 8 KCs; assumptions A1-A6 recorded."],
        ["M2 Requirements signed off", "3", "FR/NFR list prioritised (MoSCoW); competency questions CQ1-CQ8 written; 6 systems reviewed."],
        ["M3 Ontology v1.0", "5", "Ontology consistent under HermiT; all CQs answerable by SPARQL; ontology tests pass."],
        ["M4 Prototype feature-complete", "8", "All 'Must' and 'Should' requirements implemented; integration tests pass."],
        ["M5 Evaluation complete", "10", "Test report, performance data, heuristic evaluation and comparison finished."],
        ["M6 Submission", "12", "Report proof-read, references checked, artefacts packaged, Turnitin submission made."],
    ], widths_cm=[4.2, 1.3, 10.9], caption="Milestones and their definitions of done")
    r.h2("2.5 Risk Management and Contingency")
    r.p("Risks were identified at initiation and reviewed at each sprint review. They were scored on a 1-5 "
        "scale for likelihood (L) and impact (I), with exposure = L x I. Table 7 shows the register. Two risks "
        "(R3 and R4) actually occurred, and the contingency plans worked as intended (see Section 5.3).")
    r.table(["ID", "Risk", "L", "I", "Exp.", "Mitigation (preventive)", "Contingency (if it occurs)"], [
        ["R1", "Scope creep (domain too broad)", "4", "4", "16", "Fixed 8 KCs at M1; MoSCoW backlog", "Move 'Could' items to future work"],
        ["R2", "Ontology inconsistent or poorly structured", "3", "5", "15", "Noy-McGuinness method; competency questions; HermiT checks each sprint", "Roll back to last consistent version (Git)"],
        ["R3", "Reasoner unavailable at runtime (Java dependency)", "3", "4", "12", "Choose OWL 2 RL profile with pure-Python owlrl", "Pre-compute inferences and ship an inferred OWL file"],
        ["R4", "Tool defect corrupts ontology files", "2", "5", "10", "Round-trip test after each save; version control", "Switch serialiser and regenerate from source"],
        ["R5", "LLM API cost, outage or unsafe output", "3", "3", "9", "LLM optional; grounding; answer-leak guardrail", "Automatic fallback to ontology hints"],
        ["R6", "Insufficient time for user study", "4", "3", "12", "Plan heuristic evaluation and automated tests early", "Document a user-study protocol as future work"],
        ["R7", "Personal data breach (children)", "2", "5", "10", "Pseudonyms only; minimisation; no third-party analytics", "Delete data; notify supervisor; follow the ICO process"],
        ["R8", "Illness or competing deadlines", "3", "4", "12", "One-week buffer in W11-12; weekly progress log", "Reduce 'Should' scope; ask for mitigation"],
    ], widths_cm=[0.9, 3.6, 0.6, 0.6, 0.9, 4.8, 5.0], caption="Risk register", font_size=8)
    r.h2("2.6 Quality Assurance, Tools and Version Control")
    r.bullets([
        "**Tools:** Protégé 5.6 with HermiT (ontology), Python 3 with rdflib, owlrl and Flask (application), pytest (testing), matplotlib (evidence), Git/GitHub (version control).",
        "**Definition of Done:** the code runs; tests are written and pass; the ontology is consistent; no hard-coded tutoring content in the code; the change is committed with a meaningful message.",
        "**Traceability:** every functional requirement maps to at least one automated test (traceability table, Section 4.10), so a regression is detected immediately.",
        "**Standards:** W3C OWL 2 and SPARQL 1.1 for knowledge, PEP 8 for Python, WCAG 2.1 principles for the interface (W3C, 2018), and the OWASP Top 10 for security review (OWASP Foundation, 2021).",
    ])

    # ------------------------------------------------------------------ 3 Literature review
    r.h1("3. Critical Literature Review")
    r.h2("3.1 Review Method")
    r.p("Sources were found in Google Scholar, the ACM Digital Library, IEEE Xplore and the *International "
        "Journal of Artificial Intelligence in Education* using combinations of 'intelligent tutoring system', "
        "'fractions', 'mathematics', 'ontology', 'knowledge tracing' and 'large language model tutor'. Peer-reviewed "
        "evaluations from the last ten years were preferred. Seminal works were included where they define "
        "techniques that are still in use. Systems were selected if they (a) teach mathematics including fractions, "
        "(b) are documented well enough to analyse architecture and knowledge representation, and (c) together "
        "represent the main paradigms: cognitive/model-tracing, example-tracing, mastery-based practice, "
        "knowledge-space adaptive assessment, large-scale commercial adaptive learning, and generative-AI tutoring.")
    r.h2("3.2 Foundations: ITS Architecture, Ontologies and Learner Modelling")
    r.p("The classic ITS architecture separates a **domain model** (what to teach), a **student model** (what "
        "the learner knows), a **tutoring model** (how to teach) and an **interface** (Nwana, 1990; Woolf, 2009). "
        "Koedinger, Corbett and Perfetti's (2012) Knowledge-Learning-Instruction framework refines the domain model "
        "into *knowledge components*: units of cognitive function that can be assessed and taught separately. "
        "FractionTutor adopts this granularity directly.")
    r.p("Ontologies have long been proposed as the basis of reusable domain models. Mizoguchi and Bourdeau "
        "(2000) argued that ontological engineering addresses recurring AIED problems: lack of shared "
        "vocabulary, knowledge locked inside code, and the cost of building each tutor from scratch. A "
        "systematic review by Stancin, Poscic and Jaksic (2020) found ontologies widely used in education for "
        "curriculum modelling, learner profiles and content recommendation. However, many studies stopped at "
        "modelling and were not integrated into adaptive systems with evaluated learner models. This gap motivates "
        "the present project.")
    r.p("For learner modelling, **Bayesian Knowledge Tracing** (Corbett and Anderson, 1994) represents each "
        "knowledge component as a hidden binary state updated by Bayes' rule after each response, using four "
        "parameters: prior knowledge, learning rate, slip and guess. **Deep Knowledge Tracing** (Piech et al., "
        "2015) replaces this with a recurrent neural network trained on large interaction logs. It often predicts "
        "better, but its parameters are not interpretable and it needs data a new tutor does not have. "
        "**Knowledge Space Theory** (Doignon and Falmagne, 1985) models the feasible states of knowledge as a "
        "structure defined by prerequisite relations, which supports the idea of an 'outer fringe' of concepts a "
        "learner is ready to learn next.")
    r.h2("3.3 Review of Existing Systems")
    r.h3("3.3.1 Cognitive Tutor / MATHia (Carnegie Learning)")
    r.p("**Architecture and knowledge representation.** Cognitive Tutors grew out of the ACT-R theory of "
        "cognition. The domain is encoded as a *production-rule* cognitive model of correct and buggy steps "
        "(Anderson et al., 1995; Ritter et al., 2007). **Reasoning:** *model tracing* matches each learner step "
        "to a rule path, giving immediate step-level feedback, while BKT selects problems until every skill is "
        "mastered. **Interaction:** structured worksheets, equation solvers and graphs with on-demand hints. "
        "**Evidence and strengths:** a large randomised trial of matched schools across seven US states found no "
        "effect in the first year but significant gains for Cognitive Tutor Algebra I in high schools in the second "
        "year, of about eight percentile points (Pane et al., 2014). The fine-grained diagnosis is "
        "unmatched. **Limitations:** production-rule models are very expensive to author; Aleven et al. "
        "(2009) report that even the cheaper example-tracing approach only cut development cost by a factor of 4 to 8 "
        "compared with historical ITS estimates, the knowledge is embedded in proprietary code rather than in an open, "
        "shareable form, and the null first-year effect in Pane et al. suggests "
        "implementation and teacher-adoption challenges.")
    r.h3("3.3.2 Fractions Tutor (Carnegie Mellon University)")
    r.p("**Architecture and knowledge representation.** The Fractions Tutor was built with the Cognitive Tutor "
        "Authoring Tools (CTAT) as an *example-tracing* tutor. Instead of a general rule model, authors "
        "demonstrate solution paths, including common wrong paths, which are stored as behaviour graphs "
        "(Aleven et al., 2009). **Reasoning:** learner actions are matched against the graph to give "
        "feedback and hints, and BKT tracks skills. **Interaction:** a distinctive feature is the use of "
        "*multiple graphical representations* (circles, rectangles and number lines) with self-explanation "
        "prompts. Rau, Aleven and Rummel (2015) showed that these representations and prompts improve "
        "conceptual learning, and Rau et al. (2014) investigated how they should be sequenced. **Strengths:** "
        "strong theoretical grounding in fraction pedagogy and much cheaper authoring than model tracing. "
        "**Limitations:** behaviour graphs are problem-specific, so knowledge is not reusable across problems or "
        "systems. Misconception feedback has to be authored for each problem rather than inferred from a shared "
        "model, and the system is a research artefact rather than a maintained product.")
    r.h3("3.3.3 ASSISTments (Worcester Polytechnic Institute)")
    r.p("**Architecture and knowledge representation.** ASSISTments is a free web platform where teachers "
        "assign mathematics problems with scaffolding questions and hints. Problems are tagged to a skill "
        "hierarchy aligned with curriculum standards (Heffernan and Heffernan, 2014). **Reasoning:** "
        "deliberately lightweight. Correctness checking, 'skill builders' (mastery by answering three in a row "
        "correctly) and teacher-facing reports form the core, rather than a deep cognitive model. **Interaction:** "
        "immediate correctness feedback, hints and common-wrong-answer messages written by teachers. "
        "**Evidence and strengths:** a randomised controlled trial in Maine found significant improvements in "
        "end-of-year mathematics scores (Roschelle et al., 2016). Its scale and openness make it a major "
        "research platform. **Limitations:** adaptivity is shallow, so the sequence is mostly teacher-driven. "
        "The 'three in a row' mastery heuristic ignores guessing and slipping, and wrong-answer feedback depends "
        "on teacher authoring rather than a reusable model of misconceptions.")
    r.h3("3.3.4 ALEKS (McGraw Hill)")
    r.p("**Architecture and knowledge representation.** ALEKS ('Assessment and LEarning in Knowledge Spaces') "
        "puts Knowledge Space Theory into practice. Each course is a large network of problem types linked by "
        "prerequisite relations, defining which knowledge states are feasible (Doignon and Falmagne, 1985; "
        "Falmagne et al., 2013). **Reasoning:** an adaptive initial assessment narrows down the learner's "
        "knowledge state probabilistically. The learner is then offered topics on the 'outer fringe', meaning "
        "items whose prerequisites are mastered, and is periodically reassessed. **Interaction:** a 'pie' "
        "progress display, explanations and practice. **Evidence and strengths:** efficient, principled "
        "placement and a transparent readiness model. Craig et al. (2013) found learning comparable to "
        "teacher-led instruction in an after-school programme. **Limitations:** the system knows *whether* a "
        "topic is mastered but says little about *why* an answer is wrong. Misconception feedback is limited, "
        "the knowledge structure is proprietary, and learners can find the repetitive practice demotivating.")
    r.h3("3.3.5 Squirrel AI Learning")
    r.p("**Architecture and knowledge representation.** Squirrel AI is a large commercial adaptive-learning "
        "system in China. It breaks subjects into thousands of very fine-grained 'knowledge points' and combines "
        "them with learner data in a proprietary model (Hao, 2019). **Reasoning:** machine-learning models "
        "estimate mastery and recommend content and learning paths, with human tutors involved in its "
        "learning centres. **Strengths:** scale and very fine-grained diagnosis, showing that dense "
        "knowledge-component maps are practical. **Limitations:** little peer-reviewed independent evaluation "
        "is available, the models are opaque, and the business model has been criticised for encouraging "
        "intensive test preparation and extensive data collection from minors (Hao, 2019). This raises "
        "questions of transparency and data protection that are central to Section 4.12.")
    r.h3("3.3.6 Khanmigo (Khan Academy): a generative-AI tutor")
    r.p("**Architecture and knowledge representation.** Khanmigo layers a large language model (LLM) on top "
        "of Khan Academy's existing content and mastery system (Khan Academy, 2024). Knowledge is represented "
        "implicitly in the LLM's parameters and explicitly through prompts that include the current exercise. "
        "**Reasoning:** natural-language generation steered by system prompts to act Socratically, guiding "
        "rather than giving answers. **Interaction:** open conversation, which is a major advance in flexibility. "
        "**Evidence and strengths:** LLMs can produce help of useful quality. Pardos and Bhandari (2024) found "
        "ChatGPT-generated hints produced learning gains statistically equivalent to human-authored hints on "
        "algebra skills, but noted a share of hints contained errors and needed checking. Kasneci et al. (2023) "
        "set out broad opportunities for personalisation. **Limitations:** LLMs hallucinate (Ji et al., 2023), "
        "may simply reveal answers, perform arithmetic unreliably, and offer no inspectable model of what the "
        "learner knows. Their reasoning is not explainable in the sense required for accountable educational "
        "decisions (UNESCO, 2023; Department for Education, 2023).")
    r.h2("3.4 Comparative Analysis")
    r.p("Table 8 compares the six systems on the dimensions required by the brief. The comparison shows a "
        "trade-off between **diagnostic depth** and **authoring cost/reusability**, and a second between "
        "**conversational flexibility** and **reliability/explainability**.")
    r.table(["System", "Architecture", "Knowledge representation", "Reasoning", "User interaction", "Key strength", "Key limitation"], [
        ["MATHia / Cognitive Tutor", "4-component ITS, ACT-R based", "Production rules (correct + buggy)", "Model tracing + BKT", "Step-level, hints", "Precise step diagnosis; RCT evidence", "Very costly authoring; closed model"],
        ["Fractions Tutor", "Example-tracing ITS (CTAT)", "Behaviour graphs per problem", "Graph matching + BKT", "Multiple graphical representations, self-explanation", "Strong fraction pedagogy", "Knowledge not reusable across problems"],
        ["ASSISTments", "Web practice + teacher reports", "Skill-tagged problems", "Correctness; '3-in-a-row' mastery", "Hints, scaffolds, teacher-written feedback", "Scale, openness, RCT evidence", "Shallow adaptivity and diagnosis"],
        ["ALEKS", "Adaptive assessment + learning", "Knowledge space (prerequisite structure)", "Probabilistic state assessment; outer fringe", "Pie chart, explanations", "Principled readiness model", "Little misconception feedback; proprietary"],
        ["Squirrel AI", "Commercial adaptive platform", "Fine-grained knowledge points", "Proprietary ML", "Videos, practice, human tutors", "Granularity at scale", "Opaque; limited independent evidence; data concerns"],
        ["Khanmigo", "LLM layered on content platform", "Implicit (LLM) + prompt context", "LLM generation with Socratic prompting", "Free conversation", "Flexible natural dialogue", "Hallucination; no explicit learner model"],
        ["**FractionTutor (this project)**", "4-component ITS + optional LLM", "**OWL 2 ontology** (open standard)", "OWL 2 RL reasoning, SPARQL, BKT, bug library", "Dashboard, hints, diagnosis, grounded chat", "Transparent, reusable, explainable", "Small item bank; not yet classroom-tested"],
    ], widths_cm=[2.3, 2.3, 2.4, 2.3, 2.4, 2.3, 2.4], caption="Critical comparison of existing systems and the proposed system", font_size=7.5)
    r.h2("3.5 Recent Developments: Generative AI, Deep Models and Explainability")
    r.p("Three recent trends shape current ITS design. First, **generative AI** offers open-ended dialogue at "
        "low cost but raises accuracy and integrity concerns. Retrieval-augmented generation, which conditions an "
        "LLM on retrieved, trusted documents, is an established way to reduce hallucination (Lewis et al., "
        "2020). UK and international guidance stresses that generative AI in schools must be safe, transparent and "
        "under human oversight (Department for Education, 2023; UNESCO, 2023). Second, **deep learner models** "
        "such as DKT improve prediction at the cost of interpretability (Piech et al., 2015). Third, "
        "**explainable AI in education** argues that learners and teachers trust and benefit from adaptations "
        "they can understand. Conati et al. (2021) found that explanations of an ITS's hints increased "
        "learners' trust and perceived usefulness, and that the right explanation depends on the learner. "
        "Algorithmic bias is a growing concern too: models trained on majority populations can serve some "
        "groups worse (Baker and Hawn, 2022).")
    r.h2("3.6 Research Gap and Implications for This Project")
    r.p("The review shows that no single reviewed system combines (a) an **open, standards-based domain model** "
        "that non-programmers can inspect and extend, (b) **automatic misconception diagnosis** derived from that "
        "shared model rather than authored per problem, (c) an **interpretable learner model with explained "
        "recommendations**, and (d) **generative-AI dialogue that is subordinate to and grounded in** the verified "
        "knowledge. This leads to five design decisions, each traced to the literature:")
    r.numbered([
        "**DD1** Represent concepts, prerequisites, items, hints and misconceptions in OWL so knowledge is reusable and editable (addresses closed models in MATHia, ALEKS and Squirrel AI).",
        "**DD2** Attach misconceptions to concepts and questions in the ontology and diagnose them with rules (addresses per-problem authoring in the Fractions Tutor and ASSISTments).",
        "**DD3** Use BKT with parameters stored in the ontology, plus prerequisite-based readiness (combining the strengths of Cognitive Tutor and ALEKS, interpretably).",
        "**DD4** Explain every recommendation in plain language (following Conati et al., 2021).",
        "**DD5** Treat the LLM as an optional, grounded and guard-railed helper (addressing the risks seen in Khanmigo-style systems).",
    ])
