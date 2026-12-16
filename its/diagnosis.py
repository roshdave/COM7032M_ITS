"""Answer checking and misconception diagnosis (bug-library approach).

Each misconception in the ontology names a detection rule. A rule predicts the wrong
answer a learner holding that misconception would give; if the learner's answer equals the
prediction (and the prediction differs from the correct answer), the misconception is diagnosed.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction
from math import gcd, lcm

_MIXED = re.compile(r"^\s*(-?\d+)\s+(\d+)\s*/\s*(\d+)\s*$")
_FRAC = re.compile(r"^\s*(-?\d+)\s*/\s*(-?\d+)\s*$")
_INT = re.compile(r"^\s*(-?\d+)\s*$")


@dataclass(frozen=True)
class Parsed:
    """A learner answer keeping its written form (numerator/denominator are NOT reduced)."""
    num: int
    den: int
    mixed: bool = False

    @property
    def value(self) -> Fraction:
        return Fraction(self.num, self.den)


def parse(text: str) -> Parsed | None:
    """Parse '3/4', '2 1/3' or '5'. Returns None for invalid input (incl. zero denominators)."""
    if text is None:
        return None
    text = text.strip().replace("⁄", "/")
    if m := _MIXED.match(text):
        w, n, d = map(int, m.groups())
        if d == 0:
            return None
        sign = -1 if w < 0 else 1
        return Parsed(sign * (abs(w) * d + n), d, mixed=True)
    if m := _FRAC.match(text):
        n, d = map(int, m.groups())
        if d == 0:
            return None
        return Parsed(n, d)
    if m := _INT.match(text):
        return Parsed(int(m.group(1)), 1)
    return None


def _p(s: str) -> Parsed:
    p = parse(s)
    if p is None:
        raise ValueError(f"Invalid operand in ontology: {s!r}")
    return p


def is_simplest(p: Parsed) -> bool:
    return gcd(abs(p.num), p.den) == 1


@dataclass
class CheckResult:
    correct: bool
    valid: bool
    message: str
    value_correct: bool = False


def check_answer(q, answer_text: str) -> CheckResult:
    """Check a learner answer against an ontology Question (see ontology answerForm)."""
    ans = parse(answer_text)
    if ans is None:
        return CheckResult(False, False, "Please enter a fraction such as 3/4, or a mixed number such as 1 1/2.")
    target = _p(q.answer)
    same_value = ans.value == target.value
    if q.form == "exact":
        ok = (ans.num, ans.den) == (target.num, target.den) and not ans.mixed
        if same_value and not ok:
            return CheckResult(False, True,
                               f"That has the right value, but the question asks for exactly {q.answer}.", True)
        return CheckResult(ok, True, "Correct!" if ok else "Not quite.", same_value)
    if q.form == "simplest":
        if same_value and is_simplest(ans) and not ans.mixed:
            return CheckResult(True, True, "Correct, and fully simplified!", True)
        return CheckResult(False, True, "Not quite.", same_value)
    if q.form == "improper":
        ok = same_value and not ans.mixed and ans.den == target.den
        return CheckResult(ok, True, "Correct!" if ok else "Not quite.", same_value)
    # 'any': any equivalent value is accepted
    if same_value:
        msg = "Correct!"
        if not ans.mixed and not is_simplest(ans):
            v = ans.value
            msg = f"Correct! Tip: {ans.num}/{ans.den} simplifies to {v.numerator}/{v.denominator}."
        return CheckResult(True, True, msg, True)
    return CheckResult(False, True, "Not quite.", False)


# ---------------------------------------------------------------- bug library
def _pred_part_part(q):
    a = _p(q.a)
    if a.den - a.num <= 0:
        return []
    return [(a.num, a.den - a.num)]


def _pred_additive_equiv(q):
    a, target_den = _p(q.a), int(q.b)
    return [(a.num + (target_den - a.den), target_den)]


def _pred_numerator_only(q):
    a, target_den = _p(q.a), int(q.b)
    k = target_den // a.den
    return [(a.num, target_den), (a.num * k, a.den)]


def _pred_add_across(q):
    a, b = _p(q.a), _p(q.b)
    return [(a.num + b.num, a.den + b.den)]


def _pred_sub_across(q):
    a, b = _p(q.a), _p(q.b)
    if a.den - b.den == 0:
        return []
    return [(a.num - b.num, a.den - b.den)]


def _pred_denom_only(q):
    a, b = _p(q.a), _p(q.b)
    if a.den == b.den:
        return []
    m = lcm(a.den, b.den)
    n = a.num + b.num if q.op == "add" else a.num - b.num
    return [(n, m)]


def _pred_larger_denom(q):
    a, b = _p(q.a), _p(q.b)
    if a.den == b.den:
        return []
    bigger = a if a.den > b.den else b
    return [(bigger.num, bigger.den)]


def _pred_mixed_whole_add(q):
    m = _MIXED.match(q.a)
    if not m:
        return []
    w, n, d = map(int, m.groups())
    return [(w + n, d)]


PREDICTORS = {
    "PART_PART": _pred_part_part,
    "ADDITIVE_EQUIV": _pred_additive_equiv,
    "NUMERATOR_ONLY": _pred_numerator_only,
    "ADD_ACROSS": _pred_add_across,
    "SUBTRACT_ACROSS": _pred_sub_across,
    "DENOM_ONLY": _pred_denom_only,
    "LARGER_DENOM": _pred_larger_denom,
    "MIXED_WHOLE_ADD": _pred_mixed_whole_add,
}


def diagnose(q, answer_text: str, misconceptions: dict) -> list:
    """Return the ontology Misconception objects consistent with a wrong answer."""
    ans = parse(answer_text)
    if ans is None:
        return []
    target = _p(q.answer).value
    found = []
    for mid in q.misconceptions:
        m = misconceptions.get(mid)
        if m is None:
            continue
        if m.rule == "INCOMPLETE_SIMPLIFY":
            if ans.value == target and not is_simplest(ans) and (ans.num, ans.den) != (_p(q.a).num, _p(q.a).den):
                found.append(m)
            continue
        predictor = PREDICTORS.get(m.rule)
        if predictor is None:
            continue
        for num, den in predictor(q):
            if den == 0:
                continue
            predicted = Fraction(num, den)
            if predicted == target:
                continue  # the misconception would not produce an error here
            # match the exact written form, or the same value for operations where learners may simplify
            if (ans.num, ans.den) == (num, den) or (q.op in ("add", "subtract") and ans.value == predicted):
                found.append(m)
                break
    return found
