"""
Builds the FractionTutor OWL 2 ontology (RDF/XML) used by the Intelligent Tutoring System.

The generated file `fraction_tutor.owl` opens directly in Protégé 5.x. It contains:
  * a class hierarchy (concepts, questions, misconceptions, hints, worked examples, learners,
    difficulty levels) with disjointness axioms;
  * object properties with characteristics (transitive, inverse, functional) and a
    property-chain axiom;
  * data properties with XSD ranges;
  * existential, universal, qualified-cardinality and hasValue restrictions;
  * defined (equivalent) classes that a reasoner uses to classify individuals;
  * an ABox of 8 concepts, 34 questions, 9 misconceptions, hints and worked examples.

Run:  python ontology/build_ontology.py
"""
from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import OWL, RDF, RDFS, XSD

BASE = "http://www.semanticweb.org/com7032m/fraction-tutor"
FT = Namespace(BASE + "#")
OUT = Path(__file__).with_name("fraction_tutor.owl")

g = Graph()
g.bind("ft", FT)
g.bind("owl", OWL)

onto = URIRef(BASE)
g.add((onto, RDF.type, OWL.Ontology))
g.add((onto, OWL.versionInfo, Literal("1.0")))
g.add((onto, RDFS.comment, Literal(
    "Domain ontology for an Intelligent Tutoring System that teaches fraction concepts "
    "(meaning, equivalence, simplification, comparison, addition, subtraction and mixed "
    "numbers) to learners aged 10-13 (UK Key Stage 2/3).", lang="en")))


# ---------------------------------------------------------------- helpers
def cls(name, parent=None, label=None, comment=None):
    c = FT[name]
    g.add((c, RDF.type, OWL.Class))
    g.add((c, RDFS.label, Literal(label or name, lang="en")))
    if parent is not None:
        g.add((c, RDFS.subClassOf, FT[parent]))
    if comment:
        g.add((c, RDFS.comment, Literal(comment, lang="en")))
    return c


def obj_prop(name, domain, range_, *, label=None, chars=(), inverse=None, comment=None):
    p = FT[name]
    g.add((p, RDF.type, OWL.ObjectProperty))
    g.add((p, RDFS.label, Literal(label or name, lang="en")))
    g.add((p, RDFS.domain, FT[domain]))
    g.add((p, RDFS.range, FT[range_]))
    for ch in chars:
        g.add((p, RDF.type, ch))
    if inverse:
        g.add((p, OWL.inverseOf, FT[inverse]))
    if comment:
        g.add((p, RDFS.comment, Literal(comment, lang="en")))
    return p


def data_prop(name, domain, xsd, *, functional=False, comment=None):
    p = FT[name]
    g.add((p, RDF.type, OWL.DatatypeProperty))
    g.add((p, RDFS.label, Literal(name, lang="en")))
    g.add((p, RDFS.domain, FT[domain]))
    g.add((p, RDFS.range, xsd))
    if functional:
        g.add((p, RDF.type, OWL.FunctionalProperty))
    if comment:
        g.add((p, RDFS.comment, Literal(comment, lang="en")))
    return p


def rdf_list(items):
    head = BNode()
    Collection(g, head, list(items))
    return head


def restriction(prop, **kw):
    r = BNode()
    g.add((r, RDF.type, OWL.Restriction))
    g.add((r, OWL.onProperty, FT[prop]))
    for k, v in kw.items():
        if k == "some":
            g.add((r, OWL.someValuesFrom, v))
        elif k == "only":
            g.add((r, OWL.allValuesFrom, v))
        elif k == "value":
            g.add((r, OWL.hasValue, v))
        elif k == "qcard":
            n, on_class = v
            g.add((r, OWL.qualifiedCardinality, Literal(n, datatype=XSD.nonNegativeInteger)))
            g.add((r, OWL.onClass, on_class))
        elif k == "min_qcard":
            n, on_class = v
            g.add((r, OWL.minQualifiedCardinality, Literal(n, datatype=XSD.nonNegativeInteger)))
            g.add((r, OWL.onClass, on_class))
    return r


def subclass_restriction(cls_name, **kw):
    g.add((FT[cls_name], RDFS.subClassOf, restriction(**kw)))


