"""Frozen local model at all lengths 25–50 on common held-out roots."""

from collections import Counter
import gzip
import json
import math
from pathlib import Path
import random
import sys
import time

from corpus import MODES, digest, read_json
from decoy import DATA as DECOY, EVAL_COUNT, SOURCES, stream as decoy_rng
from decoy_replay import fresh_alternate
from evaluate import N_BOOT, N_LABEL, outcome, quantile, success_units, three_quantiles
from local_replay import rational_probabilities, separate_key
from local_run import DATA as LOCAL
from local_shape import LocalModel, canonical, local_log_table, score_local
from model import predict
from replay import alt_crop
from run import BULK, NOTE, RESULTS, cell_name, pack, pin, save, unpack, utc


DATA = BULK / "ladder"
HERE = Path(__file__).resolve().parent
WIDTHS = range(25,51)
N_SHUFFLES = 4
CELLS = tuple((mode,width) for mode in MODES for width in WIDTHS)
NAMES = tuple(cell_name(*cell) for cell in CELLS)
METHODS = ("local","distinct")


def stream(*items):
    return random.Random(":".join(map(str,("20261205:W363:ladder",)+items)))


def freeze():
    DATA.mkdir()
    with (DATA/"protocol.md").open("xb") as file:
        file.write(NOTE.read_bytes())
    dependencies = ("corpus.py", "run.py", "model.py", "evaluate.py", "local_shape.py", "local_replay.py",
                    "local_run.py","decoy.py","decoy_replay.py","ladder.py")
    save(DATA/"freeze.json",dict(utc=utc(),protocol=pin(DATA/"protocol.md"),
                                code={name:pin(HERE/name) for name in dependencies}))


def check_frozen():
    manifest = read_json(DATA/"freeze.json")
    assert pin(DATA/"protocol.md") == manifest["protocol"]
    for script,meta in manifest["code"].items():
        assert pin(HERE/script) == meta
    return manifest


def frequencies(training, mode):
    output = []
    for source in ("EN","FI"):
        bank = {width:Counter() for width in WIDTHS}
        for window in training[source][f"{mode}-50"]:
            present = set()
            for length,ch in enumerate(window,1):
                present.add(ch)
                if length in bank:
                    bank[length][len(present)] += 1
        output.append(bank)
    return output


def distinct_score(count, width, banks):
    en,fi = [table[width] for table in banks]
    return math.log(((fi[count]+1)*(sum(en.values())+width)) /
                    ((en[count]+1)*(sum(fi.values())+width)))


def source_inputs():
    verified = read_json(DECOY/"prepare.json")
    local_seal = read_json(LOCAL/"seal.json")
    local = unpack(LOCAL/"counts.json.gz")
    assert pin(LOCAL/"counts.json.gz") == local_seal["outputs"]["counts.json.gz"]
    assert pin(DECOY/"anonymous.json.gz") == verified["anonymous"]
    return unpack(LOCAL/"pool_train.json.gz"), local["local"], unpack(DECOY/"anonymous.json.gz")


def predict_all():
    began = time.monotonic()
    check_frozen()
    train, fitted, test = source_inputs()
    via_model = {mode:local_log_table([LocalModel(Counter({bytes.fromhex(k):n for k,n in bank}))
                                     for bank in fitted[mode]]) for mode in MODES}
    distinct = {mode:frequencies(train,mode) for mode in MODES}
    answers = {}
    for ticket, cells in test.items():
        answers[ticket] = {}
        for mode in MODES:
            marker,*body = cells[f"{mode}-50"]["natural"]
            assert marker==0 and len(body)==50 and all(0<ch<=64 for ch in body)
            increments = [via_model[mode](canonical(body[max(0,i-7):i+1])) for i in range(1,len(body))]
            for width in WIDTHS:
                name = cell_name(mode,width)
                fragment = body[:width]
                number = len(set(fragment))
                d = distinct_score(number,width,distinct[mode])
                primary = math.fsum(increments[:width-1])
                randomizer = stream("shuffle",ticket,name)
                controls = []
                for _ in range(N_SHUFFLES):
                    decoy = fragment.copy()
                    randomizer.shuffle(decoy)
                    assert len(set(decoy)) == number
                    controls.append(score_local(decoy,via_model[mode]))
                answers[ticket][name] = dict(margins=[primary,d], count=number,
                                            calls=[predict(primary),predict(d)], shuffle=controls)
    pack(DATA/"predictions.json.gz",answers)
    save(DATA/"seal.json",dict(utc=utc(),seconds=time.monotonic()-began,
                              predictions=pin(DATA/"predictions.json.gz"),
                              inputs={"prefix_frames":pin(DECOY/"anonymous.json.gz"),
                                      "training_frames":pin(LOCAL/"pool_train.json.gz"),
                                      "local_tables":pin(LOCAL/"counts.json.gz")}))


