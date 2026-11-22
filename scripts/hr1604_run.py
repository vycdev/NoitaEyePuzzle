"""Run the frozen HIDDENREAD29 synthetic panel and retain sealed receipts."""

from collections import Counter
from dataclasses import dataclass, field
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys

from cf1583_worker import prefix_packet
from cl1466_engine import load_case
from fm1577_common import awake, replay, utc
from hr1604_runtime import (ASSETS, ENDING_CAP, FIRST_CAP, OUT, PLANTS, REF, REFUTE_CAP, RESERVE,
                            ROOT, SECOND_CAP, UNSAT, WORK, before, checked, checkpoint,
                            pin, read, remaining, setup, timed, write)
from lr1434_score import Model
import pf1474_select as c1
from sc1409_replay_io import text_hash

BUDGET_STATUSES = {"TIME_CAP", "CAPPED", "MEMORY_CAP", "DEADLINE_NOT_LAUNCHED"}
PLANT_RESERVE = 1200


@dataclass
class Cell:
    known: int
    plant: str
    shuffle: bool
    layouts: dict
    full_survivors: int
    packet_pin: dict
    refutations: list = field(default_factory=list)
    phase_a: list = field(default_factory=list)
    endings: list = field(default_factory=list)
    certificates: list = field(default_factory=list)
    prefix_count: int = 0
    grade: dict | None = None
    seal: dict | None = None

    @property
    def tag(self):
        return f"{self.known}-{self.plant}" + ("-shuffle" if self.shuffle else "")

    @property
    def path(self):
        return ROOT / self.packet_pin["path"]

    def layout_paths(self, layout):
        base = read(self.path) | {"sites": self.layouts[layout]}
        path = WORK / "packets" / f"{self.tag}-{layout}.json"
        cut_path = path.with_suffix(".prefix.json")
        write(path, base)
        write(cut_path, prefix_packet(base))
        return path, cut_path

    def refute(self):
        checked(self.path, self.packet_pin)
        for layout in sorted(self.layouts):
            _, path = self.layout_paths(layout)
            trial, raw = timed(f"R-{self.tag}-{layout}", REFUTE_CAP, "worker", "root", path)
            status = trial["status"]
            assert status in UNSAT | BUDGET_STATUSES | {"ROOT_COMPLETE"}
            self.refutations.append(dict(layout=layout, status=status, timing=trial, detail=raw))
        known = {row["layout"]: row["status"] for row in self.refutations}
        order = sorted(layout for layout, status in known.items() if status not in UNSAT)
        self.seal = dict(packet=self.packet_pin, utc=utc(), survivor_order=order,
                         layout_status=known, full_text_survivors=self.full_survivors,
                         refuter_counts=dict(Counter(known.values())))
        path = OUT / f"ORDER_{self.tag}.json"
        write(path, self.seal)
        if not self.shuffle:
            timing, check = timed(f"layout-{self.tag}", 10, "grade", self.plant, "layout",
                                  self.path, path)
            if timing["status"] == "UNSOUND":
                return "HIDDENREAD-UNSOUND"
            if timing["status"] != "PASS":
                return "DEADLINE"
            assert check["archived_key_messages"] == 9
        print(f"{self.tag} root survivors {len(order)}/{len(known)}, full text {self.full_survivors}",
              flush=True)
        return "PASS"

    def phase_a_job(self, layout, pass_name, budget):
        if budget < (SECOND_CAP if pass_name == "second" else FIRST_CAP) and not (
                self.known == 960 and self.plant == "fi0" and not self.shuffle):
            return "DEADLINE_NOT_LAUNCHED"
        name = f"A-{self.tag}-{layout}-{pass_name}"
        full_path = WORK / "packets" / f"{self.tag}-{layout}.json"
        prefix = full_path.with_suffix(".prefix.json")
        trial, raw = timed(name, budget, "worker", pass_name, prefix)
        key = raw.pop("certificate", None)
        status = trial["status"]
        assert status in UNSAT | BUDGET_STATUSES | {"SAT"}
        self.phase_a.append(dict(layout=layout, pass_name=pass_name, timing=trial, detail=raw))
        if status != "SAT":
            return status
        assert key is not None and replay(read(prefix), key, "W4") == 9
        self.prefix_count += 1
        prior = OUT / f"PREFIX_{self.tag}-{layout}-{pass_name}.json"
        write(prior, dict(certificate=key))
        self.phase_a[-1]["prefix_certificate"] = pin(prior)
        ending_args = ("shuffle",) if self.shuffle else ()
        ending_timing, output = timed(f"B-{self.tag}-{layout}-{pass_name}", ENDING_CAP, "worker",
                                      "end", full_path, prior, *ending_args)
        witnesses = output.pop("certificates", [])
        self.endings.append(dict(layout=layout, timing=ending_timing, detail=output,
                                 certificates=len(witnesses)))
        packet = read(full_path)
        for index, complete in enumerate(witnesses, 1):
            assert complete["readers"] == self.layouts[layout]
            assert replay(packet, complete, "W4") == 9
            certificate_path = OUT / f"CERT_{self.tag}-{layout}-{pass_name}-{index}.json"
            write(certificate_path, complete)
            self.certificates.append(dict(layout=layout, certificate=pin(certificate_path),
                                          text_sha256=text_hash(complete["plaintext"]),
                                          origin="exact" if output["exact_fallback"] else "direct"))
        print(f"{self.tag} {layout} {pass_name} SAT, full certificates {len(witnesses)}", flush=True)
        return "HIDDENREAD-UNSOUND" if self.shuffle and witnesses else status

    def solve(self):
        order = self.seal["survivor_order"]
        pilot_guard = (self.known == 960 and self.plant == "fi0" and not self.shuffle
                       and len(order) > 3*self.full_survivors)
        started = awake()
        phase1 = {}
        for pass_name in ("first", "second"):
            candidates = order if pass_name == "first" else [
                layout for layout in order if phase1.get(layout) in BUDGET_STATUSES][:3]
            for layout in candidates:
                cap = FIRST_CAP if pass_name == "first" else SECOND_CAP
                if pilot_guard and self.prefix_count == 0:
                    pilot_left = 900 - (awake()-started)
                    if pilot_left < 1:
                        return "HIDDENREAD-CAPS"
                    cap = min(cap, pilot_left)
                if not self.shuffle and self.plant == "en1" and cap + RESERVE + PLANT_RESERVE > remaining():
                    return "DEADLINE"
                status = self.phase_a_job(layout, pass_name, cap)
                if status == "HIDDENREAD-UNSOUND":
                    return status
                if status == "DEADLINE_NOT_LAUNCHED":
                    return "DEADLINE"
                if pass_name == "first":
                    phase1[layout] = status
        if pilot_guard and self.prefix_count == 0:
            return "HIDDENREAD-CAPS"
        return "PASS"

    def close(self, status):
        picked, rule, rankings = None, "abstain", []
        if self.certificates and not self.shuffle:
            picked, rule, rankings = choose(self.path, self.plant[:2], self.certificates)
        close = dict(status=status, utc=utc(), packet=self.packet_pin, known=self.known,
                     plant=self.plant, shuffle=self.shuffle, refutation=self.seal,
                     refutations=self.refutations, phase_a=self.phase_a, ending=self.endings,
                     prefix_keys=self.prefix_count, certificates=self.certificates,
                     C1=rule, pick=picked, rankings=rankings,
                     phase_a_awake_seconds=round(sum(x["timing"].get("awake_seconds", 0)
                                                      for x in self.phase_a), 3),
                     phase_a_cpu_seconds=round(sum(x["timing"].get("cpu_seconds", 0)
                                                    for x in self.phase_a), 3),
                     phase_a_peak_rss_bytes=max((x["timing"].get("peak_rss_bytes", 0)
                                                 for x in self.phase_a), default=0),
                     search_peak_rss_bytes=max((x["timing"].get("peak_rss_bytes", 0)
                                                for x in self.refutations + self.phase_a + self.endings),
                                               default=0))
        path = OUT / f"CELL_{self.tag}.json"
        write(path, close)
        if not self.shuffle and status != "HIDDENREAD-UNSOUND":
            timing, self.grade = timed(f"grade-{self.tag}", 10, "grade", self.plant, "score",
                                       self.path, path)
            if timing["status"] != "PASS":
                self.grade = None
            else:
                write(OUT / f"GRADE_{self.tag}.json", self.grade | {"seal": pin(path), "timing": timing})
        return close | {"grade": self.grade}


