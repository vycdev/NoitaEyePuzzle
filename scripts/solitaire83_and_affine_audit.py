"""Bounded, literal three-joker Solitaire83 screen and affine premise audit.

No unknown-key recovery. prepare never opens Eye data. Generated transcripts are
ignored; compact receipts retain settings, controls, counters and provenance.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/solitaire83_and_affine_audit_20261023"
GEN = OUT / "generated"
EYE = "data/derived/messages.json"
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
DEADLINE = datetime(2026, 10, 23, 13, 19, 59, tzinfo=timezone.utc)
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALPHABETS = {"EN27": AZ + " ", "FI30": AZ + "\u00c5\u00c4\u00d6 "}
KEYS = {"factory": "", "altar_phrase": "ABADMAGICCARDTRICK",
        "altar_alphabet": "ABDMGICRTKEFHJLNOPQSUVWXYZ",
        "NOITA": "NOITA", "SAMPO": "SAMPO", "KALEVALA": "KALEVALA", "LOUHI": "LOUHI"}
VARIANTS = ("gap", "skip", "gap_cipher_feedback", "gap_plain_feedback")
FRAMES = {"full": 0, "c0_metadata": 1, "body16": 16}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def save(name, value):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=True, indent=2) + "\n", encoding="utf8", newline="\n")


def load(name):
    return json.loads((OUT / name).read_bytes())


def check_time():
    if datetime.now(timezone.utc) >= DEADLINE:
        raise RuntimeError("Task deadline: stop and preserve incomplete scope")


def mixed(key, alphabet):
    return "".join(dict.fromkeys(c for c in key + alphabet if c in alphabet))


class Solitaire83:
    """80 suit cards 1..80, distinct jokers 81/82/83, all counted as 82.

    Rank/suit value = rank + 20*suit, rank1..20, suit0..3. Top index zero.
    Joker count82 makes a joker-bottom count cut the identity, as in Solitaire54.
    Outer triple cut encloses ALL three jokers. Every successful draw rejects
    all three jokers and returns an ordinary physical value1..80, unchanged.
    """
    def __init__(self, key="", deck=None):
        self.deck = list(range(1, 84)) if deck is None else list(deck)
        assert sorted(self.deck) == list(range(1, 84))
        self.rounds = self.rejects = 0
        for ch in key:
            self.round()
            self.cut(AZ.index(ch) + 1)

    def move(self, card, steps):
        for _ in range(steps):
            i = self.deck.index(card)
            self.deck.pop(i)
            self.deck.insert(1 if i == 82 else i + 1, card)

    def cut(self, n):
        assert 0 <= n <= 82
        self.deck = self.deck[n:82] + self.deck[:n] + self.deck[82:]

    @staticmethod
    def count(card):
        return card if card <= 80 else 82

    def round(self):
        for card, steps in ((81, 1), (82, 2), (83, 3)):
            self.move(card, steps)
        js = [self.deck.index(j) for j in (81, 82, 83)]
        a, b = min(js), max(js)
        self.deck = self.deck[b+1:] + self.deck[a:b+1] + self.deck[:a]
        self.cut(self.count(self.deck[-1]))
        self.rounds += 1

    def draw(self, cap=1000):
        for _ in range(cap):
            self.round()
            card = self.deck[self.count(self.deck[0])]
            if card <= 80:
                return card
            self.rejects += 1
        raise RuntimeError("1000-round joker rejection cap; UNKNOWN")


def crypt(data, key, variant, decrypt=False, previous=0, traces=False):
    """The carrier has82 numeric slots, only27/30 are ordinary plaintext.

    draw v gives k=v-1. gap: c=prev+1+(p+k)%82 mod83.
    skip: q=(p+k)%82; c=q+[q>=prev]. Both exclude prev bijectively.
    Feedback occurs only AFTER output, by an extra bottom-preserving count cut.
    All physical card IDs and wire labels are fixed; no fitted relabelling.
    """
    g = Solitaire83(key)
    out, states = [], []
    for value in data:
        k = g.draw() - 1
        if decrypt:
            c = value
            if c == previous:
                # This entire stream is outside the nonhold channel. No repair.
                return out + [None] * (len(data)-len(out)), states, g
            q = c - int(c > previous) if variant == "skip" else (c-previous-1) % 83
            p = (q-k) % 82
        else:
            p = value
            assert 0 <= p < 82
            q = (p+k) % 82
            c = q + int(q >= previous) if variant == "skip" else (previous+1+q) % 83
        assert c != previous
        out.append(p if decrypt else c)
        if variant == "gap_cipher_feedback":
            g.cut(c)  # label0 => no cut; label82 => equivalent no-op cut
        elif variant == "gap_plain_feedback":
            g.cut(p+1)
        previous = c
        if traces:
            states.append(g.deck[:])
    return out, states, g


def oracle_round(deck):
    """Independent list-splice joker move and explicit three-packet cut."""
    d = deck[:]
    for joker, steps in ((81, 1), (82, 2), (83, 3)):
        old = d.index(joker)
        target = ((old-1+steps) % 82)+1
        d.remove(joker)
        d[target:target] = [joker]
    places = sorted(i for i, card in enumerate(d) if card > 80)
    top, middle, bottom = d[:places[0]], d[places[0]:places[-1]+1], d[places[-1]+1:]
    d = bottom + middle + top
    n = d[-1] if d[-1] <= 80 else 82
    tail = d.pop()
    d = d[n:] + d[:n]
    d.append(tail)
    return d


def runs(a, b, equal=True):
    result, start = [], None
    for i, (x, y) in enumerate(zip(a, b)):
        if (x == y) == equal:
            if start is None:
                start = i
        elif start is not None:
            result.append([start, i]); start = None
    if start is not None:
        result.append([start, min(len(a), len(b))])
    return result


def settings():
    cfg = []
    for kid, key in KEYS.items():
        for aname, base in ALPHABETS.items():
            for variant, frame in itertools.product(VARIANTS, FRAMES):
                cfg.append(dict(id=f"S{len(cfg)+1:04d}", key_id=kid, key=key, alphabet_name=aname,
                                alphabet=base, variant=variant, frame=frame))
    # Explicit third altar use: original phrase keys the deck, mixed alphabet
    # changes only the declared small plaintext order. No additional key.
    for aname, base in ALPHABETS.items():
        for variant, frame in itertools.product(VARIANTS, FRAMES):
            cfg.append(dict(id=f"S{len(cfg)+1:04d}", key_id="altar_mixed_plaintext", key=KEYS["altar_phrase"],
                            alphabet_name=aname, alphabet=mixed(KEYS["altar_phrase"], base), variant=variant, frame=frame))
    return cfg


def controls(cfg):
    counts = Counter()
    rng = random.Random(2026102301)
    vectors = {}
    for i in range(100):
        d = list(range(1,84)); rng.shuffle(d)
        g = Solitaire83(deck=d)
        for _ in range(20):
            d = oracle_round(d); g.round()
            assert g.deck == d
            counts["independent_round_oracle"] += 1
    for j in (81,82,83):
        for start in range(83):
            for step in (1,2,3):
                d = [x for x in range(1,84) if x != j]; d.insert(start,j)
                g = Solitaire83(deck=d); g.move(j,step)
                assert g.deck.index(j) == (start-1+step)%82+1
                counts["joker_move_boundaries"] += 1
    for prev in range(83):
        for k in range(80):
            for variant in ("gap","skip"):
                wire = [q+int(q>=prev) if variant == "skip" else (prev+1+q)%83 for q in range(82)]
                assert set(wire) == set(range(83))-{prev}
                for p in range(82):
                    c = wire[(p+k)%82]
                    q = c-int(c>prev) if variant == "skip" else (c-prev-1)%83
                    assert (q-k)%82 == p
                counts["all82_channel_bijections"] += 1
    for c in cfg:
        A = c["alphabet"]
        text = "THE EYES RETURN TO THE WORLD" if len(A)==27 else "V\u00c4IN\u00c4M\u00d6INEN N\u00c4KEE Y\u00d6N \u00c5"
        p = [A.index(ch) for ch in text]
        for fixture in ([],p,list(range(82))*2):
            for prev in (0,37):
                enc, se, _ = crypt(fixture,c["key"],c["variant"],previous=prev,traces=True)
                dec, sd, _ = crypt(enc,c["key"],c["variant"],True,prev,True)
                assert dec==fixture and se==sd
                assert all(a!=b for a,b in zip([prev]+enc,enc))
                counts["known_key_roundtrips"] += 1
    for kid,key in KEYS.items():
        g=Solitaire83(key); vectors[kid]=[g.draw() for _ in range(20)]
    # Public common-opening, permuted four-letter blocks and later rejoin.
    opening="THE EYES RETURN TO THE WORLD "
    suffix="THE STARS SHINE ABOVE THE SILENT LAKE "*3
    left=opening+"ABCD"+" THE "+"ABCD"+suffix
    right=opening+"BCDA"+" THE "+"BCDA"+suffix
    prefix_tests=[]
    for variant in VARIANTS:
        a,sa,_=crypt([ALPHABETS["EN27"].index(x) for x in left],KEYS["altar_phrase"],variant,traces=True)
        b,sb,_=crypt([ALPHABETS["EN27"].index(x) for x in right],KEYS["altar_phrase"],variant,traces=True)
        assert a[:len(opening)]==b[:len(opening)] and a[len(opening)]!=b[len(opening)]
        prefix_tests.append(dict(variant=variant,opening_length=len(opening),equal_output_runs=runs(a,b),
                                 equal_state_runs=runs(sa,sb),left=left,right=right,cipher_left=a,cipher_right=b))
    return dict(status="PASS",counts=dict(counts),vectors=vectors,public_prefix_tests=prefix_tests,
                synthetic_seed=2026102301,Eye_reads=0,original_key_recovery_runs=0,gate_credit=0,
                naive_redraw_counterexample="prev=0, draws0,1: p=0 rejects first and emits1; p=1 accepts first and emits1. Same ciphertext, different plaintext/cursor.")


def prepare():
    assert not (OUT/"PROTOCOL.json").exists(), "Preserve declaration"
    cfg=settings()
    protocol=dict(declared_utc=datetime.now(timezone.utc).isoformat(),source_sha256=sha(Path(__file__).read_bytes()),
        settings=cfg,deadline=DEADLINE.isoformat(),carrier="82 numeric slots; only specified27/30 letter/SPACE slots valid text; all other slots remain UNKNOWN",
        framing="forward canonical labels; full resets at c0 with previous0; c0_metadata ignores c0 and resets at c1 with previous0, processes all15 header events; body16 cold-resets at c16 with previous=c15. Same deck/key reset per message. No nonce-derived reset.",
        keying="factory1..83; per literal A1Z26 character, standard three-joker round without output then extra bottom-preserving cut1..26; no skipped characters/final joker placement; factory does zero keying rounds",
        three_joker_rule="move81 one,82 two,83 three, in that order; wrap bottom to index1 per unit; triple cut outside outermost jokers; count cut with ordinary value1..80 and each joker82; output deck[count(top)] at zero-based index; reject any joker and repeat complete round, cap1000; k=ordinary_output-1",
        channels="gap: c=(prev+1+(p+k)%82)%83; skip: q=(p+k)%82,c=q+[q>=prev]. gap_cipher_feedback adds cut(c), gap_plain_feedback cut(p+1), after output. No post-output cut for gap/skip.",
        reading="For each key-use/variant, read top3 distinct full strings by fixed letter/ngram viewing priority plus longest valid fragment, and every complete valid string. No parameter/key tuning. UNKNOWN remains in place.",
        success="Sustained readable Finnish/English with complete intended text and exact ordinary-text re-encryption. No crib supplied. Numeric replay alone is not success.",
        duplicate_scope="Prior two-joker81+2 Solitaire83 October10/11 and October23 literal adapters already screened; this run's80+3 core and four declared channels/feedback rules differ. No broad novelty or exclusion claim.",
        no_unknown_key_recovery=True,original_key_gate_unchanged=True)
    save("PROTOCOL.json",protocol)
    checked=controls(cfg)
    save("CONTROLS.json",checked)
    print(json.dumps(dict(settings=len(cfg),counts=checked["counts"],Eye_reads=0)))


def messages():
    raw=(ROOT/EYE).read_bytes(); assert sha(raw)==EYE_SHA
    packet=json.loads(raw)
    return {k:v["values"] for k,v in packet["messages"].items()}


def repeat_stats(msgs):
    lengths={k:len(v) for k,v in msgs.items()}
    n=sum(len(v)-1 for v in msgs.values()); assert n==1027
    tails=sum(max(0,len(v)-52) for v in msgs.values()); assert tails==568
    counts={k:sum(a==b for a,b in zip(v,v[1:])) for k,v in msgs.items()}
    assert sum(counts.values())==0
    return dict(lengths=lengths,symbols=sum(lengths.values()),transitions=n,adjacent_repeats=counts,
                iid_uniform83_expected_fraction=str(Fraction(n,83)),iid_uniform83_expected=n/83,
                iid_uniform83_probability_zero_fraction=f"82**{n}/83**{n}",iid_uniform83_probability_zero=(82/83)**n,
                after_drop_first51=dict(transitions=tails,expected=tails/83,pzero=(82/83)**tails,
                                       historical_frequency_matched_mean=6.5502,historical_lower_tail_p=0.00140),
                scope="Exact for mutually independent uniform83 ciphertext innovations conditional on fixed plaintext, or equivalent independent masks across all positions and messages. Not an exact probability for a reused-key stream, correlated masks, or this80-output Solitaire generator.")


def diagnostics(tokens,A):
    text="".join(A[x] if x is not None and 0<=x<len(A) else "\ufffd" for x in tokens)
    longest=max(text.split("\ufffd"),key=len,default="")
    grams=("TH","HE","IN","ER","AN","RE","ON","AT","EN","ND","ST","ES","OF","IS","IT","NT","HA","JA","AA","TA","AI","VA","SI","SE","TE","LA","LI","KA","TI","THE","AND","ING","STA","SSA","NEN","ON ")
    score=(len(text)-3*text.count("\ufffd")+2*sum(text.count(g) for g in grams))/max(1,len(text))
    return dict(text=text,invalid=text.count("\ufffd"),longest_length=len(longest),longest=longest,inspection_score=round(score,6))


def trials():
    protocol=load("PROTOCOL.json"); control=load("CONTROLS.json")
    assert protocol["source_sha256"]==sha(Path(__file__).read_bytes())
    assert control["Eye_reads"]==0 and control["status"]=="PASS"
    assert not (OUT/"TRIALS.json").exists()
    msgs=messages();save("REPEATS.json",repeat_stats(msgs))
    rows=[];summary=[]
    for c in protocol["settings"]:
        check_time();sr=dict(id=c["id"],key_id=c["key_id"],variant=c["variant"],trials=0,complete_valid=0,numeric_replays=0,longest=0,caps=0)
        for name,whole in msgs.items():
            start=FRAMES[c["frame"]];wire=whole[start:];prev=whole[15] if start==16 else 0
            try:
                tokens,_,g=crypt(wire,c["key"],c["variant"],True,prev)
            except RuntimeError:
                sr["caps"]+=1;continue
            known=all(x is not None for x in tokens)
            if known:
                replay,_,_=crypt(tokens,c["key"],c["variant"],previous=prev)
                assert replay==wire;sr["numeric_replays"]+=1
            d=diagnostics(tokens,c["alphabet"])
            complete=d["invalid"]==0
            if complete:
                ordinary,_,_=crypt([c["alphabet"].index(ch) for ch in d["text"]],c["key"],c["variant"],previous=prev)
                assert ordinary==wire
            rows.append(dict(**d,setting=c["id"],key_id=c["key_id"],variant=c["variant"],frame=c["frame"],alphabet=c["alphabet_name"],message=name,complete_valid=complete,numeric_replay=known,rounds=g.rounds,joker_rejections=g.rejects))
            sr["trials"]+=1;sr["complete_valid"]+=complete;sr["longest"]=max(sr["longest"],d["longest_length"])
        summary.append(sr)
    save("generated/TRANSCRIPTS.json",rows)
    reading=[];groups=defaultdict(list)
    for r in rows:groups[(r["key_id"],r["variant"])].append(r)
    for pair,rs in sorted(groups.items()):
        picked=[];seen=set()
        for r in sorted(rs,key=lambda x:(-x["inspection_score"],-x["longest_length"],x["setting"],x["message"])):
            if r["text"] not in seen:
                picked.append(r);seen.add(r["text"])
            if len(picked)==3:break
        longest=max(rs,key=lambda x:(x["longest_length"],x["inspection_score"]))
        for r in [longest]+[r for r in rs if r["complete_valid"]]:
            if r["text"] not in seen:
                picked.append(r);seen.add(r["text"])
        reading.append(dict(pair=list(pair),top=picked))
    save("generated/READING.json",reading)
    lines=[]
    for group in reading:
        lines.append("\nPAIR "+" / ".join(group["pair"]))
        for r in group["top"]:
            lines.append(f"{r['setting']} {r['message']} {r['frame']} {r['alphabet']} score={r['inspection_score']} longest={r['longest_length']}\n{r['text']}")
    (GEN/"READING.txt").write_text("\n".join(lines)+"\n",encoding="utf8",newline="\n")
    result=dict(settings=len(summary),family_key_use_pairs=len(groups),message_trials=len(rows),complete_valid_messages=sum(r["complete_valid"] for r in rows),
                complete_numeric_replays=sum(s["numeric_replays"] for s in summary),caps=sum(s["caps"] for s in summary),
                longest_valid_fragment=max(r["longest_length"] for r in rows),reading_items=sum(len(g["top"]) for g in reading),
                reading_status="PENDING",settings_receipts=summary,input=dict(path=EYE,sha256=EYE_SHA),unknown_key_recovery_runs=0,gate_credit=0)
    save("TRIALS.json",result)
    print(json.dumps({k:v for k,v in result.items() if k!="settings_receipts"}))


def manifest():
    files=[]
    for p in sorted(GEN.rglob("*")):
        if p.is_file():
            b=p.read_bytes();files.append(dict(path=p.relative_to(OUT).as_posix(),bytes=len(b),sha256=sha(b)))
    save("MANIFEST.json",dict(files=files,bytes=sum(x["bytes"] for x in files),dependencies="Python3.12 standard library; no external solver",seeds=[2026102301],
                             regenerate=["python -X utf8 scripts/solitaire83_and_affine_audit.py prepare","python -X utf8 scripts/solitaire83_and_affine_audit.py trials","python -X utf8 scripts/solitaire83_and_affine_audit.py affine","Read generated/READING.txt and record inspection","python -X utf8 scripts/solitaire83_and_affine_audit.py manifest"],
                             preservation="Use fresh output directory and explicit new deadline in regeneration copy; do not overwrite historical receipts."))


def affine():
    from affine_isomorph_audit import main
    main()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("prepare","trials","affine","manifest"))
    args=parser.parse_args()
    globals()[args.mode]()