def defined_class(name, parent, prop, label, comment, **kw):
    """name ≡ parent ⊓ (restriction)"""
    c = cls(name, parent, label, comment)
    inter = BNode()
    g.add((inter, RDF.type, OWL.Class))
    g.add((inter, OWL.intersectionOf, rdf_list([FT[parent], restriction(prop, **kw)])))
    g.add((c, OWL.equivalentClass, inter))
    return c


def individual(name, *types, label=None):
    i = FT[name]
    g.add((i, RDF.type, OWL.NamedIndividual))
    for t in types:
        g.add((i, RDF.type, FT[t]))
    g.add((i, RDFS.label, Literal(label or name, lang="en")))
    return i


def lit(v):
    if isinstance(v, bool):
        return Literal(v, datatype=XSD.boolean)
    if isinstance(v, int):
        return Literal(v, datatype=XSD.integer)
    if isinstance(v, float):
        return Literal(v, datatype=XSD.decimal)
    return Literal(v, datatype=XSD.string)


# ---------------------------------------------------------------- TBox: classes
cls("TutoringEntity", comment="Root of all tutoring-domain classes.")
cls("Concept", "TutoringEntity", comment="A knowledge component (skill) the learner must master.")
cls("FractionConcept", "Concept", comment="A knowledge component in the fractions domain.")
cls("RepresentationConcept", "FractionConcept", comment="Concepts about what a fraction represents and how it can be rewritten.")
cls("RelationConcept", "FractionConcept", comment="Concepts about the ordering of fractions.")
cls("OperationConcept", "FractionConcept", comment="Concepts about arithmetic operations on fractions.")
cls("MixedNumberConcept", "FractionConcept", comment="Concepts involving mixed numbers and improper fractions.")

cls("Question", "TutoringEntity", comment="An assessment item that provides evidence about one concept.")
q_types = {
    "IdentificationQuestion": "identify",
    "EquivalenceQuestion": "equivalent",
    "SimplificationQuestion": "simplify",
    "ComparisonQuestion": "compare",
    "AdditionQuestion": "add",
    "SubtractionQuestion": "subtract",
    "MixedNumberQuestion": "mixed",
}
for qt in q_types:
    cls(qt, "Question")

cls("Misconception", "TutoringEntity", comment="A documented systematic error in learners' fraction reasoning.")
cls("PedagogicalResource", "TutoringEntity", comment="Instructional material attached to a concept.")
cls("Hint", "PedagogicalResource", comment="A graduated scaffold shown on request.")
cls("WorkedExample", "PedagogicalResource", comment="A fully solved example demonstrating a concept.")
cls("DifficultyLevel", "TutoringEntity", comment="Enumerated difficulty bands.")
cls("Learner", "TutoringEntity", comment="A pseudonymous learner. Learner state is stored outside the ontology (see report §4.11).")

# disjointness
for group in (
    ["Concept", "Question", "Misconception", "PedagogicalResource", "DifficultyLevel", "Learner"],
    list(q_types.keys()),
    ["Hint", "WorkedExample"],
    ["RepresentationConcept", "RelationConcept", "OperationConcept", "MixedNumberConcept"],
):
    adc = BNode()
    g.add((adc, RDF.type, OWL.AllDisjointClasses))
    g.add((adc, OWL.members, rdf_list([FT[c] for c in group])))

# difficulty levels: enumerated class
levels = {}
for lv in ("Beginner", "Intermediate", "Advanced"):
    levels[lv] = individual(lv, "DifficultyLevel")
g.add((FT.DifficultyLevel, OWL.equivalentClass, (enum := BNode())))
g.add((enum, RDF.type, OWL.Class))
g.add((enum, OWL.oneOf, rdf_list(levels.values())))
adi = BNode()
g.add((adi, RDF.type, OWL.AllDifferent))
g.add((adi, OWL.distinctMembers, rdf_list(levels.values())))

# ---------------------------------------------------------------- TBox: object properties
obj_prop("hasPrerequisite", "Concept", "Concept", chars=[OWL.TransitiveProperty],
         comment="c1 hasPrerequisite c2: c2 must be mastered before c1. Transitive, so the "
                 "reasoner infers the full prerequisite chain.")
obj_prop("isPrerequisiteOf", "Concept", "Concept", inverse="hasPrerequisite",
         chars=[OWL.TransitiveProperty])
