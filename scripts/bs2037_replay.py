"""Regenerate and hash the missing 1323 synthetic packet and score archive."""

import ast
import collections
from hashlib import sha256
import json
import random
import re
import unicodedata

import numpy as np

from bs2037_score import FORBIDDEN, GAPS, count_gaps, independent, unit


LEGACY = "results/readerstep_1323_20261111"
GEOMETRY = "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
SOURCES = "results/eyegeom_1279_20261110/SOURCES.json"
MANIFEST = f"{LEGACY}/BULK_MANIFEST.json"
PACKET = "generated/rs1323/packets/2_en_L1249_0.json"
METRICS = "generated/rs1323/metrics/2_en_L1249.json"
CODE = ("scripts/rs1323_common.py", "scripts/rs1323_run.py", "scripts/eg1279_priors.py",
        "scripts/eg1279_common.py", "scripts/eg1279_generator.py")


def replay(root, read, pin, check):
    # The historic run modules create scratch on import. Load only pure definitions.
    def definitions(path, names, namespace):
        selected = [node for node in ast.parse(path.read_text()).body
                    if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
        assert {node.name for node in selected} == names
        exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), "exec"), namespace)

    lengths = [98, 102, 117, 101, 136, 123, 118, 119, 113]
    nodes = [(2, [(0, 1, 2), (3, 4, 5, 6, 7, 8)]), (5, [(3,), (4, 6, 7, 8), (5,)]),
             (9, [(4,), (6, 7, 8)]), (20, [(6,), (7,), (8,)]), (24, [(0,), (1,), (2,)])]
    corpora = []
    for b in read(SOURCES)["books"]:
        if b["language"] != "en":
            continue
        assert pin(b["body"]["path"]) == b["body"]
        raw = (root / b["body"]["path"]).read_text()
        normalized = unicodedata.normalize("NFKD", raw.lower())
        clean = re.sub("[^a-z]+", " ", "".join(c for c in normalized if not unicodedata.combining(c))).strip()
        corpora.append((b["id"], [26 if c == " " else ord(c) - 97 for c in clean]))
    geometry = read(GEOMETRY)
    legacy = dict(ROOT=root, N=83, A=27, L=lengths, NODES=nodes, random=random,
                  collections=collections, corpora=lambda: {"en": corpora}, geometry=lambda: geometry,
                  defs=definitions, np=np, GAPS=GAPS, FORBIDDEN=FORBIDDEN)
    for path, names in (
        (CODE[0], {"layout", "keyspace", "encode", "roundtrip", "plant", "contrast", "statistic"}),
        (CODE[1], {"seed_for"}), (CODE[2], {"opening", "lcp"}),
        (CODE[3], {"Union", "partition"}), (CODE[4], {"tree_source", "source"}),
    ):
        definitions(root / path, names, legacy)
    legacy["PAIRS"] = [(i, j, legacy["opening"](i, j)) for i in range(9) for j in range(i + 1, 9)]

    def serialized(data):
        return (json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode()

    def verify(data, path):
        raw = serialized(data)
        result = dict(path=path, bytes=len(raw), sha256=sha256(raw).hexdigest())
        assert result == receipt[path], (result, receipt[path])
        return result

    receipt = {row["path"]: row for row in read(MANIFEST)["files"] if row["path"] in (PACKET, METRICS)}
    rows = []
    for i in range(10):
        check()
        seed = legacy["seed_for"](2, 0, "L1249", i)
        sheet = legacy["plant"]("en", "L1249", seed, i)
        ciphertext = sheet["ciphertext"]
        counts, opportunities = count_gaps(ciphertext)
        result = unit(counts, opportunities)
        del result["unique_top"]
        result.update(gaps=GAPS.tolist(), counts=counts.tolist(), opportunities=opportunities.tolist(),
                      cuts=[max([0] + [d for _, j, d in legacy["PAIRS"] if j == b]) for b in range(9)])
        assert result == legacy["statistic"](ciphertext)
        if i == 0:
            assert np.array_equal((counts, opportunities), independent(ciphertext))
            packet_pin = verify(sheet, PACKET)
        rows.append(dict(index=i, **{key: sheet[key] for key in (
            "language", "law", "seed", "spacing", "orientation", "book", "reader_attempts")}, **result))
    return dict(packet=packet_pin, vectors=verify(rows, METRICS), exact_vectors=len(rows),
                first_index=0, first_score=rows[0]["max_z"], first_spacing=rows[0]["top_spacing"])
