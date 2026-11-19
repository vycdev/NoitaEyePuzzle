"""Reuse only the published 1414 synthetic generator's pure functions."""
import ast
import collections
from pathlib import Path
import random
import re
import unicodedata

from lb1394_common import LENGTHS
from sc1409_replay_io import read, verify

GEOMETRY = Path("results/eyegeom_1279_20261110/EYE_GEOMETRY.json")
OPENED = Path("results/w4exact_1414_20261118/PLANT_FREEZE.json")
NODES = [(2, [(0, 1, 2), (3, 4, 5, 6, 7, 8)]),
         (5, [(3,), (4, 6, 7, 8), (5,)]), (9, [(4,), (6, 7, 8)]),
         (20, [(6,), (7,), (8,)]), (24, [(0,), (1,), (2,)])]


def definitions(path, names, namespace):
    path = Path("scripts") / path
    nodes = [node for node in ast.parse(path.read_text()).body
             if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    assert {node.name for node in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), namespace)


def sampler(catalogue):
    import numpy

    ns = dict(ROOT=Path.cwd(), G=Path(catalogue["path"]).parent,
              ABC="abcdefghijklmnopqrstuvwxyz ", L=LENGTHS, NODES=NODES,
              np=numpy, random=random, collections=collections, re=re,
              unicodedata=unicodedata, read=read)
    assert verify(catalogue)["path"].endswith("moves.npz")
    definitions("tq1283_common.py", ("normalize", "readers", "inverse", "defect", "encrypt", "decrypt"), ns)
    definitions("tq1283_model.py", ("Union", "source"), ns)
    definitions("hw1321_run.py", ("support", "legal", "fullrow", "wkey"), ns)
    return ns


def replay_generator(catalogue, lane1):
    rows = read(OPENED)["cases"]
    ns = sampler(catalogue)
    row = rows["en1"]["generator_replay"]
    seed = row["seed"]
    spec = verify(row["source"])
    book = Path(spec["path"]).read_text()
    text, offsets = ns["source"](book, seed)
    key, attempts = ns["wkey"](seed + 10**13)
    answer = verify(rows["en1"]["answer"] | {"path": str(lane1 / rows["en1"]["answer"]["path"])})
    packet = rows["en1"]["rungs"]["50"]["packet"]
    packet = verify(packet | {"path": str(lane1 / packet["path"])})
    assert dict(key, plaintext=text) == read(answer["path"])
    cipher = read(packet["path"])["ciphertext"]
    assert ns["encrypt"](text, key, 29) == cipher
    assert ns["decrypt"](cipher, key, 29) == text
    assert len(attempts) == 27 and len(offsets) == 1 + sum(len(children) for _, children in NODES)
    return dict(case="en1", seed=seed, source_id=row["source_id"], source=spec,
                answer=answer, regenerated_messages=9, regenerated_characters=1027)