obj_prop("assessesConcept", "Question", "Concept", inverse=None,
         comment="The concept for which a question provides evidence.")
obj_prop("isAssessedBy", "Concept", "Question", inverse="assessesConcept")
obj_prop("hasDifficultyLevel", "TutoringEntity", "DifficultyLevel", chars=[OWL.FunctionalProperty])
obj_prop("targetsMisconception", "Question", "Misconception",
         comment="A question whose distractor pattern can reveal this misconception.")
obj_prop("hasCommonMisconception", "Concept", "Misconception")
obj_prop("isMisconceptionOf", "Misconception", "Concept", inverse="hasCommonMisconception")
obj_prop("hasHint", "Concept", "Hint")
obj_prop("hasWorkedExample", "Concept", "WorkedExample")
obj_prop("requiresKnowledgeOf", "Question", "Concept",
         comment="Inferred: assessesConcept o hasPrerequisite (property chain).")
chain = rdf_list([FT.assessesConcept, FT.hasPrerequisite])
g.add((FT.requiresKnowledgeOf, OWL.propertyChainAxiom, chain))

# ---------------------------------------------------------------- TBox: data properties
data_prop("definitionText", "Concept", XSD.string)
data_prop("curriculumOrder", "Concept", XSD.integer, functional=True)
data_prop("bktPInit", "Concept", XSD.decimal, functional=True,
          comment="Bayesian Knowledge Tracing P(L0): prior probability of mastery.")
data_prop("bktPTransit", "Concept", XSD.decimal, functional=True, comment="BKT P(T): learning rate.")
data_prop("bktPSlip", "Concept", XSD.decimal, functional=True, comment="BKT P(S): slip probability.")
data_prop("bktPGuess", "Concept", XSD.decimal, functional=True, comment="BKT P(G): guess probability.")
data_prop("questionText", "Question", XSD.string, functional=True)
data_prop("operationType", "Question", XSD.string, functional=True)
data_prop("operandA", "Question", XSD.string)
data_prop("operandB", "Question", XSD.string)
data_prop("correctAnswer", "Question", XSD.string, functional=True)
data_prop("answerForm", "Question", XSD.string, functional=True,
          comment="'any' = any equivalent fraction; 'simplest' = lowest terms; 'exact' = exact numerator/denominator; 'improper' = improper fraction.")
data_prop("difficultyScore", "Question", XSD.integer, functional=True)
data_prop("hintText", "Hint", XSD.string)
data_prop("hintOrder", "Hint", XSD.integer, functional=True)
data_prop("exampleText", "WorkedExample", XSD.string)
data_prop("misconceptionDescription", "Misconception", XSD.string)
data_prop("remediationText", "Misconception", XSD.string)
data_prop("detectionRule", "Misconception", XSD.string, functional=True,
          comment="Identifier of the diagnostic rule that predicts this misconception's wrong answer.")
data_prop("pseudonymId", "Learner", XSD.string, functional=True)

# ---------------------------------------------------------------- TBox: restrictions
subclass_restriction("Question", prop="assessesConcept", qcard=(1, FT.Concept))
subclass_restriction("Question", prop="hasDifficultyLevel", qcard=(1, FT.DifficultyLevel))
subclass_restriction("Question", prop="targetsMisconception", only=FT.Misconception)
subclass_restriction("Concept", prop="hasPrerequisite", only=FT.Concept)
subclass_restriction("FractionConcept", prop="hasHint", some=FT.Hint)
subclass_restriction("FractionConcept", prop="isAssessedBy", min_qcard=(3, FT.Question))
subclass_restriction("Misconception", prop="isMisconceptionOf", some=FT.Concept)
for qt, op in q_types.items():
    g.add((FT[qt], RDFS.comment, Literal(f"Questions whose operationType is '{op}'.", lang="en")))

# defined classes (classified by the reasoner)
defined_class("AdvancedConcept", "Concept", "hasDifficultyLevel",
              "AdvancedConcept", "Any concept whose difficulty level is Advanced.",
              value=levels["Advanced"])
defined_class("FoundationalConceptCandidate", "Concept", "isPrerequisiteOf",
              "FoundationalConceptCandidate", "Any concept that is a prerequisite of at least one other concept.",
              some=FT.Concept)