def choose(path, language, certificates):
    c1.ASSETS = ASSETS
    case = load_case(path)
    case.lm, case.source_model = c1.paths(language)
    model = Model(case)
    entries = {}
    for row in certificates:
        key = read(ROOT / row["certificate"]["path"])
        text = key["plaintext"]
        flat = bytes(x for body in text for x in body)
        if flat not in entries:
            entries[flat] = dict(witness=key, flat=flat, text_sha256=row["text_sha256"],
                                 certificate=row["certificate"], old4=model.score(text, 4),
                                 S=model.score(text))
    ordered = sorted(entries.values(), key=lambda row: -row["S"])
    for i, row in enumerate(ordered, 1):
        row["rank"] = i
    pool = c1.Pool(path, case, ordered, {})
    selected, rule = c1.choose_c1(pool, c1.ranked(pool))
    return (selected["certificate"] if selected else None, rule,
            [{k: v for k, v in row.items() if k not in {"flat", "witness"}} for row in ordered])


def panel(known):
    stage0 = read(OUT / "STAGE0.json")
    layouts = {row["id"]: row["readers"] for row in read(REF / "LAYOUTS.json")}
    assert len(layouts) == len({tuple(x) for x in layouts.values()}) == 82
    roots, shuffles = {}, {}

    def run(plant, shuffle):
        previous = read(REF / f"REFUTE_{plant}.json")
        assert previous["layouts"] == 82 and not previous["unscanned"]
        source = stage0["packets"]["sources"][plant]["packets"]
        cell = Cell(known, plant, shuffle, layouts, len(previous["survivors"]),
                    source[f"{known}-shuffle" if shuffle else str(known)])
        status = cell.refute()
        if status == "PASS":
            status = cell.solve()
        return cell.close(status)

    for plant in PLANTS:
        if remaining() < RESERVE + PLANT_RESERVE and plant != "fi0":
            break
        row = roots[plant] = run(plant, False)
        if plant == "fi0":
            checkpoint(f"PILOT_{known}", status=row["status"], cell=pin(OUT / f"CELL_{known}-fi0.json"))
        if row["status"] in ("HIDDENREAD-UNSOUND", "HIDDENREAD-CAPS"):
            return rollup(known, roots, shuffles, row["status"])
    for plant in roots:
        if remaining() < RESERVE + 60:
            break
        row = shuffles[plant] = run(plant, True)
        if row["status"] == "HIDDENREAD-UNSOUND":
            return rollup(known, roots, shuffles, "HIDDENREAD-UNSOUND")
    n = sum(row["grade"] is not None and row["grade"]["qualifies"] for row in roots.values())
    silent = len(shuffles) == len(roots) and all(
        row["status"] == "PASS" and not row["certificates"] for row in shuffles.values())
    verdict = f"HIDDENREAD-READS-{known}-{n}of4" if n >= 3 and silent else "HIDDENREAD-PARTIAL"
    return rollup(known, roots, shuffles, verdict)


