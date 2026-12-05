"""Call the historical synthetic-safe functions without running their entry points."""

import importlib.util
import sys
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace


ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / "scripts/work"


def load_source(item, name):
    path = WORK / item / (name + ".py")
    qualified = f"w326_{item}_{name}"
    spec = importlib.util.spec_from_file_location(qualified, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[qualified] = module
    spec.loader.exec_module(module)
    return module


@contextmanager
def local_imports():
    # The historical scripts are standalone and use the same local import names.
    names = ("replay", "trial", "plants")
    old = {name: sys.modules.get(name) for name in names}
    try:
        yield
    finally:
        for name, value in old.items():
            if value is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = value


def load_adapter(item):
    with local_imports():
        replay = sys.modules["replay"] = load_source(item, "replay")
        if item == "W170":
            sys.modules["plants"] = load_source(item, "plants")
        if item == "W222":
            sys.modules["plants"] = load_source("W170", "plants")
        trial = sys.modules["trial"] = load_source(item, "trial")
        row = load_source(item, "row_pairs") if item == "W279" else None
    adapter = SimpleNamespace(trial=trial, replay=replay, row=row)
    assert trial.replay is replay
    if row:
        assert row.trial is trial and row.replay is replay
    return adapter


ADAPTERS = {item: load_adapter(item) for item in ("W004", "W170", "W222", "W279")}
ALPHABET = ADAPTERS["W004"].trial.ALPHABET
assert len(set(ALPHABET)) == 83
assert all(data.trial.ALPHABET == ALPHABET for data in ADAPTERS.values())


def menu(arm):
    data = ADAPTERS[arm.split("-")[0]]
    return tuple(data.row.MENU if arm.endswith("-row") else data.trial.MENU)


def encode(arm, geom, setting, chart, text, frame):
    """Use the historical independent forward channel, including frame copy."""
    replay = ADAPTERS[arm.split("-")[0]].replay
    if arm == "W004":
        return [frame] + replay.encode(text, *setting, chart)
    if arm == "W170":
        return replay.encode(text, frame, setting, chart)
    if arm == "W222":
        mask, keyword, reset = setting
        return replay.encode(text, frame, keyword, reset, mask, chart, geom.pairs)
    width, endian, mode = setting
    delta = 111 if mode == "add" else -111
    raw = [frame]
    spans = geom.spans if arm.endswith("-row") else ((0, len(text)),)
    for start, stop in spans:
        raw.extend(replay.encode(text[start:stop], width, endian, delta, mode != "digitwise", chart))
    return raw


def decode(arm, geom, setting, chart, raw, tables=None):
    trial = ADAPTERS[arm.split("-")[0]].trial
    if arm == "W004":
        return trial.decrypt(raw[1:], *setting, chart)
    if arm == "W170":
        if tables is None:
            tables = trial.inverse(trial.chart_pair(chart))
        return trial.decode(raw[1:], raw[0], setting, tables)
    if arm == "W222":
        return trial.decode(raw[1:], geom.pairs, setting, chart)
    if arm.endswith("-row"):
        return "".join(trial.decode(raw[start + 1:stop + 1], setting, chart)
                       for start, stop in geom.spans)
    return trial.decode(raw[1:], setting, chart)


def panel(raw, geom):
    source = ADAPTERS["W279"]
    rows = ADAPTERS["W222"].replay.scatter(raw, geom.stencil)
    return source.trial.Panel(raw, rows, geom.sites)


def offered_menu(arm, geoms, chart, raws, registers):
    """Execute the actual report-producing adapters, retaining their output order."""
    source = ADAPTERS[arm.split("-")[0]]
    names = ("S1", "S2")
    if arm == "W004":
        rows = {name: raw[1:] for name, raw in zip(names, raws)}
        return [(tuple(entry["plaintexts"].values()), None) for entry in
                source.trial.run_menu(rows, rows, chart)]
    if arm == "W170":
        return [(tuple(entry["texts"].values()),
                 {name: value for name, value in entry.items() if name != "texts"})
                for entry in source.trial.run_menu(
                    {name: raw[1:] for name, raw in zip(names, raws)},
                    {name: raw[0] for name, raw in zip(names, raws)},
                    dict(zip(names, raws)), registers, chart, eye=True)]
    if arm == "W222":
        details = {name: {"frame": raw[0], "pairs": geom.pairs, "stencil": geom.stencil}
                   for name, raw, geom in zip(names, raws, geoms)}
        rows = [source.replay.scatter(raw, geom.stencil) for raw, geom in zip(raws, geoms)]
        return [(tuple(texts), source.trial.metrics(texts))
                for texts in source.trial.apply_menu([raw[1:] for raw in raws], details, chart, rows)]
    panels = {name: panel(raw, geom) for name, raw, geom in zip(names, raws, geoms)}
    if arm.endswith("-row"):
        texts_by_setting = []
        for setting in source.row.MENU:
            texts = {name: source.row.decode_and_verify(panels[name], list(geom.spans), setting, chart)
                     for name, geom in zip(names, geoms)}
            # Same per-panel and pooled palette fields as row_pairs.main.
            scores = {name: sum(char in source.trial.HEAD for char in text)
                      for name, text in texts.items()}
            texts_by_setting.append((tuple(texts.values()), {"palette": sum(scores.values()),
                                                            "palette_by_body": scores}))
        return texts_by_setting
    return [(tuple(texts.values()), {"palette": source.trial.density(texts)})
            for texts in source.trial.run_menu(panels, chart)]