defined_class("DiagnosticQuestion", "Question", "targetsMisconception",
              "DiagnosticQuestion", "Any question able to reveal at least one misconception.",
              some=FT.Misconception)
defined_class("ChallengeQuestion", "Question", "hasDifficultyLevel",
              "ChallengeQuestion", "Any question at Advanced difficulty.",
              value=levels["Advanced"])

# ---------------------------------------------------------------- ABox: misconceptions
MISCONCEPTIONS = {
    "M_PartPart": ("Part-part confusion", "PART_PART",
                   "Writes shaded parts over unshaded parts instead of shaded parts over the whole.",
                   "The denominator counts ALL the equal parts in the whole, not just the parts that are left over. Count every part, then put the shaded parts on top."),
    "M_AdditiveEquivalence": ("Additive equivalence", "ADDITIVE_EQUIV",
                              "Adds the same number to numerator and denominator, believing this keeps the fraction equal.",
                              "Equivalent fractions come from MULTIPLYING (or dividing) top and bottom by the same number. Adding changes the size of the fraction: 1/2 is not equal to 2/3."),
    "M_IncompleteSimplification": ("Incomplete simplification", "INCOMPLETE_SIMPLIFY",
                                   "Divides by a common factor that is not the highest common factor, so the fraction is not in lowest terms.",
                                   "Your fraction is equal but can be simplified further. Find the HIGHEST common factor of the numerator and denominator, or keep dividing until no common factor other than 1 remains."),
    "M_LargerDenominator": ("Larger denominator means larger fraction", "LARGER_DENOM",
                            "Assumes a fraction with a bigger denominator is bigger, applying whole-number reasoning.",
                            "A larger denominator means the whole is cut into MORE pieces, so each piece is SMALLER. Compare using a common denominator or by picturing the pieces."),
    "M_AddAcross": ("Adding across", "ADD_ACROSS",
                    "Adds numerators together and denominators together (e.g. 1/2 + 1/3 = 2/5).",
                    "Denominators name the SIZE of the pieces; they are not added. First make the denominators the same, then add only the numerators."),
    "M_SubtractAcross": ("Subtracting across", "SUBTRACT_ACROSS",
                         "Subtracts numerators and denominators separately.",
                         "Like addition, you can only subtract pieces of the same size. Rewrite both fractions with a common denominator, then subtract the numerators only."),
    "M_DenominatorOnlyConversion": ("Converting the denominator only", "DENOM_ONLY",
                                    "Finds a common denominator but forgets to scale the numerators.",
                                    "When you multiply the denominator to make it common, you must multiply the numerator by the SAME number, otherwise the fraction changes value."),
    "M_MixedWholeAdded": ("Whole number added to numerator", "MIXED_WHOLE_ADD",
                          "Converts a mixed number by adding the whole number to the numerator (e.g. 2 1/3 = 3/3).",
                          "Each whole is worth (denominator) parts. Multiply the whole number by the denominator, then add the numerator: 2 1/3 = (2x3+1)/3 = 7/3."),
    "M_NumeratorOnlyScaling": ("Scaling the numerator only", "NUMERATOR_ONLY",
                               "Multiplies only the numerator (or only the denominator) when making an equivalent fraction.",
                               "Whatever you do to the denominator you must also do to the numerator. If 3 became 12 (x4), the numerator must also be multiplied by 4."),
}
for mid, (label, rule, desc, rem) in MISCONCEPTIONS.items():
    m = individual(mid, "Misconception", label=label)
    g.add((m, FT.detectionRule, lit(rule)))
    g.add((m, FT.misconceptionDescription, lit(desc)))
    g.add((m, FT.remediationText, lit(rem)))