def replay():
    began = time.monotonic()
    check_frozen()
    sealed = read_json(DATA/"seal.json")
    assert pin(DATA/"predictions.json.gz") == sealed["predictions"]
    original = unpack(DATA/"predictions.json.gz")
    train, fitted, packets = source_inputs()
    books, positions = fresh_alternate()
    order = [(s,i) for s in SOURCES for i in range(EVAL_COUNT)]
    decoy_rng("tickets").shuffle(order)
    expected_answers = {}
    natural, shuffles, max_delta = 0,0,0.
    for mode in MODES:
        reference = [rational_probabilities(Counter({bytes.fromhex(k):n for k,n in table}))
                     for table in fitted[mode]]
        f = {width:[
            Counter(len({ch for ch in row[:width]}) for row in train[s][f"{mode}-50"])
            for s in ("EN","FI")] for width in WIDTHS}
        alphabet_by_source = {
            s:sorted({ch for text in book.values() for ch in text if mode=="spaced" or ch.isalpha()})
            for s,book in books.items()
        }
        local_scores = {}

        def step(substring):
            key = separate_key(substring)
            if key not in local_scores:
                local_scores[key] = math.log(reference[1](key) / reference[0](key))
            return local_scores[key]

        def validate(expected,value):
            nonlocal max_delta
            error = abs(expected-value)
            max_delta = max(max_delta,error)
            assert error < 1e-10
            assert (int(expected>1e-12)-int(expected< -1e-12)) == (int(value>1e-12)-int(value< -1e-12))

        for ticket,(source,index) in enumerate(order):
            name = str(ticket)
            section,lo,hi = positions[source][index]
            body = alt_crop(books[source][section],lo,hi,mode,50)
            expected_answers.setdefault(name,dict(source=source,index=index,position=[section,lo,hi]))
            alphabet = alphabet_by_source[source]
            lab = decoy_rng("names",source,index,f"{mode}-50","natural",0).sample(range(1,65),len(alphabet))
            inverse = dict(zip(lab,alphabet))
            marker,*suffix = packets[name][f"{mode}-50"]["natural"]
            assert marker==0 and "".join(inverse[ch] for ch in suffix)==body
            prefix = [0.,0.]
            for stop in range(2,51):
                prefix.append(prefix[-1] + step(body[max(0,stop-8):stop]))
            for width in WIDTHS:
                key = cell_name(mode,width)
                row = original[name][key]
                reduced = body[:width]
                unique = len(Counter(reduced))
                assert unique==row["count"]
                terms = [(table[unique]+1)/(sum(table.values())+width) for table in f[width]]
                expected = [prefix[width], math.log(terms[1]/terms[0])]
                for i,(expected_score,actual) in enumerate(zip(expected,row["margins"])):
                    validate(expected_score,actual)
                    assert row["calls"][i]==int(expected_score>1e-12)-int(expected_score< -1e-12)
                natural += 1
                randomizer = stream("shuffle",name,key)
                for score in row["shuffle"]:
                    reorder = list(range(width))
                    randomizer.shuffle(reorder)
                    perm = "".join(reduced[i] for i in reorder)
                    assert Counter(perm)==Counter(reduced)
                    validate(sum(step(perm[max(0,i-7):i+1]) for i in range(1,width)),score)
                    shuffles += 1
    answer = json.dumps(expected_answers,ensure_ascii=False,separators=(",",":"),allow_nan=False)
    save(DATA/"replay.json",dict(utc=utc(),seconds=time.monotonic()-began,natural=natural,
                                 histogram=shuffles,max_margin_error=max_delta,seal=pin(DATA/"seal.json"),
                                 evaluator_payload_sha256=digest(answer.encode())))


