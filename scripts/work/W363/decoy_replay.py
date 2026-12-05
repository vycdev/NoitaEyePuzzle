"""Verify every decoy, source position and sealed confidence score."""

from collections import Counter
import json
import math
import time

from corpus import MODES, SECTIONS, book_bytes, digest, read_json
from decoy import CELLS, DATA, EVAL_COUNT, KINDS, N_DRAWS, SOURCES, check_frozen, stream
from decompose_replay import independent_inputs, independent_margin
from local_replay import alternate_prose, rational_probabilities, separate_key
from local_run import DATA as LOCAL
from replay import alternate_starts, alt_crop, densify, replay_book, replay_shape, reserve
from run import BULK, cell_name, pin, save, unpack, utc


def fresh_alternate():
    books = {s: replay_book(s,book_bytes(s)) for s in ("EN","FI")}
    books.update({s:alternate_prose(s) for s in ("TALES_EN","TALES_FI")})
    masks = {s:{r:bytearray(len(text)) for r,text in book.items()} for s,book in books.items()}
    for path in (BULK/"evaluator.json.gz", LOCAL/"evaluator.json.gz"):
        for record in unpack(path).values():
            s = record["source"]
            if s in masks:
                r,a,b = record["position"]
                occupied = masks[s][r]
                assert not any(occupied[a:b])
                occupied[a:b] = bytes([1])*(b-a)
    _,_,heldout = independent_inputs()
    for s in ("EN","FI"):
        for r,a,b in heldout[s]:
            assert not any(masks[s][r][a:b])
            masks[s][r][a:b] = bytes([1])*(b-a)
    windows = {}
    for s,book in books.items():
        windows[s] = []
        chapters = SECTIONS if s in ("EN","FI") else range(1,len(book)+1)
        for r in chapters:
            candidates = list(alternate_starts(r,book[r]))
            stream("draw",s,r).shuffle(candidates)
            if s in ("EN","FI"):
                quota = 8 if r <= 42 else 7
            elif s == "TALES_EN":
                quota = 4 if r <= 6 else 3
            else:
                quota = 4 if r <= 42 else 3
            windows[s].extend(reserve(candidates,masks[s],quota))
        assert len(windows[s]) == EVAL_COUNT
    return books,windows


def recursive_euler(body, randomizer):
    links = {ch: [body[i+1] for i,v in enumerate(body[:-1]) if v == ch]
             for ch in dict.fromkeys(body[:-1])}
    for neighbors in links.values():
        randomizer.shuffle(neighbors)
    reversed_path = []

    def trace(v):
        while links.get(v):
            trace(links[v].pop())
        reversed_path.append(v)

    trace(body[0])
    assert not any(links.values())
    return "".join(reversed(reversed_path))


def check():
    began = time.monotonic()
    check_frozen()
    pre = read_json(DATA/"prepare.json")
    seal = read_json(DATA/"seal.json")
    assert pin(DATA/"anonymous.json.gz") == pre["anonymous"]
    assert pin(DATA/"predictions.json.gz") == seal["predictions"]
    assert pin(LOCAL/"evaluator.json.gz") == pre["earlier_truth"]
    assert pin(LOCAL/"seal.json") == seal["source_seal"]
    books, positions = fresh_alternate()
    samples = unpack(DATA/"anonymous.json.gz")
    predictions = unpack(DATA/"predictions.json.gz")
    counts = unpack(LOCAL/"counts.json.gz")
    fits = read_json(LOCAL/"calibration.json")["fits"]
    local = {mode:[
        rational_probabilities(Counter({bytes.fromhex(k):n for k,n in table}))
        for table in counts["local"][mode]] for mode in MODES}
    repertories = {s:{mode:sorted({ch for text in book.values() for ch in text
                                  if ch.isalpha() or mode=="spaced"})
                      for mode in MODES} for s,book in books.items()}
    ticket_order = [(s,i) for s in SOURCES for i in range(EVAL_COUNT)]
    stream("tickets").shuffle(ticket_order)
    confirmed = {}
    maximum = 0.0
    invariants = Counter()
    for mode,width in CELLS:
        key = cell_name(mode,width)
        bets = [list(map(dict,bank)) for bank in counts["baseline"][key]["pooled"]]
        values = {}
        fit = fits[key]
        lower,upper = seal["frozen_thresholds"][key]
        for j,(source,index) in enumerate(ticket_order):
            name = str(j)
            section,lo,hi = positions[source][index]
            body = alt_crop(books[source][section],lo,hi,mode,width)
            confirmed.setdefault(name,dict(source=source,index=index,position=[section,lo,hi]))
            reference = predictions[name][key]

            def replay_row(text,packet,expected,kind,rep):
                nonlocal maximum
                alphabet = repertories[source][mode]
                labels = stream("names",source,index,key,kind,rep).sample(range(1,65),len(alphabet))
                inverse = dict(zip(labels,alphabet))
                assert packet[0] == 0 and "".join(inverse[ch] for ch in packet[1:]) == text
                h = 0.0
                for i in range(1,len(text)):
                    token = separate_key(text[max(0,i-7):i+1])
                    if token not in values:
                        values[token] = math.log(local[mode][1](token) / local[mode][0](token))
                    h += values[token]
                base = independent_margin(densify(replay_shape(text)),bets)
                deviations = [(z-avg)/sd for z,avg,sd in zip((h,base),fit["center"],fit["spread"])]
                comparison = fit["beta"][0] + sum(x*c for x,c in zip(deviations,fit["beta"][1:]))
                maximum = max(maximum,abs(comparison-expected[0]))
                assert abs(comparison-expected[0]) < 1e-10
                assert int(comparison-upper > 1e-12)-int(lower-comparison > 1e-12) == expected[1]
                invariants[kind] += 1

            metadata = samples[name][key]
            replay_row(body, metadata["natural"], reference["natural"],"natural",0)
            for kind in KINDS:
                for rep,(frame,score) in enumerate(zip(metadata["controls"][kind],reference["decoys"][kind])):
                    randomizer = stream("order",source,index,key,kind,rep)
                    if kind=="euler":
                        decoy = recursive_euler(body,randomizer)
                        assert body[0] == decoy[0] and body[-1] == decoy[-1]
                        assert Counter(body[i:i+2] for i in range(width-1)) == Counter(
                            decoy[i:i+2] for i in range(width-1))
                    else:
                        permutation = list(range(width))
                        randomizer.shuffle(permutation)
                        decoy = "".join(body[i] for i in permutation)
                    assert Counter(body) == Counter(decoy)
                    assert score[2] == (separate_key(body) != separate_key(decoy))
                    replay_row(decoy,frame,score,kind,rep)
    assert invariants == {"natural":len(SOURCES)*EVAL_COUNT*len(CELLS),
                          **{k:len(SOURCES)*EVAL_COUNT*len(CELLS)*N_DRAWS for k in KINDS}}
    answer = json.dumps(confirmed,ensure_ascii=False,separators=(",",":"),allow_nan=False)
    save(DATA/"replay.json",dict(utc=utc(),seconds=time.monotonic()-began,counts=invariants,
                                 max_absolute_error=maximum,seal=pin(DATA/"seal.json"),
                                 evaluator_payload_sha256=digest(answer.encode())))


if __name__=="__main__":
    check()