# ---------------------------------------------------------------- ABox: concepts
# id: (class, label, order, level, prereqs, definition, misconceptions, (pInit,pT,pS,pG))
CONCEPTS = {
    "C_FractionMeaning": ("RepresentationConcept", "Understanding fractions", 1, "Beginner", [],
        "A fraction a/b describes a equal parts out of a whole that has been split into b equal parts. "
        "The denominator b tells you how many equal parts make the whole; the numerator a tells you how many of those parts you have.",
        ["M_PartPart"], (0.30, 0.20, 0.10, 0.20)),
    "C_EquivalentFractions": ("RepresentationConcept", "Equivalent fractions", 2, "Beginner", ["C_FractionMeaning"],
        "Equivalent fractions have the same value even though they look different, e.g. 1/2 = 2/4 = 3/6. "
        "You make an equivalent fraction by multiplying or dividing the numerator and denominator by the same non-zero number.",
        ["M_AdditiveEquivalence", "M_NumeratorOnlyScaling"], (0.20, 0.15, 0.10, 0.20)),
    "C_SimplifyingFractions": ("RepresentationConcept", "Simplifying fractions", 3, "Intermediate", ["C_EquivalentFractions"],
        "A fraction is in its simplest form (lowest terms) when the numerator and denominator have no common factor other than 1. "
        "Divide both by their highest common factor (HCF) to simplify.",
        ["M_IncompleteSimplification"], (0.20, 0.15, 0.10, 0.15)),
    "C_ComparingFractions": ("RelationConcept", "Comparing fractions", 4, "Intermediate", ["C_EquivalentFractions"],
        "To compare fractions, rewrite them with a common denominator and compare the numerators. "
        "With the same numerator, the fraction with the smaller denominator is larger because its pieces are bigger.",
        ["M_LargerDenominator"], (0.20, 0.15, 0.10, 0.30)),
    "C_AddingLikeFractions": ("OperationConcept", "Adding fractions with the same denominator", 5, "Beginner", ["C_FractionMeaning"],
        "When the denominators are the same, the pieces are the same size, so add the numerators and keep the denominator: a/c + b/c = (a+b)/c.",
        ["M_AddAcross"], (0.25, 0.20, 0.10, 0.20)),
    "C_AddingUnlikeFractions": ("OperationConcept", "Adding fractions with different denominators", 6, "Intermediate",
        ["C_EquivalentFractions", "C_AddingLikeFractions"],
        "To add fractions with different denominators, first rewrite them as equivalent fractions with a common denominator "
        "(ideally the lowest common multiple), then add the numerators and simplify the result.",
        ["M_AddAcross", "M_DenominatorOnlyConversion"], (0.15, 0.15, 0.10, 0.15)),
    "C_SubtractingUnlikeFractions": ("OperationConcept", "Subtracting fractions with different denominators", 7, "Advanced",
        ["C_AddingUnlikeFractions"],
        "Subtraction follows the same steps as addition: find a common denominator, rewrite both fractions, subtract the numerators, then simplify.",
        ["M_SubtractAcross", "M_DenominatorOnlyConversion"], (0.15, 0.15, 0.10, 0.15)),
    "C_MixedNumbers": ("MixedNumberConcept", "Mixed numbers and improper fractions", 8, "Advanced",
        ["C_SimplifyingFractions", "C_AddingUnlikeFractions"],
        "A mixed number such as 2 1/3 combines a whole number and a proper fraction. To convert it to an improper fraction, "
        "multiply the whole number by the denominator and add the numerator: 2 1/3 = 7/3.",
        ["M_MixedWholeAdded"], (0.15, 0.15, 0.10, 0.15)),
}
HINTS = {
    "C_FractionMeaning": ["Count how many equal parts the whole is split into. That number goes on the bottom.",
                          "Now count the parts the question asks about. That number goes on the top."],
    "C_EquivalentFractions": ["What do you multiply the old denominator by to get the new denominator?",
                              "Multiply the numerator by that same number."],
    "C_SimplifyingFractions": ["List the factors of the numerator and the denominator.",
                               "Divide both by the highest factor they share.",
                               "Check: do the new numerator and denominator share any factor other than 1?"],
    "C_ComparingFractions": ["Are the numerators the same? If so, the smaller denominator gives bigger pieces.",
                             "Otherwise rewrite both fractions with a common denominator and compare the numerators."],
    "C_AddingLikeFractions": ["The denominators are already the same, so the pieces are the same size.",
                              "Add only the numerators and keep the denominator. Simplify if you can."],
    "C_AddingUnlikeFractions": ["Find the lowest common multiple of the two denominators.",
                                "Rewrite each fraction with that denominator, scaling the numerators too.",
                                "Add the numerators, keep the common denominator, then simplify."],
    "C_SubtractingUnlikeFractions": ["Find a common denominator first.",
                                     "Rewrite both fractions, then subtract the second numerator from the first.",
                                     "Simplify your answer if possible."],
    "C_MixedNumbers": ["How many thirds (or quarters, etc.) are in one whole?",
                       "Multiply the whole number by the denominator, then add the numerator. Keep the same denominator."],
}
EXAMPLES = {
    "C_FractionMeaning": "A chocolate bar has 6 equal pieces and you eat 4. The whole has 6 parts (denominator = 6) and you ate 4 of them (numerator = 4), so you ate 4/6 of the bar.",
    "C_EquivalentFractions": "Find ?/15 = 2/5. 5 x 3 = 15, so multiply the numerator by 3 as well: 2 x 3 = 6. Answer: 6/15.",
    "C_SimplifyingFractions": "Simplify 18/24. HCF(18, 24) = 6. 18 / 6 = 3 and 24 / 6 = 4, so 18/24 = 3/4.",
    "C_ComparingFractions": "Which is larger, 2/3 or 3/5? Common denominator 15: 2/3 = 10/15 and 3/5 = 9/15. 10 > 9, so 2/3 is larger.",
    "C_AddingLikeFractions": "2/9 + 4/9: the pieces are ninths, so 2 ninths + 4 ninths = 6 ninths = 6/9 = 2/3.",
    "C_AddingUnlikeFractions": "1/4 + 1/6: LCM(4, 6) = 12. 1/4 = 3/12 and 1/6 = 2/12. 3/12 + 2/12 = 5/12.",
    "C_SubtractingUnlikeFractions": "5/6 - 1/4: LCM(6, 4) = 12. 5/6 = 10/12 and 1/4 = 3/12. 10/12 - 3/12 = 7/12.",
    "C_MixedNumbers": "Convert 3 2/5: 3 x 5 = 15 fifths, plus 2 fifths = 17 fifths, so 3 2/5 = 17/5.",
}
for cid, (ccls, label, order, level, prereqs, definition, mis, bkt) in CONCEPTS.items():
    c = individual(cid, ccls, label=label)
    g.add((c, FT.curriculumOrder, lit(order)))
    g.add((c, FT.hasDifficultyLevel, levels[level]))
    g.add((c, FT.definitionText, lit(definition)))
    for name, val in zip(("bktPInit", "bktPTransit", "bktPSlip", "bktPGuess"), bkt):
        g.add((c, FT[name], lit(val)))
    for p in prereqs:
        g.add((c, FT.hasPrerequisite, FT[p]))
    for m in mis:
        g.add((c, FT.hasCommonMisconception, FT[m]))
    for i, text in enumerate(HINTS[cid], start=1):
        h = individual(f"H_{cid[2:]}_{i}", "Hint", label=f"Hint {i}: {label}")
        g.add((h, FT.hintText, lit(text)))
        g.add((h, FT.hintOrder, lit(i)))
        g.add((c, FT.hasHint, h))
    we = individual(f"WE_{cid[2:]}", "WorkedExample", label=f"Worked example: {label}")
    g.add((we, FT.exampleText, lit(EXAMPLES[cid])))
    g.add((c, FT.hasWorkedExample, we))