def evaluate_arm(book_by_source, sources, use_bootstrap):
    group_indices = sorted({section for section,_ in book_by_source[sources[0]]})
    groups = {r:[] for r in group_indices}
    for (number,en),(other_number,fi) in zip(*(book_by_source[s] for s in sources)):
        if use_bootstrap:
            assert number==other_number
        groups[number].append((en,fi))
    names_methods = [(name,method) for name in NAMES for method in METHODS]
    totals = {}
    for name in NAMES:
        for i, method in enumerate(METHODS):
            totals[name,method] = [
                sum(2+fi[name]["calls"][i]-en[name]["calls"][i] for en,fi in group)
                for group in groups.values()
            ]
    sizes = [4*len(groups[r]) for r in group_indices]
    points = {}
    scores = {}
    for i,source in enumerate(sources):
        scores[source] = {
            name:{method:outcome([row[name]["calls"][m] for _,row in book_by_source[source]],
                                 "EN" if i==0 else "FI")
                  for m,method in enumerate(METHODS)} for name in NAMES}
    for name in NAMES:
        points[name] = {m:sum(scores[s][name][m]["accuracy"] for s in sources)/2 for m in METHODS}

    sums = {}
    if use_bootstrap:
        randomizer = stream("bootstrap")
        samples = []
        for _ in range(N_BOOT):
            load = Counter(randomizer.randrange(len(group_indices)) for _ in group_indices)
            denominator = sum(weights*sizes[i] for i,weights in load.items())
            samples.append((list(load.items()),denominator))
        for endpoint,blocks in totals.items():
            series = [sum(w*blocks[i] for i,w in counts)/denominator for counts,denominator in samples]
            sums[endpoint] = dict(pointwise=three_quantiles(series),adjusted_lower=quantile(series,.05/len(NAMES)))

    rng = stream("label",len(group_indices))
    null = {endpoint:[] for endpoint in names_methods}
    for _ in range(N_LABEL):
        signs = [rng.choice((-1,1)) for _ in group_indices]
        for endpoint,blocks in totals.items():
            diff = sum(sign*(n-(size//2)) for sign,n,size in zip(signs,blocks,sizes))
            null[endpoint].append((2*EVAL_COUNT+diff)/(4*EVAL_COUNT))
    maxima = {method:[max(null[name,method][idx] for name in NAMES) for idx in range(N_LABEL)]
              for method in METHODS}
    summary = {}
    for name in NAMES:
        permutations = []
        for rep in range(N_SHUFFLES):
            units = sum(success_units(predict(row[name]["shuffle"][rep]),"EN" if i==0 else "FI")
                        for i,s in enumerate(sources) for _,row in book_by_source[s])
            permutations.append(units/(4*EVAL_COUNT))
        summary[name] = {
            "accuracy":points[name],
            "per_source":{s:scores[s][name] for s in sources},
            "histogram":permutations,
            "bootstrap":{m:sums[name,m] for m in METHODS} if use_bootstrap else None,
            "block_label_null":{m:{
                "quantiles":three_quantiles(null[name,m]),
                "inclusive_tail":(1+sum(value>=points[name][m]-1e-14 for value in maxima[m]))/(1+N_LABEL),
            } for m in METHODS},
        }
        if use_bootstrap:
            summary[name]["passes"] = (points[name]["local"]>=.85 and points[name]["local"]-points[name]["distinct"]>=.05
                                       and sums[name,"local"]["adjusted_lower"]>.75)
    return summary


def evaluate():
    began = time.monotonic()
    frozen = check_frozen()
    sealed = read_json(DATA/"seal.json")
    receipt = read_json(DATA/"replay.json")
    target = DECOY/"evaluator.json.gz"
    assert pin(target) == read_json(DECOY/"prepare.json")["evaluator"]
    assert pin(DATA/"predictions.json.gz") == sealed["predictions"]
    assert pin(DATA/"seal.json") == receipt["seal"]
    assert digest(gzip.decompress(target.read_bytes())) == receipt["evaluator_payload_sha256"]
    labels,scores = unpack(target),unpack(DATA/"predictions.json.gz")
    rows = {s:{} for s in SOURCES}
    for name,record in labels.items():
        rows[record["source"]][record["index"]] = (record["position"][0],scores[name])
    data = {s:[entries[i] for i in range(EVAL_COUNT)] for s,entries in rows.items()}
    epics = evaluate_arm(data,("EN","FI"),True)
    tales = evaluate_arm(data,("TALES_EN","TALES_FI"),False)
    first, sustained = {},{}
    for mode in MODES:
        qualifies = {n for n in WIDTHS if epics[cell_name(mode,n)]["passes"]}
        first[mode] = min(qualifies) if qualifies else None
        sustained[mode] = next((width for width in WIDTHS if {width,width+1,width+2} <= qualifies),None)
    save(RESULTS/"ladder.json",dict(reveal_utc=utc(),seconds={"score":sealed["seconds"],"replay":receipt["seconds"],
                                                            "evaluate":time.monotonic()-began},
                                  menu=NAMES, first=first,sustained=sustained,
                                  epics=epics,tales=tales,pre_reveal=dict(freeze=frozen,seal=sealed,replay=receipt)))


if __name__=="__main__":
    {"freeze":freeze,"score":predict_all,"replay":replay,"evaluate":evaluate}[sys.argv[1]]()
