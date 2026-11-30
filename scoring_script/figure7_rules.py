"""
Deterministic rules used for Figure 7. 
Matching is case-insensitive and whole-word.
"""
import re


def W(p):
    return re.compile(r"\b(?:" + p + r")\b", re.I)


# Cues used by several rules
NEG = W(r"no|not|never|without|lacks?|lacking|lack of|absence of|absent|missing|insufficient(?:ly)?|fails? to|cannot|can't|isn't|aren't|doesn't|don't|none|nor|neither")
REQUEST = W(r"should|would|needs?|needed|must|requires?|required|please|unclear|unspecified|only|single|one seed|limited")
PRE_NONE = re.compile(r"\b(?:no|zero|not|without|free of|absence of|any)\s+(?:\w+\s+){0,2}$", re.I)  # just before a match

# Term lists
POS_RIGOUR = W(r"rigou?rous(?:ly)?|careful(?:ly)?|thorough(?:ly)?|meticulous(?:ly)?|well[- ]executed|well[- ]designed|carefully (?:designed|executed|controlled)")
INCONS = W(r"inconsisten(?:t|cy|cies)|contradict(?:s|ory|ion|ions)?|discrepan(?:t|cy|cies)|mismatch(?:es|ed)?|do(?:es)? not match|don't match")
REPRO = W(r"reproduc(?:e|ed|ible|ibility|ing)|replicat(?:e|ed|ion|ions|ing)|code release|release (?:the )?code|code (?:is |was )?(?:not )?(?:available|released|provided)|implementation details|hyperparameters")
STATS = W(r"seeds?|confidence intervals?|error bars?|standard (?:deviation|error)s?|variance|statistical(?:ly)? (?:significan(?:t|ce)|tests?)|significance tests?|p[- ]values?|repeated runs|multiple runs")
NOVELTY_CONCERN = W(r"incremental|(?:limited|modest|low|little|unclear|questionable) novelty|novelty (?:is|seems|appears) (?:limited|modest|incremental|unclear|low|thin)|not (?:particularly |very |especially )?novel|lacks? novelty|(?:already|previously) (?:been )?(?:proposed|shown|explored|known|studied)|not new")
THEORY = W(r"theor(?:y|ies|em|ems|etical|etically)|proofs?|lemmas?|propositions?|guarantees?")
POS_GENERIC = W(r"elegant|clean|solid|sound|correct|insightful|strong|nice|clear|useful|valuable|interesting|careful|rigou?rous|well[- ]motivated|principled|novel|good|neat")
WRITING_POS = W(r"well[- ]written|clearly written|well[- ]organi[sz]ed|(?:easy|pleasant|a pleasure) to (?:follow|read)|(?:clear|excellent|good|lucid) (?:presentation|exposition|writing)|clearly presented|well presented")
MATH_ERR = W(r"(?:math(?:ematical)?|derivation|equation|proof|algebra(?:ic)?|sign) errors?|errors? in (?:the )?(?:proof|derivation|equation)|incorrect (?:proof|derivation|equation)|(?:proof|derivation) (?:is|appears|seems) (?:incorrect|wrong|flawed)")
OVERCLAIM = W(r"overclaim(?:s|ed|ing)?|over-claim(?:s|ed|ing)?|overstat(?:e|es|ed|ing|ement)|oversell(?:s|ing)?|oversold|exaggerat(?:e|es|ed|ion)|unsupported claims?|claims? (?:are|is) (?:too strong|not supported)|stronger than (?:the )?(?:evidence|results)")


def not_preceded_by_none(rx, s):
    """True if some match of rx is not directly preceded by 'no', 'without', etc."""
    return any(not PRE_NONE.search(s[:m.start()]) for m in rx.finditer(s))


RULES = [
    ("Positively mentions care or rigour", lambda s: bool(POS_RIGOUR.search(s)) and not NEG.search(s) and not REQUEST.search(s)),
    ("Negatively mentions internal consistency", lambda s: not_preceded_by_none(INCONS, s)),
    ("Negatively mentions reproducibility", lambda s: bool(REPRO.search(s)) and bool(NEG.search(s) or REQUEST.search(s))),
    ("Negatively mentions run-to-run variability or significance testing", lambda s: bool(STATS.search(s)) and bool(NEG.search(s) or REQUEST.search(s))),
    ("Negatively mentions novelty", lambda s: bool(NOVELTY_CONCERN.search(s))),
    ("Positively mentions the theory", lambda s: bool(THEORY.search(s)) and bool(POS_GENERIC.search(s)) and not NEG.search(s) and not REQUEST.search(s)),
    ("Positively mentions the writing", lambda s: not_preceded_by_none(WRITING_POS, s) and not NEG.search(s)),
    ("Negatively mentions the math", lambda s: not_preceded_by_none(MATH_ERR, s) and not NEG.search(s) and not re.search(r"\brather than\b", s, re.I)),
    ("Negatively mentions the claims’ strength", lambda s: bool(OVERCLAIM.search(s))),
]

SENT = re.compile(r"(?<=[.!?])\s+|\n+")


def sentences(text):
    """Split a review into sentences at . ! ? and at line breaks."""
    return [s.strip() for s in SENT.split(text or "") if s.strip()]


def themes(review_text):
    """Return {theme name: True/False} for one review."""
    sents = sentences(review_text)
    return {name: any(rule(s) for s in sents) for name, rule in RULES}
