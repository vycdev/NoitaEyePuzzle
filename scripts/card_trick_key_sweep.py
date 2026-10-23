"""Finite literal altar-key sweep. No key fitting, cribs, or recovery gate credit.

prepare writes exact settings and known-key controls BEFORE run opens Eye data.
Bulk transcripts/snapshots stay ignored; compact results retain hashes and counts.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/card_trick_key_sweep_20261023"
GEN = OUT / "generated"
EYE = "data/derived/messages.json"
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
DEADLINE = datetime(2026, 10, 23, 12, 48, 59, tzinfo=timezone.utc)
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALPHABETS = {"EN27": AZ + " ", "FI30": AZ + "\u00c5\u00c4\u00d6 ", "EN36": AZ + "0123456789"}
CANDIDATES = {
    "community": "ABADMAGICCARDTRICK",
    "symmetry1": "ABDIGQUCKM",
    "symmetry2": "ABDIGQUMKC",
}
USAGES = ("passphrase", "alphabet_key", "plaintext_order")
FAMILIES = ("cyclic_gak", "fixed_insertion", "keyword_xgak", "chaocipher83",
            "solitaire83", "lc4", "mirdek", "gromark", "class_xgak",
            "faro_out_hold", "faro_in_hold", "gilbreath_hold", "inverse_pull")
CORE = {}
SOURCE_RECORDS = {}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def utc():
    return datetime.now(timezone.utc).isoformat()


def save(name, obj, compact=False):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=True, indent=None if compact else 2) + "\n", encoding="utf8", newline="\n")


def load(name):
    return json.loads((OUT / name).read_bytes())


def core(filename, names, env=None):
    """Only named pure definitions execute. Never historical mains or loaders."""
    path = ROOT / "scripts" / filename
    raw = path.read_bytes()
    source = raw.decode("utf-8-sig")
    tree = ast.parse(source)
    nodes = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
    assert sorted(n.name for n in nodes) == sorted(names)
    assert not any(n.decorator_list for n in nodes)
    scope = dict(Counter=Counter, hashlib=hashlib, json=json, ROUND_CAP=1000, KEY_ALPHABET=AZ)
    scope.update(env or {})
    exec(compile(ast.Module(body=nodes, type_ignores=[]), filename + "[pure definitions]", "exec"), scope)
    snapshot = "\n\n".join(ast.get_source_segment(source, n) for n in nodes) + "\n"
    (GEN / "source").mkdir(parents=True, exist_ok=True)
    (GEN / "source" / filename).write_text(snapshot, encoding="utf8", newline="\n")
    SOURCE_RECORDS[filename] = dict(bytes=len(raw), sha256=sha(raw), definitions=names, AST_sha256=sha(ast.dump(ast.Module(body=nodes, type_ignores=[]), include_attributes=False).encode()))
    return scope


def cores():
    global CORE
    CORE = {
        "deck": core("tier1_keyword_deck.py", ["initial_deck"]),
        "xgak": core("tier1_keyword_xgak.py", ["q_bank", "action_bank"]),
        "chao": core("tier1_keyword_chaocipher.py", ["update_discs", "encipher", "decipher", "direct_update_oracle"]),
        "sol": core("tier1_solitaire83_cyclic.py", ["GeneratorCap", "Solitaire"]),
        "lc4": core("tier1_keyword_lc4_rectangle.py", ["state", "clone", "core_step", "oracle_step"]),
        "mir": core("tier1_mirdek_gap.py", ["state", "copy", "check", "draw_cut", "count_cut", "prefix_deal", "search", "keying", "mixing", "oracle_prefix"]),
        "gro": core("tier1_gromark_gap.py", ["column_alphabet", "column_oracle", "running_key", "baseline_encrypt"]),
        "class": core("class_xgak.py", ["validate", "encode", "decode", "forbidden_pairs"]),
        "faro": core("tier1_faro_hold_deck.py", ["faro", "state", "copy", "step", "oracle_step", "encode_ranks"]),
    }


def mixed(key, alphabet):
    head = "".join(dict.fromkeys(c for c in key if c in alphabet))
    return head + "".join(c for c in alphabet if c not in head)


def permutation_power(p, exponent):
    result = list(range(len(p)))
    for _ in range(exponent):
        result = [result[i] for i in p]
    return result


def tail_shuffle(name):
    a, b = list(range(1, 42)), list(range(42, 83))
    if name == "faro_out_hold":
        tail = [x for pair in zip(a, b) for x in pair]
    elif name == "faro_in_hold":
        tail = [x for pair in zip(b, a) for x in pair]
    elif name == "gilbreath_hold":
        # One specified Gilbreath realization: reverse first 41-card packet,
        # then an alternating riffle starting with that reversed packet.
        tail = [x for pair in zip(a[::-1], b) for x in pair]
    else:
        raise ValueError(name)
    p = [0] + tail
    assert p[0] == 0 and sorted(p) == list(range(83))
    return p


def configs():
    rows = []
    for candidate, literal in CANDIDATES.items():
        for usage in USAGES:
            key = mixed(literal, AZ) if usage == "alphabet_key" else literal
            for aname, base in ALPHABETS.items():
                alphabet = mixed(literal, base) if usage == "plaintext_order" else base
                for family in FAMILIES:
                    variants = []
                    if family == "cyclic_gak":
                        variants = [dict(deck=d, palette=p, sign=s) for d,p,s in itertools.product(("numericmix", "columnar"), ("dense", "spread"), (1,-1))]
                    elif family == "fixed_insertion":
                        variants = [dict(deck=d, palette=p, depth=z) for d,p,z in itertools.product(("numericmix", "columnar"), ("dense", "spread"), (0,82))]
                    elif family == "keyword_xgak":
                        variants = [dict(deck=d, palette=p, bank=b) for d,p,b in itertools.product(("numericmix", "columnar"), ("dense", "spread"), ("unicode_sort", "sha256_sort"))]
                    elif family == "chaocipher83":
                        variants = [dict(left=l, right=r, nadir=n) for l,r,n in itertools.product(("numericmix", "columnar"), ("numericmix", "columnar"), (41,42))]
                    elif family == "solitaire83":
                        variants = [dict(deck=d, channel=c) for d,c in itertools.product(("schedule", "numericmix_initial"), ("direct82", "gap82"))]
                    elif family == "lc4":
                        shape = {27:(3,9),30:(5,6),36:(6,6)}[len(alphabet)]
                        variants = [dict(shape=shape, n=len(alphabet), labels=l) for l in ("identity", "numericmix")]
                        variants += [dict(shape=(2,41), n=82, labels=l) for l in ("identity", "numericmix")]
                    elif family in ("mirdek", "gromark"):
                        variants = [dict(n=n, labels=l) for n,l in itertools.product((len(alphabet),82), ("identity", "numericmix"))]
                    elif family == "class_xgak":
                        variants = [dict(deck=d, palette=p, bank=b, q=q) for d,p,b,q in itertools.product(("numericmix", "columnar"), ("dense", "spread"), ("named", "columnar"), ("green", "blue"))]
                    elif family.endswith("_hold"):
                        variants = [dict(deck=d, palette=p, drive=t) for d,p,t in itertools.product(("numericmix", "columnar"), ("dense", "spread"), ("cyclic_letter", "sum"))]
                    elif family == "inverse_pull":
                        variants = [dict(deck=d, palette=p) for d,p in itertools.product(("numericmix", "columnar"), ("dense", "spread"))]
                    for variant in variants:
                        for frame in ("full", "c0_metadata", "body16"):
                            row = dict(candidate=candidate, usage=usage, key=key, alphabet_name=aname, alphabet=alphabet, family=family, frame=frame, variant=variant)
                            row["id"] = f"T{len(rows)+1:05d}"
                            rows.append(row)
    return rows


def settings_key(c):
    return c["candidate"] + "/" + c["family"] + "/" + c["usage"]


class Engine:
    def __init__(self, cfg):
        self.c = cfg
        self.f = cfg["family"]
        self.v = cfg["variant"]
        self.A = cfg["alphabet"]
        self.m = len(self.A)
        self.K = cfg["key"]
        self.D = lambda d: CORE["deck"]["initial_deck"](self.K, d)
        self.R = list(range(1,self.m+1)) if self.v.get("palette", "dense") == "dense" else [1+81*j//(self.m-1) for j in range(self.m)]
        self.ri = {r:i for i,r in enumerate(self.R)}
        self.sigma = self.D("numericmix") if self.v.get("labels") == "numericmix" else list(range(83))
        self.inv = {v:i for i,v in enumerate(self.sigma)}
        if self.f == "keyword_xgak":
            self.actions = CORE["xgak"]["action_bank"](CORE["xgak"]["q_bank"](self.K, self.v["bank"]))
        if self.f.endswith("_hold"):
            p = tail_shuffle(self.f)
            powers = [permutation_power(p, AZ.index(ch)+1) for ch in self.K]
            self.shuffles = powers if self.v["drive"] == "cyclic_letter" else [permutation_power(p, sum(AZ.index(ch)+1 for ch in self.K))]
        if self.f == "class_xgak":
            prefix = mixed(CANDIDATES[cfg["candidate"]], AZ)[:10]
            red = prefix[3:]
            green = "".join(x for x in AZ[:17] if x not in red)
            if self.v["q"] == "blue":
                green = green.replace("Q", "")
            groups = [red, green, "".join(x for x in AZ+"0123456789 \u00c5\u00c4\u00d6" if x not in red+green)]
            classes = [next(i for i,g in enumerate(groups) if ch in g) for ch in self.A]
            shuffles = []
            for i,group in enumerate(groups):
                if self.v["bank"] == "named":
                    p = tail_shuffle(("faro_out_hold", "faro_in_hold", "gilbreath_hold")[i])
                    power = 1 + (sum(AZ.index(ch)+1 for ch in self.K) + sum(ord(ch) for ch in group)) % 82
                    p = permutation_power(p, power)
                    # Move the held position too; no permanently unread card.
                    p = p[i+1:] + p[:i+1]
                else:
                    p = sorted(range(83), key=lambda j:(self.K[(j+i)%len(self.K)], j))
                    p = p[i+1:] + p[:i+1]
                shuffles.append(p)
            self.classkey = dict(deck=self.D(self.v["deck"]), read=self.R, classes=classes, shuffles=shuffles)
            CORE["class"]["validate"](self.classkey)
            self.groups = groups
        if self.f in ("lc4", "mirdek", "gromark"):
            self.n = self.v["n"]
            # Reserved carrier slots are numeric labels, NEVER extra plaintext.
            # Private-use tags merely let the unchanged Gromark string helper
            # represent a fixed 82-slot reservoir; none is displayed as text.
            self.symbols = self.A + "".join(chr(0xE000+i) for i in range(self.n-self.m))
            self.book = mixed(self.K, self.symbols)
            self.grid = [self.symbols.index(x) for x in self.book]
            if self.f == "mirdek":
                s = CORE["mir"]["state"](self.n)
                CORE["mir"]["keying"](s, self.K, self.symbols)
                self.mir_start = CORE["mir"]["mixing"](s)
            if self.f == "gromark":
                self.gro = CORE["gro"]["column_alphabet"](self.symbols,self.K)
                assert self.gro["C"] == CORE["gro"]["column_oracle"](self.symbols,self.K)
        if self.f == "solitaire83":
            sol = CORE["sol"]["Solitaire"]
            initial = None if self.v["deck"] == "schedule" else [i+1 for i in self.D("numericmix")]
            self.sol_start = sol(83, initial)
            if initial is None:
                self.sol_start.key(self.K)

    def rank_token(self, rank):
        return self.ri.get(rank, self.m+rank)

    def token_rank(self, token):
        return self.R[token] if token < self.m else token-self.m

    def crypt(self, data, decrypt=True, previous=0):
        f, v, m = self.f, self.v, self.m
        out = []
        if f in ("cyclic_gak", "solitaire83"):
            sigma = self.D(v["deck"]) if f == "cyclic_gak" else self.D("numericmix")
            inv = {x:i for i,x in enumerate(sigma)}
            prev = inv[previous]
            if f == "solitaire83":
                g = CORE["sol"]["Solitaire"](83,self.sol_start.deck)
                stream = [g.output() for _ in data]
            for t,value in enumerate(data):
                if f == "cyclic_gak":
                    if decrypt:
                        now = inv[value]
                        rank = (v["sign"]*(now-prev))%83
                        out.append(self.rank_token(rank)); prev=now
                    else:
                        prev = (prev+v["sign"]*self.token_rank(value))%83
                        out.append(sigma[prev])
                elif v["channel"] == "gap82":
                    if decrypt:
                        now = inv[value]; q=(now-prev)%83
                        out.append(None if not q else (q-1-stream[t])%82); prev=now
                    else:
                        prev=(prev+1+(value+stream[t])%82)%83; out.append(sigma[prev])
                else:
                    if decrypt:
                        q=inv[value]; out.append(None if q==82 else (q-stream[t])%82)
                    else:
                        out.append(sigma[(value+stream[t])%82])
            return out
        if f in ("fixed_insertion", "keyword_xgak", "inverse_pull") or f.endswith("_hold"):
            deck=self.D(v["deck"])
            J=[0]+[pow(i,-1,83) for i in range(1,83)] if f=="inverse_pull" else None
            for t,value in enumerate(data):
                rank=deck.index(value) if decrypt else self.token_rank(value)
                if f=="fixed_insertion" and v["depth"]==82:
                    plainrank=82-rank
                else:
                    plainrank=rank
                if not decrypt and f=="fixed_insertion" and v["depth"]==82:
                    rank=82-rank
                out.append(self.rank_token(plainrank) if decrypt else deck[rank])
                if f=="fixed_insertion":
                    card=deck.pop(rank);deck.insert(v["depth"],card)
                elif f=="keyword_xgak":
                    deck=[deck[i] for i in self.actions[rank]]
                elif f=="inverse_pull":
                    deck=[deck[(rank+J[i])%83] for i in range(83)]
                else:
                    deck[0],deck[rank]=deck[rank],deck[0]
                    deck=[deck[i] for i in self.shuffles[t%len(self.shuffles)]]
            return out
        if f=="chaocipher83":
            L,R=self.D(v["left"]),self.D(v["right"])
            if decrypt:
                raw=CORE["chao"]["decipher"](data,L,R,v["nadir"])
                return [self.rank_token(x) for x in raw]
            return CORE["chao"]["encipher"]([self.token_rank(x) for x in data],L,R,v["nadir"])
        if f=="class_xgak":
            deck=self.classkey["deck"][:]
            halted=False
            for value in data:
                if halted:
                    out.append(None);continue
                if decrypt:
                    rank=deck.index(value)
                    token=self.ri.get(rank)
                    if token is None:
                        out.append(None);halted=True;continue
                    out.append(token)
                else:
                    token=value;out.append(deck[self.R[token]])
                p=self.classkey["shuffles"][self.classkey["classes"][token]]
                deck=[deck[i] for i in p]
            return out
        if f=="lc4":
            s=CORE["lc4"]["state"](self.grid,*v["shape"])
        elif f=="mirdek":
            s=CORE["mir"]["copy"](self.mir_start)
        elif f=="gromark":
            running=CORE["gro"]["running_key"](self.gro["primer"],len(data))
        prev=previous
        halted=False
        for t,value in enumerate(data):
            if halted:
                out.append(None);continue
            if decrypt:
                q=(self.inv[value]-self.inv[prev])%83
                prev=value
                if not 1<=q<=self.n:
                    out.append(None)
                    # Gromark has known independent clock, so later slots can
                    # still decode. LC4/Mirdek update needs missing symbol.
                    halted=f!="gromark"
                    continue
                inner=q-1
                if f=="lc4":
                    token=CORE["lc4"]["core_step"](s,inner,inverse=True)
                elif f=="mirdek":
                    CORE["mir"]["count_cut"](s); token=s["L"][inner]; s["L"]=CORE["mir"]["prefix_deal"](s["L"],q)
                else:
                    token=(self.gro["C"].index(self.symbols[inner])-running[t])%self.n
                out.append(token)
            else:
                if f=="lc4":
                    inner=CORE["lc4"]["core_step"](s,value)
                elif f=="mirdek":
                    CORE["mir"]["count_cut"](s); inner=CORE["mir"]["search"](s,value)-1
                else:
                    char=self.gro["C"][(value+running[t])%self.n]; inner=self.symbols.index(char)
                prev=self.sigma[(self.inv[prev]+inner+1)%83]
                out.append(prev)
        return out


def official_controls():
    g=CORE["sol"]["Solitaire"](54)
    assert [g.raw_output() for _ in range(11)]==[4,49,10,53,24,8,51,44,6,4,33]
    g=CORE["sol"]["Solitaire"](54).key("FOO")
    assert [g.raw_output() for _ in range(17)]==[8,19,7,25,20,53,9,8,22,32,43,5,26,17,53,38,48]
    L="HXUCZVAMDSLKPEFJRIGTWOBNYQ";R="PTLNBQDEOYSFAVZKGJRIHWXUMC"
    p="WELLDONEISBETTERTHANWELLSAID";expected="OAHQHCNYNXTSZJRRHJBYHQKSOUJY"
    assert "".join(CORE["chao"]["encipher"](p,L,R,13))==expected
    assert "".join(CORE["chao"]["decipher"](expected,L,R,13))==p
    # Literal upstream LC4 Appendix-A vector, from existing repository constant.
    tree=ast.parse((ROOT/"scripts/tier1_keyword_lc4_rectangle.py").read_text("utf-8-sig"))
    official=ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="OFFICIAL" for t in n.targets)))
    A=official["alphabet"]
    s=CORE["lc4"]["state"]([A.index(x) for x in official["key"]],6,6)
    observed="".join(A[CORE["lc4"]["core_step"](s,A.index(ch))] for ch in official["nonce"]+official["message"])
    assert observed==official["nonce_core_outputs"]+official["message_core_outputs"]
    s=CORE["mir"]["state"](26,[AZ.index(ch) for ch in "IPDZOWKGSTVARMEQYBCFJNHULX"])
    CORE["mir"]["keying"](s,"KEYPHRASE",AZ)
    assert "".join(AZ[i] for i in s["L"])=="TUEBPRDMQHKIAWFLOJZNSXCGYV"
    CORE["mir"]["mixing"](s)
    chars=[]
    for ch in "PLAINTEXTX":
        CORE["mir"]["count_cut"](s);chars.append(AZ[CORE["mir"]["search"](s,AZ.index(ch))-1])
    assert "".join(chars)=="OYNYGIMYOE"
    g=CORE["gro"]["column_alphabet"](AZ,"ENIGMA")
    assert g["C"]=="AJRXEBKSYGFPVIDOUMHQWNCLTZ"
    assert CORE["gro"]["baseline_encrypt"]("THEREAREUPTOTENSUBSTITUTESPERLETTER",AZ,g["C"],[2,3,4,5,2])=="NFYCKBTIJCNWZYCACJNAYNLQPWWSTWPJQFL"
    assert tail_shuffle("faro_out_hold")==CORE["faro"]["faro"](83)
    return dict(Solitaire54="two raw vectors",Chaocipher26="disclosure sentence",LC4_36="nonce plus message Appendix-A",Mirdek26="published worked example",Gromark26="ACA worked example",faro83="existing index permutation",scope="Core implementations only; not Noita identity, unknown-key recovery or gate credit")


def prepare():
    assert not (OUT/"PROTOCOL.json").exists(),"Preserve earlier declaration"
    GEN.mkdir(parents=True,exist_ok=True)
    cores()
    cfg=configs()
    save("generated/CONFIGS.json",cfg)
    protocol=dict(declared_utc=utc(),deadline_utc=DEADLINE.isoformat(),candidates=CANDIDATES,
        keyed_alphabets={k:mixed(v,AZ) for k,v in CANDIDATES.items()},alphabets=ALPHABETS,
        usages={"passphrase":"Full uppercase key, no spaces, standard plaintext order.","alphabet_key":"Deduplicate key and append unused A..Z; use all 26 characters as key, standard plaintext order.","plaintext_order":"Full key as state/deck key AND its keyword-mixed plaintext ordering; not an order-only ablation."},
        frames={"full":"c0..end text, reset each message; outer previous=0; body after16 events.","c0_metadata":"c0 observed seed, no text/action at c0; c1..end text; body after15 events, carry state.","body16":"Cold reset on c16..end; outer previous=c15; header not processed."},
        direction="Canonical forward only; identical literal rule/key resets per original message.",
        decks={"numericmix":"unique ord(key character)%83 then unused0..82 ascending (existing implementation)","columnar":"stable-sort positions0..82 by (repeated key character,index) (existing implementation)"},
        read_palettes={"dense":"plaintext index j reads rank1+j", "spread":"plaintext index j reads rank1+floor(81*j/(m-1)); m=27,30,36"},
        families={
          "cyclic_gak":"Locate c in keyed sigma; p rank = +/- (currentRank-previousRank) mod83. Unassigned ranks UNKNOWN, previous still updated. Inverse adds signed rank. Palette/order literal.",
          "fixed_insertion":"Read observed card's position in keyword deck; palette distance from top0 or bottom82. Remove observed card, insert at that endpoint, including UNKNOWN positions. Existing fixed-insertion core generalized to declared small alphabets.",
          "keyword_xgak":"Existing q_bank Unicode-sort or SHA256-sort per observed rank; swap0/r then pull by Q_r. Unassigned rank still updates exactly. Same existing literal construction, new key only.",
          "chaocipher83":"Existing two-disc algorithm, both discs keyed independently by numericmix/columnar using SAME key, nadir41/42. Plain IDs1..m map to plaintext order; all other IDs UNKNOWN but still update. No second independent key.",
          "solitaire83":"Existing two-joker83 core; passphrase standard rounds/count cuts OR numericmix keyword initial physical deck with no further key schedule. Outer labels numericmix. Either gap82 p=(nonzero rank gap-1-k)%82, or direct82 p=(rank(c)-k)%82 with rank82 UNKNOWN. Tokens outside m UNKNOWN; raw internal stream preserved. Standard rather than custom three-joker variant.",
          "lc4":"Existing core_step for3x9 EN27,5x6 FI30,6x6 EN36 or historical2x41 reservoir82. Keyword-mixed row-major grid; marker initially0, moved with tiles then cipher numeric offsets. Outer c=sigma[(rank(prev)+1+innerID)%83], identity/numericmix sigma. Unsupported innerID halts; reserved plaintext slot still has a known update.",
          "mirdek":"Existing two-pile keying/mixing and prefix deal. Size m or historical reservoir82; cards use plaintext order, extra82 slots reserved. L=R=identity; key pass then full mixing, no extra IV or random permutation. Decode nonzero sigma-rank gap r, count cut, emit L[r-1], deal prefix. r>n or0 halts. Exact existing core; identity/numericmix outer labels.",
          "gromark":"Existing column_alphabet and five-digit running_key, primer first5 column ranks modulo10. Width is deduplicated key length; column order alphabetic. Cipher symbol C[(p+k)%n], n=m or82 reservoir; nonzero sigma-rank gap1+symbolID. Unsupported gap stays UNKNOWN, later independent clock/observed previous retained. identity/numericmix labels.",
          "class_xgak":"Existing encoder/decode rule: read deck[k_a], then apply class permutation. Red=seven key-prefix letters after ABD, green=A..Q minus red (Q optionally blue if not red), blue=remaining allowed symbols. Initial deck numericmix/columnar; dense/spread read palette. Named bank uses faro out/in/Gilbreath per class, power=1+(sum A1Z26 key+sum Unicode class chars)%82, then left-rotate permutation by class+1; class groups include all declared FI letters/digits/SPACE before power sum. Other bank stable-sorts positions by key[(position+class)%keylength], then left-rotates by class+1. No shuffle learned. Invalid read halts as next class is unknown; report all-pairs repeat legality separately.",
          "faro_out_hold":"Read rank, swap0/r then hold0 and interleave tail packets1..41,42..82 starting first. Power driven by cyclic key A1Z26 letter or constant sum of key letters; clock reset per message. Unassigned ranks still update.",
          "faro_in_hold":"Same, tail interleave starts second packet. Exact named realization, not all possible faro conventions.",
          "gilbreath_hold":"Same, reverse first41-card tail packet then alternate riffle starting reversed first packet. One deterministic Gilbreath realization, not all random riffles or a family exclusion.",
          "inverse_pull":"Existing inverse-pull mechanism, literal keyword initial deck, fixed v=rho=0 (no crib derivation/fit). Emit D[rank], newD[i]=D[(rank+J(i))%83], J0=0 and Ji=inverse(i) mod83. Unassigned rank still updates; fixed dense/spread plaintext palette."
        },
        reservoir82="82 is existing cipher carrier capacity, not a proposed83-character plaintext catalog. First m slots are the declared plaintext alphabet; other slots remain UNKNOWN. Gromark uses unprinted private-use tags solely to pass reserved slot IDs to unchanged string-based helpers.",
        invalid="Never delete, concatenate, repair or guess. Ciphertext-determined updates proceed; class/unsupported LC4/Mirdek states halt. UNKNOWN retains original position. Raw integer replay is distinct from valid from-text re-encryption.",
        synthetic="Known-key English/Finnish-like literal fixtures; every setting exact round-trip; published vectors and independent state oracles. No planted original-key recovery, gate credit, score tuning or null experiment.",
        reading="All candidate/family/usage pairs: read best three distinct full outputs by fixed inspection score plus top longest-valid-run output. Read all distinct complete valid texts. Ranking prioritizes letters/SPACE, common fixed EN/FI bigrams/trigrams only for inspection; no key fitting, probability, validation or significance claim. Show UNKNOWN in place and never join fragments.",
        success="Sustained readable English/Finnish beyond any crib (none used) with all intended text slots valid and exact ordinary from-text reencryption; isolated words/validity alone no success. Stop if readable output is recognized.",
        settings=len(cfg),family_key_usage_pairs=len(CANDIDATES)*len(FAMILIES)*len(USAGES),
        configs_sha256=sha((GEN/"CONFIGS.json").read_bytes()),source=SOURCE_RECORDS,script_sha256=sha(Path(__file__).read_bytes()))
    save("PROTOCOL.json",protocol)
    controls=official_controls()
    counts=Counter();forbidden={}
    # No Eye file opened anywhere in prepare.
    for c in cfg:
        if datetime.now(timezone.utc)>=DEADLINE:
            raise RuntimeError("Deadline: stop")
        e=Engine(c)
        text="THE EYES RETURN TO THE WORLD" if " " in e.A else "THEEYESRETURNTOTHEWORLD0123456789"
        tokens=[e.A.index(ch) for ch in text]
        for previous in (0,37):
            wire=e.crypt(tokens,False,previous)
            decoded=e.crypt(wire,True,previous)
            assert decoded==tokens,(c,decoded,tokens)
            assert e.crypt(decoded,False,previous)==wire
            counts[c["family"]]+=1
        if c["family"]=="class_xgak":
            forbidden[c["id"]]=len(CORE["class"]["forbidden_pairs"](e.classkey))
            encoded=CORE["class"]["encode"](e.classkey,tokens)
            assert encoded==e.crypt(tokens,False)
            assert CORE["class"]["decode"](e.classkey,encoded)==tokens
        if c["family"]=="lc4":
            s=CORE["lc4"]["state"](e.grid,*c["variant"]["shape"])
            t=CORE["lc4"]["clone"](s)
            for value in tokens:
                assert CORE["lc4"]["core_step"](s,value)==CORE["lc4"]["oracle_step"](t,value)
                assert s==t
        if c["family"]=="mirdek":
            for r in (1,e.n//2,e.n):
                assert CORE["mir"]["prefix_deal"](list(range(e.n)),r)==CORE["mir"]["oracle_prefix"](list(range(e.n)),r)
    save("CONTROLS.json",dict(completed_utc=utc(),official=controls,known_key_roundtrips_by_family=dict(counts),total_roundtrips=sum(counts.values()),class_all_pairs_forbidden_repeat_counts=forbidden,Eye_inputs_opened=0,gate_credit=0))
    print(json.dumps(dict(settings=len(cfg),pairs=protocol["family_key_usage_pairs"],roundtrips=sum(counts.values()),Eye_reads=0)))


def diagnostics(tokens,A):
    text="".join(A[x] if x is not None and 0<=x<len(A) else "\ufffd" for x in tokens)
    chunks=text.split("\ufffd")
    longest=max(chunks,key=len,default="")
    # Fixed, intentionally simple viewing priority. Never optimize cipher keys.
    upper=text.upper()
    letters=sum(ch in AZ+"\u00c5\u00c4\u00d6 " for ch in text)
    grams=("TH","HE","IN","ER","AN","RE","ON","AT","EN","ND","ST","ES","OF","IS","IT","NT","HA","JA","AA","TA","AI","VA","SI","SE","TE","LA","LI","KA","TI","THE","AND","ING","STA","SSA","NEN","ON ")
    matches=sum(upper.count(g) for g in grams)
    score=(letters+2*matches-2*text.count("\ufffd"))/max(1,len(text))
    return dict(text=text,invalid=text.count("\ufffd"),longest_run=longest,longest_length=len(longest),inspection_score=round(score,6))


def run(candidate):
    protocol=load("PROTOCOL.json");controls=load("CONTROLS.json")
    assert protocol["script_sha256"]==sha(Path(__file__).read_bytes()),"Source changed since declaration"
    assert controls["Eye_inputs_opened"]==0 and controls["total_roundtrips"]==2*protocol["settings"]
    assert protocol["configs_sha256"]==sha((GEN/"CONFIGS.json").read_bytes())
    cores();assert SOURCE_RECORDS==protocol["source"]
    cfg=[c for c in load("generated/CONFIGS.json") if c["candidate"]==candidate]
    assert not (OUT/f"RESULT_{candidate}.json").exists(),"Preserve completed run"
    # Exact exposed all-nine input, deliberately AFTER declaration and controls.
    raw=(ROOT/EYE).read_bytes();assert sha(raw)==EYE_SHA
    messages={k:v["values"] for k,v in json.loads(raw)["messages"].items()}
    assert len(messages)==9
    for wire in messages.values():
        assert all(type(x)==int and 0<=x<83 for x in wire)
        assert all(a!=b for a,b in zip(wire,wire[1:]))
    save(f"STARTED_{candidate}.json",dict(utc=utc(),input_path=EYE,bytes=len(raw),sha256=sha(raw),settings=len(cfg),protocol_sha256=sha((OUT/"PROTOCOL.json").read_bytes())))
    started=time.monotonic();rows=[];settings=[]
    full_path=GEN/f"TRANSCRIPTS_{candidate}.jsonl"
    assert not full_path.exists()
    with full_path.open("x",encoding="utf8",newline="\n") as stream:
        for c in cfg:
            if datetime.now(timezone.utc)>=DEADLINE:
                raise RuntimeError("Deadline reached; incomplete run, preserve transcript")
            e=Engine(c);row=dict(id=c["id"],pair=settings_key(c),messages=0,all_valid_messages=0,valid_slots=0,slots=0,complete_raw_inverse_checks=0,halted_messages=0)
            for name,whole in messages.items():
                start={"full":0,"c0_metadata":1,"body16":16}[c["frame"]]
                wire=whole[start:];prev=0 if start==0 else whole[start-1]
                tokens=e.crypt(wire,True,prev)
                d=diagnostics(tokens,e.A)
                known=all(x is not None for x in tokens)
                replay=e.crypt(tokens,False,prev)==wire if known else None
                if known:
                    assert replay,(c,name)
                else:
                    first=tokens.index(None)
                    assert e.crypt(tokens[:first],False,prev)==wire[:first]
                complete=d["invalid"]==0
                ordinary=e.crypt([e.A.index(ch) for ch in d["text"]],False,prev)==wire if complete else None
                assert not complete or ordinary
                record=dict(id=c["id"],pair=settings_key(c),message=name,frame=c["frame"],alphabet_name=c["alphabet_name"],variant=c["variant"],text=d["text"],raw_tokens=tokens,all_valid=complete,ordinary_reencryption=ordinary,numeric_replay=replay,longest_run=d["longest_run"],longest_length=d["longest_length"],invalid=d["invalid"],inspection_score=d["inspection_score"])
                stream.write(json.dumps(record,ensure_ascii=True,separators=(",",":"))+"\n")
                rows.append({k:v for k,v in record.items() if k not in ("raw_tokens",)})
                row["messages"]+=1;row["all_valid_messages"]+=complete;row["valid_slots"]+=len(tokens)-d["invalid"];row["slots"]+=len(tokens);row["complete_raw_inverse_checks"]+=known;row["halted_messages"]+=not known
            settings.append(row)
    # Keep scalar per-setting receipts compact; full text/ranks stay ignored.
    bypair=defaultdict(list)
    for r in rows:bypair[r["pair"]].append(r)
    reading=[]
    for pair,rs in sorted(bypair.items()):
        ranked=sorted(rs,key=lambda r:(-r["inspection_score"],-r["longest_length"],r["id"],r["message"]))
        picked=[];seen=set()
        for r in ranked:
            if r["text"] not in seen:
                picked.append(r);seen.add(r["text"])
            if len(picked)==3:break
        longest=max(rs,key=lambda r:(r["longest_length"],r["inspection_score"]))
        if longest["text"] not in seen:picked.append(longest)
        for r in rs:
            if r["all_valid"] and r["text"] not in seen:
                picked.append(r);seen.add(r["text"])
        reading.append(dict(pair=pair,settings=sum(s["pair"]==pair for s in settings),message_trials=len(rs),all_valid_messages=sum(r["all_valid"] for r in rs),complete_nine_settings=sum(s["pair"]==pair and s["all_valid_messages"]==9 for s in settings),top=picked))
    save(f"generated/READING_{candidate}.json",reading)
    text=[]
    for group in reading:
        text.append("\nPAIR "+group["pair"]+f" settings={group['settings']} complete_messages={group['all_valid_messages']}")
        for r in group["top"]:
            text.append(f"{r['id']} {r['message']} {r['frame']} {r['alphabet_name']} {json.dumps(r['variant'])} score={r['inspection_score']} longest={r['longest_length']} complete={r['all_valid']}\n{r['text']}")
    (GEN/f"READING_{candidate}.txt").write_text("\n".join(text)+"\n",encoding="utf8",newline="\n")
    result=dict(candidate=candidate,finished_utc=utc(),elapsed_seconds=time.monotonic()-started,settings=len(settings),family_key_usage_pairs=len(bypair),message_trials=len(rows),all_valid_messages=sum(r["all_valid"] for r in rows),complete_nine_settings=sum(s["all_valid_messages"]==9 for s in settings),complete_numeric_inverse_checks=sum(s["complete_raw_inverse_checks"] for s in settings),settings_receipts=settings,reading_items=sum(len(g["top"]) for g in reading),reading_status="PENDING_HUMAN_AGENT_INSPECTION",no_unknown_key_fitting=True,gate_credit=0)
    save(f"RESULT_{candidate}.json",result)
    print(json.dumps({k:v for k,v in result.items() if k!="settings_receipts"}))


def manifest():
    files=[]
    # Only this owned generated tree, never a broad results/scratch search.
    for p in sorted(GEN.rglob("*")):
        if p.is_file():
            b=p.read_bytes();files.append(dict(path=p.relative_to(OUT).as_posix(),bytes=len(b),sha256=sha(b)))
    save("MANIFEST.json",dict(files=files,total_bytes=sum(r["bytes"] for r in files),dependencies="Python3.12 standard library only; no third-party code executed",regenerate=["python -X utf8 scripts/card_trick_context.py community","python -X utf8 scripts/card_trick_context.py context","python -X utf8 scripts/card_trick_key_sweep.py prepare","python -X utf8 scripts/card_trick_key_sweep.py run --candidate community","python -X utf8 scripts/card_trick_key_sweep.py run --candidate symmetry1","python -X utf8 scripts/card_trick_key_sweep.py run --candidate symmetry2","Read generated/READING_*.txt for every executed candidate; preserve compact inspection receipt","python -X utf8 scripts/card_trick_key_sweep.py manifest"],preservation="Regenerate in a fresh task-owned output location; do not overwrite retained receipts. Script fixed OUT must be redirected only in regeneration copy. No historical experiment reruns."))
    print(json.dumps(dict(generated_files=len(files),bytes=sum(r["bytes"] for r in files))))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("prepare","run","manifest"))
    parser.add_argument("--candidate",choices=tuple(CANDIDATES),default="community")
    args=parser.parse_args()
    if args.mode=="run":run(args.candidate)
    else:globals()[args.mode]()
