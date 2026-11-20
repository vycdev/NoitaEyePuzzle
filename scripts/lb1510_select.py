"""Language-withheld nomination and exact agreement across scoring tables."""
from lo1505_common import LanguageScore, merge
from lo1505_run import both, free_pick
from lb1510_sources import pooled_model

# Fixed before any pooled archive score is computed. An acceptance test is
# inclusive; the final zero cut guarantees an abstention-only endpoint.
GRID = tuple(step / 20 for step in range(-160, 1))


def leader(case, arms, m_path, cache):
    rows = merge(arms)
    if not rows:
        return None
    model = pooled_model(case, m_path)
    scored = []
    for row in rows:
        digest = row["text_sha256"]
        if digest not in cache:
            cache[digest] = model.score(row["witness"]["plaintext"], 5)
        scored.append(row | {"S": cache[digest]})
    return max(scored, key=lambda row: row["S"])


def accept(top, cutoff):
    return top if top and top["S"] >= cutoff else None


def unanimous(nominees):
    active = {name: row for name, row in nominees.items() if row}
    if not active:
        return None, "abstain"
    if len({row["text_sha256"] for row in active.values()}) != 1:
        return None, "disagreement"
    return next(iter(active.values())), "+".join(active)


def select(case, arms, m_path, cutoff, c_cutoff):
    rows = merge(arms)
    choices = {}
    readability = {}
    for lang in ("en", "fi"):
        scorer = LanguageScore(case, lang)
        scored = scorer.scores(rows)
        choices[lang] = scorer.c1(scored)
        readability[lang] = max((row["old4"] for row in scored), default=None)
    top = leader(case, arms, m_path, {})
    m = accept(top, cutoff)
    (c, c_rule), c_top = free_pick(case, arms, c_cutoff, {})
    methods = {"A": both(choices), "C": (c, c_rule),
               "U": unanimous({"en": choices["en"][0], "fi": choices["fi"][0], "M": m})}
    return methods, dict(
        m_top={key: top[key] for key in ("S", "rank", "text_sha256")} if top else None,
        m_accepted=m is not None, c_top=c_top["lomo"] if c_top else None,
        c1={lang: dict(rule=rule, text_sha256=row["text_sha256"] if row else None)
            for lang, (row, rule) in choices.items()},
        best_legacy_scores=readability)