def rollup(known, roots, shuffles, verdict):
    def summarize(records, shuffle):
        return {plant: dict(status=row["status"],
                            survivors=len(row["refutation"]["survivor_order"]),
                            refuter_counts=row["refutation"]["refuter_counts"],
                            full_text_survivors=row["refutation"]["full_text_survivors"],
                            phase_a_awake_seconds=row["phase_a_awake_seconds"],
                            phase_a_cpu_seconds=row["phase_a_cpu_seconds"],
                            phase_a_peak_rss_bytes=row["phase_a_peak_rss_bytes"],
                            peak_rss_bytes=row["search_peak_rss_bytes"],
                            prefix_keys=row["prefix_keys"], certificates=len(row["certificates"]),
                            C1=row["C1"],
                            phase_a_statuses=dict(Counter(x["timing"]["status"] for x in row["phase_a"])),
                            picked_correct=row["grade"]["picked_correct"] if row["grade"] else None,
                            best_correct=row["grade"]["best_correct"] if row["grade"] else None,
                            qualifies=row["grade"]["qualifies"] if row["grade"] else False,
                            cell=pin(OUT / f"CELL_{known}-{plant}{'-shuffle' if shuffle else ''}.json"))
                for plant, row in records.items()}

    return dict(status=verdict, plants=summarize(roots, False), shuffles=summarize(shuffles, True),
                qualified=sum(row["grade"] is not None and row["grade"]["qualifies"]
                              for row in roots.values()))


def freeze():
    before("STAGE2")
    assert read(OUT / "STAGE0.json")["status"] == read(OUT / "STAGE1.json")["status"] == "PASS"
    sources = sorted((ROOT / "scripts").glob("hr1604_*.py"))
    for name in ("fm1577_encoding", "w4r1482_paths", "wl1585_coordinates", "cp1589_worker",
                 "cf1583_worker", "wd1579_lazy", "ck1571_transport", "fm1577_common"):
        sources.append(ROOT / "scripts" / f"{name}.py")
    checkpoint("STAGE2", status="FROZEN", plan=pin(OUT / "PLAN.md"),
               stages=[pin(OUT / f"STAGE{i}.json") for i in (0, 1)],
               files=[pin(path) for path in sources], python_sat=version("python-sat"))


def main():
    setup()
    if sys.argv[1:] == ["freeze"]:
        freeze()
        return
    assert not sys.argv[1:]
    seal = read(OUT / "STAGE2.json")
    for item in [seal["plan"], *seal["stages"], *seal["files"]]:
        checked(ROOT / item["path"], item)
    for path in (OUT / "PLAN.md", OUT / "STAGE2.json"):
        rel = path.relative_to(ROOT)
        assert path.read_bytes() == subprocess.check_output(["git", "show", f"HEAD:{rel}"])
    before("STAGE3")
    primary = panel(960)
    checkpoint("STAGE3", **primary)
    if primary["status"].startswith("HIDDENREAD-READS") and remaining() >= 3000:
        before("STAGE4")
        secondary = panel(899)
        checkpoint("STAGE4", **secondary)
    else:
        checkpoint("STAGE4", status="NOT_RUN",
                   reason="960 READS and at least 50 awake minutes both required")


if __name__ == "__main__":
    main()