# ---------------------------------------------------------------- ABox: questions
# (id, class, concept, op, text, A, B, answer, form, difficulty, misconceptions)
LV = {1: "Beginner", 2: "Intermediate", 3: "Advanced"}
QUESTIONS = [
    ("Q01", "IdentificationQuestion", "C_FractionMeaning", "identify", "A pizza is cut into 8 equal slices and 3 slices are eaten. What fraction of the pizza is eaten?", "3/8", "", "3/8", "exact", 1, ["M_PartPart"]),
    ("Q02", "IdentificationQuestion", "C_FractionMeaning", "identify", "A bar is split into 5 equal parts and 2 parts are shaded. What fraction is shaded?", "2/5", "", "2/5", "exact", 1, ["M_PartPart"]),
    ("Q03", "IdentificationQuestion", "C_FractionMeaning", "identify", "In a group of 10 equal-sized tiles, 7 are blue. What fraction of the tiles is blue?", "7/10", "", "7/10", "exact", 2, ["M_PartPart"]),
    ("Q04", "IdentificationQuestion", "C_FractionMeaning", "identify", "A shape has 6 equal parts and only 1 part is NOT shaded. What fraction is shaded?", "5/6", "", "5/6", "exact", 3, ["M_PartPart"]),
    ("Q05", "EquivalenceQuestion", "C_EquivalentFractions", "equivalent", "Complete the equivalent fraction: 2/3 = ?/12. Type the whole fraction.", "2/3", "12", "8/12", "exact", 1, ["M_AdditiveEquivalence", "M_NumeratorOnlyScaling"]),
    ("Q06", "EquivalenceQuestion", "C_EquivalentFractions", "equivalent", "Complete the equivalent fraction: 3/4 = ?/20. Type the whole fraction.", "3/4", "20", "15/20", "exact", 1, ["M_AdditiveEquivalence", "M_NumeratorOnlyScaling"]),
    ("Q07", "EquivalenceQuestion", "C_EquivalentFractions", "equivalent", "Complete the equivalent fraction: 5/6 = ?/18. Type the whole fraction.", "5/6", "18", "15/18", "exact", 2, ["M_AdditiveEquivalence", "M_NumeratorOnlyScaling"]),
    ("Q08", "EquivalenceQuestion", "C_EquivalentFractions", "equivalent", "Complete the equivalent fraction: 4/5 = ?/35. Type the whole fraction.", "4/5", "35", "28/35", "exact", 3, ["M_AdditiveEquivalence", "M_NumeratorOnlyScaling"]),
    ("Q09", "SimplificationQuestion", "C_SimplifyingFractions", "simplify", "Write 6/8 in its simplest form.", "6/8", "", "3/4", "simplest", 1, ["M_IncompleteSimplification"]),
    ("Q10", "SimplificationQuestion", "C_SimplifyingFractions", "simplify", "Write 12/18 in its simplest form.", "12/18", "", "2/3", "simplest", 2, ["M_IncompleteSimplification"]),
    ("Q11", "SimplificationQuestion", "C_SimplifyingFractions", "simplify", "Write 20/30 in its simplest form.", "20/30", "", "2/3", "simplest", 2, ["M_IncompleteSimplification"]),
    ("Q12", "SimplificationQuestion", "C_SimplifyingFractions", "simplify", "Write 18/24 in its simplest form.", "18/24", "", "3/4", "simplest", 2, ["M_IncompleteSimplification"]),
    ("Q13", "SimplificationQuestion", "C_SimplifyingFractions", "simplify", "Write 45/60 in its simplest form.", "45/60", "", "3/4", "simplest", 3, ["M_IncompleteSimplification"]),
    ("Q14", "ComparisonQuestion", "C_ComparingFractions", "compare", "Which fraction is larger: 1/3 or 1/5? Type the larger fraction.", "1/3", "1/5", "1/3", "exact", 1, ["M_LargerDenominator"]),
    ("Q15", "ComparisonQuestion", "C_ComparingFractions", "compare", "Which fraction is larger: 2/7 or 2/9? Type the larger fraction.", "2/7", "2/9", "2/7", "exact", 1, ["M_LargerDenominator"]),
    ("Q16", "ComparisonQuestion", "C_ComparingFractions", "compare", "Which fraction is larger: 1/2 or 4/9? Type the larger fraction.", "1/2", "4/9", "1/2", "exact", 2, ["M_LargerDenominator"]),
    ("Q17", "ComparisonQuestion", "C_ComparingFractions", "compare", "Which fraction is larger: 3/5 or 5/8? Type the larger fraction.", "3/5", "5/8", "5/8", "exact", 3, ["M_LargerDenominator"]),
    ("Q18", "AdditionQuestion", "C_AddingLikeFractions", "add", "Calculate 1/5 + 2/5.", "1/5", "2/5", "3/5", "any", 1, ["M_AddAcross"]),
    ("Q19", "AdditionQuestion", "C_AddingLikeFractions", "add", "Calculate 2/7 + 3/7.", "2/7", "3/7", "5/7", "any", 1, ["M_AddAcross"]),
    ("Q20", "AdditionQuestion", "C_AddingLikeFractions", "add", "Calculate 3/8 + 1/8. Simplify if you can.", "3/8", "1/8", "1/2", "any", 2, ["M_AddAcross"]),
    ("Q21", "AdditionQuestion", "C_AddingLikeFractions", "add", "Calculate 5/12 + 5/12. Simplify if you can.", "5/12", "5/12", "5/6", "any", 3, ["M_AddAcross"]),
    ("Q22", "AdditionQuestion", "C_AddingUnlikeFractions", "add", "Calculate 1/2 + 1/3.", "1/2", "1/3", "5/6", "any", 1, ["M_AddAcross", "M_DenominatorOnlyConversion"]),
    ("Q23", "AdditionQuestion", "C_AddingUnlikeFractions", "add", "Calculate 2/5 + 1/10. Simplify if you can.", "2/5", "1/10", "1/2", "any", 2, ["M_AddAcross", "M_DenominatorOnlyConversion"]),
    ("Q24", "AdditionQuestion", "C_AddingUnlikeFractions", "add", "Calculate 1/4 + 2/3.", "1/4", "2/3", "11/12", "any", 2, ["M_AddAcross", "M_DenominatorOnlyConversion"]),
    ("Q25", "AdditionQuestion", "C_AddingUnlikeFractions", "add", "Calculate 3/4 + 1/6.", "3/4", "1/6", "11/12", "any", 3, ["M_AddAcross", "M_DenominatorOnlyConversion"]),
    ("Q26", "SubtractionQuestion", "C_SubtractingUnlikeFractions", "subtract", "Calculate 3/4 - 1/3.", "3/4", "1/3", "5/12", "any", 1, ["M_SubtractAcross", "M_DenominatorOnlyConversion"]),
    ("Q27", "SubtractionQuestion", "C_SubtractingUnlikeFractions", "subtract", "Calculate 7/8 - 1/2.", "7/8", "1/2", "3/8", "any", 1, ["M_SubtractAcross", "M_DenominatorOnlyConversion"]),
    ("Q28", "SubtractionQuestion", "C_SubtractingUnlikeFractions", "subtract", "Calculate 5/6 - 1/4.", "5/6", "1/4", "7/12", "any", 2, ["M_SubtractAcross", "M_DenominatorOnlyConversion"]),
    ("Q29", "SubtractionQuestion", "C_SubtractingUnlikeFractions", "subtract", "Calculate 2/3 - 1/5.", "2/3", "1/5", "7/15", "any", 3, ["M_SubtractAcross", "M_DenominatorOnlyConversion"]),
    ("Q30", "MixedNumberQuestion", "C_MixedNumbers", "to_improper", "Write 2 1/3 as an improper fraction.", "2 1/3", "", "7/3", "improper", 1, ["M_MixedWholeAdded"]),
    ("Q31", "MixedNumberQuestion", "C_MixedNumbers", "to_improper", "Write 3 3/4 as an improper fraction.", "3 3/4", "", "15/4", "improper", 2, ["M_MixedWholeAdded"]),
    ("Q32", "MixedNumberQuestion", "C_MixedNumbers", "to_improper", "Write 1 5/6 as an improper fraction.", "1 5/6", "", "11/6", "improper", 2, ["M_MixedWholeAdded"]),
    ("Q33", "MixedNumberQuestion", "C_MixedNumbers", "add", "Calculate 1 1/2 + 2 1/3. You may answer as a mixed number or an improper fraction.", "1 1/2", "2 1/3", "23/6", "any", 3, []),
    ("Q34", "MixedNumberQuestion", "C_MixedNumbers", "to_improper", "Write 4 2/5 as an improper fraction.", "4 2/5", "", "22/5", "improper", 3, ["M_MixedWholeAdded"]),
]
for qid, qcls, concept, op, text, a, b, ans, form, diff, mis in QUESTIONS:
    q = individual(qid, qcls, label=f"{qid}: {text[:50]}")
    g.add((q, FT.assessesConcept, FT[concept]))
    g.add((q, FT.operationType, lit(op)))
    g.add((q, FT.questionText, lit(text)))
    g.add((q, FT.operandA, lit(a)))
    if b:
        g.add((q, FT.operandB, lit(b)))
    g.add((q, FT.correctAnswer, lit(ans)))
    g.add((q, FT.answerForm, lit(form)))
    g.add((q, FT.difficultyScore, lit(diff)))
    g.add((q, FT.hasDifficultyLevel, levels[LV[diff]]))
    for m in mis:
        g.add((q, FT.targetsMisconception, FT[m]))

if __name__ == "__main__":
    g.serialize(destination=str(OUT), format="xml")
    print(f"Wrote {OUT} with {len(g)} triples")
