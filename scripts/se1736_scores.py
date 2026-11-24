"""Report cheap pre-read scores on the stored synthetic proposals."""

from collections import Counter
from math import log
from statistics import mean

from ft1578_runtime import ROOT, environment, free_disk, read, utc, write
from se1731_panel import DEFAULT_ORDER, PROTOCOL, checked, confirm_pushed, publish
from se1736_grade import decision, pair, selection
from sd1716_packets import source_info
from se1736_session import HARD_SECONDS, remaining
from ss1686_moves import prefix_hits

OUT = ROOT / "results/portv6_83_1736_20261124"
WORK = ROOT / "generated/portv6_83_1736"


def checkpoint(label, **fields):
    left = remaining()
    assert left > 0
    write(OUT / f"{label}.json", dict(utc=utc(), awake_seconds=round(HARD_SECONDS - left, 3),
                                    remaining_awake_seconds=round(left, 3), **fields))


def language_model(path):
    source, spec = source_info(path)
    letters = [26 if x == " " else ord(x) - 97 for x in source]
    assert min(letters) == 0 and max(letters) == 26
    grams = Counter(zip(letters, letters[1:], letters[2:], letters[3:]))
    contexts = Counter()
    for gram, count in grams.items():
        contexts[gram[:3]] += count
    return grams, contexts, spec


def hidden(data, guess, model):
    """Follow each known prefix and continue until a glyph has no reader."""
    n = data["n"]
    readers = {site: x for x, site in enumerate(data["sites"])}
    pulls = [[(old + 1) % n for old in row] for row in guess["T"]]
    grams, contexts, _ = model
    lengths, logs = [], []
    for crib, cipher in zip(data["crib"], data["ciphertext"], strict=True):
        deck, decoded, count = list(guess["q"]), [], 0
        for known, glyph in zip(crib, cipher, strict=True):
            if known is None:
                x = readers.get(deck.index(glyph))
                if x is None:
                    break
                assert len(decoded) >= 3
                gram = tuple(decoded[-3:] + [x])
                logs.append(log((1 + grams[gram]) / (27 + contexts[gram[:3]])))
                count += 1
            else:
                x = known
            decoded.append(x)
            deck = [deck[i] for i in pulls[x]]
        lengths.append(count)
    hidden_total = sum(x is None for crib in data["crib"] for x in crib)
    assert len(logs) == sum(lengths)
    return dict(hidden_lengths=lengths, hidden_readable_positions=len(logs), hidden_total=hidden_total,
                mean_hidden_logp=mean(logs) if logs else None,
                hidden_excess_vs_uniform_per_position=sum(x + log(27) for x in logs) / hidden_total)


def run():
    free_disk()
    confirm_pushed(OUT / "PORT_STATUS.json")
    checkpoint("PRE_READ_START", status="RUNNING")
    sources = read(PROTOCOL)["draw"]["source_pins"]
    models = {tag: language_model(checked(spec)) for tag, spec in sources.items()}
    rows = {}
    for tag in DEFAULT_ORDER:
        receipt = decision(tag)
        chos = selection(tag)
        data, guess = read(pair(tag)[0]), read(checked(chos["proposal"]))
        matches = prefix_hits(data, guess)
        assert matches == guess["prefix_hits"] == receipt["supplied_replay"]
        rows[tag] = dict(supplied_replay=matches, archived_loss=receipt["archived_loss"],
                         **hidden(data, guess, models[tag[:2]]))
    measures = ("supplied_replay", "archived_loss", "hidden_readable_positions", "mean_hidden_logp",
                "hidden_excess_vs_uniform_per_position")
    comparisons = {}
    for metric in measures:
        plants = [row[metric] for tag, row in rows.items() if not tag.endswith("-shuffle")]
        nulls = [row[metric] for tag, row in rows.items() if tag.endswith("-shuffle")]
        direction = None
        if None not in (*plants, *nulls):
            if min(plants) > max(nulls):
                direction = "higher"
            elif max(plants) < min(nulls):
                direction = "lower"
        comparisons[metric] = dict(plant_min_max=[min(plants), max(plants)] if None not in plants else None,
                                   shuffle_min_max=[min(nulls), max(nulls)] if None not in nulls else None,
                                   strict_separation=direction)
    checkpoint("PRE_READ", status="COMPLETE", scores=rows, comparisons=comparisons,
               evaluator_opens=0, reader_launches=0,
               sources={tag: model[-1] for tag, model in models.items()},
               scope="Retrospective comparison on six synthetic packets. Each physical run is conditioned "
               "on following the supplied letters even where the frozen proposal emits a wrong glyph. "
               "The four-gram score includes up to three supplied letters as context, scores only hidden "
               "letters read before the first impossible glyph in each message, and uses add-one smoothing.")
    publish("Record cheap pre-read comparisons for the sealed 83-card panel",
            [ROOT / "scripts/se1736_scores.py", OUT / "PRE_READ_START.json", OUT / "PRE_READ.json"])


if __name__ == "__main__":
    environment(WORK / "tmp")
    run()
