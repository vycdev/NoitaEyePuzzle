"""Adapt the pinned prose buffer to the 1658 generator's mutable row API."""

from lf1659_run import OUT, committed, confirmation, load_prose, seal_pins, stage
import lf1659_run


def freeze():
    return dict(status="FROZEN",
                change="Convert normalized bytes to a list before the stock 1658 source mutates row slices.",
                scope="Representation only. Resume the committed protocol from its original seeds.",
                pins=seal_pins(["scripts/lf1659_resume.py", OUT / "PROTOCOL.json", OUT / "STAGE2_ADAPTER_STOP.json"]))


def confirm():
    committed("ADAPTER_CORRECTION")
    lf1659_run.load_prose = lambda book: list(load_prose(book))
    return confirmation()


if __name__ == "__main__":
    import sys

    action, = sys.argv[1:]
    name, work = {"freeze": ("ADAPTER_CORRECTION", freeze), "confirm": ("STAGE2", confirm)}[action]
    stage(name, work)
