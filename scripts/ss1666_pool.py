"""Summarize a two-row practice pool without writing its distinct readings."""

import ctypes as ct
from pathlib import Path
import sys
from time import process_time

import numpy as np

from fm1577_common import ROOT, awake, legal, read, replay, write
from ore1638_checks import legal_witness
from ps1648_selector import Profile, load_model
from sr1652_panel import reading_hash
from sr1652_rule import candidate_score

WORK = ROOT / "generated/suffixscore770_1666"
LIBRARY = WORK / "tmp/graph.dylib"
MODELS = ROOT / "results/poolselect_1648_20261123"


class NativePool:
    def __init__(self, packet, key, deadline, repairs):
        self.packet, self.key, self.deadline = packet, key, deadline
        self.n, a, sites = (packet[k] for k in ("n", "a", "sites"))
        cipher, self.crib = packet["ciphertext"], packet["crib"]
        assert 2 <= a <= 27 and a <= self.n <= 29 and len(sites) == len(set(sites)) == a
        assert all(0 <= site < self.n for site in sites) and not packet["names"] and not packet["moves"]
        assert len(cipher) == len(self.crib) == 9
        assert sorted(key["q"]) == list(range(self.n)) and len(key["T"]) == a
        assert all(legal(row, x, sites, "W4", self.n) for x, row in enumerate(key["T"]))
        assert 0 <= repairs <= 2
        self.hidden = 0
        self.opened = []
        for b, (body, known) in enumerate(zip(cipher, self.crib, strict=True)):
            assert len(body) == len(known) and all(0 <= glyph < self.n for glyph in body)
            cut = next((i for i, x in enumerate(known) if x is None), len(known))
            assert all(0 <= x < a for x in known[:cut]) and all(x is None for x in known[cut:])
            self.hidden += len(body)-cut
            if cut < len(body) and len(body) > 4:
                self.opened.append(b)
        self.native = ct.CDLL(str(LIBRARY)).ss1666_search
        self.native.argtypes = ([ct.c_int, ct.c_int] + [ct.c_char_p] * 5 + [
            ct.POINTER(ct.c_int), ct.c_char_p, ct.c_int, ct.c_double,
            ct.POINTER(ct.c_double), ct.POINTER(ct.c_double), ct.POINTER(ct.c_uint8),
            ct.c_char_p, ct.POINTER(ct.c_uint8)])
        self.native.restype = ct.c_int
        self.parameters = (self.n, a, bytes(key["q"]), b"".join(map(bytes, key["T"])), bytes(sites),
                           b"".join(map(bytes, cipher)),
                           b"".join(bytes(255 if x is None else x for x in body) for body in self.crib),
                           (ct.c_int * 9)(*map(len, cipher)))
        self.repairs = repairs

    def certificate(self, suffix):
        suffix = iter(suffix)
        text = [[next(suffix) if x is None else x for x in body] for body in self.crib]
        rows = (ct.c_uint8 * (self.n*self.packet["a"]))()
        status = self.native(*self.parameters, b"", self.repairs, self.deadline, None, None, None,
                             b"".join(map(bytes, text)), rows)
        if status == 2:
            return None
        assert status == 0, f"Graph witness unavailable, native status {status}"
        certificate = dict(q=self.key["q"], T=[list(rows[i:i+self.n]) for i in range(0, len(rows), self.n)],
                           plaintext=text)
        assert sum(a != b for a, b in zip(certificate["T"], self.key["T"], strict=True)) <= self.repairs
        assert legal_witness(self.packet, certificate) == replay(self.packet, certificate, "W4") == 9
        return certificate

    def summarize(self, table, progress):
        summary = (ct.c_double * 8)()
        texts = (ct.c_uint8 * (2*self.hidden))()
        assert table.shape == (27**5,) and table.dtype == np.float64 and table.flags.c_contiguous
        status = self.native(*self.parameters, bytes(progress), self.repairs, self.deadline,
                             table.ctypes.data_as(ct.POINTER(ct.c_double)), summary, texts, None, None)
        assert status in (0, 2), f"Native graph error {status}"
        if status == 2:
            return dict(status="TIME_CAP")
        count, variable, scored = map(int, summary[:3])
        best, second, ties, qlo, qhi = summary[3:]
        top = []
        for i in range(min(2, count)):
            candidate = self.certificate(texts[i*self.hidden:(i+1)*self.hidden])
            if candidate is None:
                return dict(status="TIME_CAP", partial_summaries="Top reading replay reached deadline")
            top.append(candidate)

        has_stock_score = count >= 2 and scored > 0
        winner = 0 if has_stock_score and ties == 1 else None
        if has_stock_score:
            index = (count-1)*0.95
            q95 = float(np.quantile([qlo, qhi], index-int(index)))
            profile = Profile(count, variable, scored, best, None, q95, best-q95, best-second,
                              winner, int(ties))
        else:
            profile = Profile(count, variable, scored, None, None, None, None, None, None, 0)

        eligible = None
        if (count == 1 or winner is not None) and self.opened:
            eligible = dict(certificate=top[0],
                            **candidate_score(table, self.packet, top[0], self.opened))
        scores = [best, second][:len(top)] if has_stock_score else [None]*len(top)
        return dict(status="COMPLETE", top=top, top_scores=scores,
                    profiles={"5": dict(evidence=profile.evidence(), best=top[0] if winner is not None else None,
                                        sha256=reading_hash(top[0]) if winner is not None else None)},
                    rank_inputs=[qlo, qhi] if has_stock_score else None,
                    absolute=dict(eligible=eligible))


def run(request, output, deadline):
    start, cpu = awake(), process_time()
    case = read(request)
    packet, key, language = (case[k] for k in ("packet", "key", "language"))
    progress = output.with_suffix(".progress.json")
    table = load_model(MODELS / f"model_{language}.ngram.gz")[5]
    result = NativePool(packet, key, deadline, case.get("repairs", 2)).summarize(table, progress)
    if awake() >= deadline:
        result["status"] = "TIME_CAP"
    result.update(awake_seconds=awake()-start, cpu_seconds=process_time()-cpu,
                  graph=read(progress) if progress.exists() else {})
    write(output, result)


if __name__ == "__main__":
    request, output, deadline = sys.argv[1:]
    run(Path(request), Path(output), float(deadline))
