"""Domain model: loads the Protégé OWL ontology, applies OWL 2 RL reasoning and answers
SPARQL queries for the tutor. All tutoring content comes from the ontology."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import owlrl
from rdflib import Graph, Namespace
from rdflib.namespace import OWL, RDF

FT = Namespace("http://www.semanticweb.org/com7032m/fraction-tutor#")
DEFAULT_OWL = Path(__file__).resolve().parent.parent / "ontology" / "fraction_tutor.owl"
PREFIXES = """
PREFIX ft:   <http://www.semanticweb.org/com7032m/fraction-tutor#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX owl:  <http://www.w3.org/2002/07/owl#>
"""


def local(uri) -> str:
    return str(uri).split("#")[-1]


@dataclass
class Concept:
    id: str
    label: str
    order: int
    level: str
    definition: str
    bkt: dict
    category: str = ""
    prerequisites: list[str] = field(default_factory=list)        # asserted (direct)
    all_prerequisites: list[str] = field(default_factory=list)    # inferred (transitive)


@dataclass
class Question:
    id: str
    concept: str
    op: str
    text: str
    a: str
    b: str
    answer: str
    form: str
    difficulty: int
    misconceptions: list[str] = field(default_factory=list)


@dataclass
class Misconception:
    id: str
    label: str
    rule: str
    description: str
    remediation: str


class OntologyService:
    def __init__(self, owl_path: Path | str = DEFAULT_OWL):
        self.path = Path(owl_path)
        self.asserted = Graph()
        self.asserted.parse(str(self.path), format="xml")
        self.graph = Graph()
        for t in self.asserted:
            self.graph.add(t)
        t0 = time.perf_counter()
        owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(self.graph)
        self.reasoning_seconds = time.perf_counter() - t0
        self._load()

    # ------------------------------------------------------------------ queries
    def query(self, sparql: str):
        return self.graph.query(PREFIXES + sparql)

    def _load(self):
        self.concepts: dict[str, Concept] = {}
        rows = self.query("""
            SELECT ?c ?label ?order ?level ?def ?pi ?pt ?ps ?pg WHERE {
              ?c a ft:FractionConcept ; rdfs:label ?label ; ft:curriculumOrder ?order ;
                 ft:hasDifficultyLevel ?level ; ft:definitionText ?def ;
                 ft:bktPInit ?pi ; ft:bktPTransit ?pt ; ft:bktPSlip ?ps ; ft:bktPGuess ?pg .
            } ORDER BY ?order""")
        for r in rows:
            cid = local(r.c)
            self.concepts[cid] = Concept(
                id=cid, label=str(r.label), order=int(r.order), level=local(r.level),
                definition=str(r["def"]),
                bkt={"p_init": float(r.pi), "p_transit": float(r.pt),
                     "p_slip": float(r.ps), "p_guess": float(r.pg)})
        for cid, c in self.concepts.items():
            # direct prerequisites come from the asserted graph; the full chain from the inferred one
            c.prerequisites = sorted(local(o) for o in self.asserted.objects(FT[cid], FT.hasPrerequisite))
            c.all_prerequisites = sorted(
                (local(o) for o in self.graph.objects(FT[cid], FT.hasPrerequisite) if o != FT[cid]),
                key=lambda x: self.concepts[x].order if x in self.concepts else 99)
            for t in self.asserted.objects(FT[cid], RDF.type):
                if t != OWL.NamedIndividual:
                    c.category = local(t)

        self.questions: dict[str, Question] = {}
        rows = self.query("""
            SELECT ?q ?c ?op ?text ?a ?b ?ans ?form ?d WHERE {
              ?q ft:assessesConcept ?c ; ft:operationType ?op ; ft:questionText ?text ;
                 ft:operandA ?a ; ft:correctAnswer ?ans ; ft:answerForm ?form ; ft:difficultyScore ?d .
              OPTIONAL { ?q ft:operandB ?b }
            } ORDER BY ?q""")
        for r in rows:
            qid = local(r.q)
            self.questions[qid] = Question(
                id=qid, concept=local(r.c), op=str(r.op), text=str(r.text), a=str(r.a),
                b=str(r.b) if r.b is not None else "", answer=str(r.ans), form=str(r.form),
                difficulty=int(r.d),
                misconceptions=sorted(local(m) for m in self.graph.objects(r.q, FT.targetsMisconception)))

        self.misconceptions: dict[str, Misconception] = {}
        for r in self.query("""
            SELECT ?m ?label ?rule ?desc ?rem WHERE {
              ?m a ft:Misconception ; rdfs:label ?label ; ft:detectionRule ?rule ;
                 ft:misconceptionDescription ?desc ; ft:remediationText ?rem . }"""):
            self.misconceptions[local(r.m)] = Misconception(
                local(r.m), str(r.label), str(r.rule), str(r.desc), str(r.rem))

    # ------------------------------------------------------------------ accessors
    def hints(self, concept_id: str) -> list[str]:
        rows = self.query(f"""
            SELECT ?text ?n WHERE {{ ft:{concept_id} ft:hasHint ?h . ?h ft:hintText ?text ; ft:hintOrder ?n . }}
            ORDER BY ?n""")
        return [str(r.text) for r in rows]

    def worked_example(self, concept_id: str) -> str:
        rows = list(self.query(f"""
            SELECT ?t WHERE {{ ft:{concept_id} ft:hasWorkedExample ?w . ?w ft:exampleText ?t . }}"""))
        return str(rows[0].t) if rows else ""

    def concept_misconceptions(self, concept_id: str) -> list[Misconception]:
        return [self.misconceptions[local(m)]
                for m in self.graph.objects(FT[concept_id], FT.hasCommonMisconception)]

    def questions_for(self, concept_id: str) -> list[Question]:
        return sorted((q for q in self.questions.values() if q.concept == concept_id),
                      key=lambda q: (q.difficulty, q.id))

    def dependents(self, concept_id: str) -> list[str]:
        """Concepts that (transitively) depend on concept_id — via the inferred inverse property."""
        return sorted((local(o) for o in self.graph.objects(FT[concept_id], FT.isPrerequisiteOf)
                       if local(o) in self.concepts and local(o) != concept_id),
                      key=lambda x: self.concepts[x].order)

    def members(self, class_name: str) -> list[str]:
        """Individuals classified into a (possibly defined) class after reasoning."""
        return sorted(local(s) for s in self.graph.subjects(RDF.type, FT[class_name]))

    def stats(self) -> dict:
        def count(q):
            return int(list(self.query(q))[0][0])
        return {
            "asserted_triples": len(self.asserted),
            "inferred_triples": len(self.graph) - len(self.asserted),
            "classes": count("SELECT (COUNT(DISTINCT ?c) AS ?n) WHERE { ?c a owl:Class . FILTER(isIRI(?c) && STRSTARTS(STR(?c), STR(ft:))) }"),
            "object_properties": count("SELECT (COUNT(DISTINCT ?p) AS ?n) WHERE { ?p a owl:ObjectProperty . FILTER(STRSTARTS(STR(?p), STR(ft:))) }"),
            "data_properties": count("SELECT (COUNT(DISTINCT ?p) AS ?n) WHERE { ?p a owl:DatatypeProperty . FILTER(STRSTARTS(STR(?p), STR(ft:))) }"),
            "individuals": count("SELECT (COUNT(DISTINCT ?i) AS ?n) WHERE { ?i a owl:NamedIndividual . }"),
            "concepts": len(self.concepts),
            "questions": len(self.questions),
            "misconceptions": len(self.misconceptions),
            "reasoning_seconds": round(self.reasoning_seconds, 2),
        }


@lru_cache(maxsize=1)
def get_ontology() -> OntologyService:
    return OntologyService()
