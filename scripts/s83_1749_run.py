"""Run the opened 83-card practice bracket with the frozen v4w search."""
from pathlib import Path

from fp1737_checks import pre_read
from fp1737_opened import STARTS
from ft1578_runtime import awake, environment, free_disk, interruptible, pin, read
from s83_1739_panel import Panel
import s83_1739_panel as inherited_panel
from s83_1739_work import configure, proposal_signature
from s83_1749_checks import FREEZE_PATH, OUT, WORK, checkpoint, deadline
from s83_1749_inputs import cuts, make_shuffle, opened_draw, packet_pair, sources
from se1731_panel import checked, confirm_pushed, publish
from se1736_grade import assess, split
import sh1723_run as frozen

BRACKET_SECONDS = 6000
CLOSEOUT_RESERVE = 420
SHUFFLE_RESERVE = 1650  # The 1739 controls took 1,524 and 1,547 awake seconds.


class Runner(Panel):
    def __init__(self, end, session=1):
        self.rule = read(FREEZE_PATH)
        self.session = session
        self.work = True
        self.directory = WORK / "workers"
        self.end = end
        inherited_panel.OUT = OUT
        inherited_panel.checkpoint = lambda name, **fields: checkpoint(name, self.session, **fields)
        configure(self.directory, end)
        self.schedule = read(frozen.SCHEDULE)["starts"]
        assert tuple(self.rule["start_order"]) == STARTS

    def set_end(self, end):
        self.end = end
        frozen.deadline = lambda _: end + 300

    def solve(self, tag, specs, reuse=None):
        if awake() >= self.end:
            return None
        pair = tuple(checked(specs[field]) for field in ("packet", "root"))
        prefix = checked(specs["proposal_packet"]), pair[1]
        signature = proposal_signature(prefix)
        assert signature == specs["proposal_signature"]
        chosen_path = OUT / f"PROPOSALS_{tag}.json"
        if reuse is None:
            proposal = self.propose(tag, prefix, signature)
        else:
            source = read(OUT / f"PROPOSALS_{reuse}.json")
            assert source["input_signature"] == signature and source["status"] == "SELECTED"
            assert pin(pair[0])["sha256"] != read(OUT / f"DECISION_{reuse}.json")["packet"]["sha256"]
            proposal = checkpoint(chosen_path.stem, self.session, status="REUSED", case=tag, source_case=reuse,
                                  input_signature=signature, source_proposal=pin(OUT / f"PROPOSALS_{reuse}.json"),
                                  selection=source["selection"], cpu_seconds=0, starts=[])
        if proposal is None:
            return None
        selected = proposal["selection"]
        info = dict(case=tag, packet=specs["packet"], root=specs["root"], proposal_summary=pin(chosen_path),
                    proposal_cpu_seconds=proposal["cpu_seconds"], proposal_reused_from=reuse,
                    selected_start=selected["index"], supplied_replay=selected["hits"],
                    pre_read=pre_read(read(pair[0]), read(checked(selected["proposal"]))), read_cpu_budget=1500)
        result = frozen.read_case(tag, self.session, pair, selected)
        if result is None:
            checkpoint(f"LIMIT_{tag}", self.session, status="STAGE_LIMIT_IN_READER", **info)
            return None
        return info | result


def grade_case(row, answer):
    packet = read(checked(row["packet"]))
    key = read(checked(row["witness"])) if row.get("witness") else None
    result = assess(packet, answer, key) if key else dict(qualifies=False, correct=None)
    if not result["qualifies"]:
        selected = read(checked(row["proposal_summary"]))["selection"]
        guess = read(checked(selected["proposal"]))
        detail = split(packet, guess, answer, checked(selected["soft"]))
        used = sorted({x for body in answer["plaintext"] for x in body[:-1] if x})
        detail["wrong_reset_names"] = len(detail["wrong_reset_slots"])
        detail["all_used_planted_menu_ranks"] = {
            x: guess["rankings"][x].index(answer["T"][x]) + 1
            if answer["T"][x] in guess["rankings"][x] else None for x in used}
        result["oracle"] = detail
    return result


def shuffle_grade(row):
    return dict(keyless=row["witness"] is None,
                full_budget_or_proof=row["cpu_seconds"] >= 1499.95 or row["status"] == "PROVED_KEYLESS")


def bracket_rule():
    rule_path = OUT / "BRACKET_PROTOCOL.json"
    if rule_path.exists():
        confirm_pushed(rule_path)
        return read(rule_path)
    assert read(OUT / "STAGE0.json")["status"] == "PASS" and awake() < deadline()
    frozen_rule = read(FREEZE_PATH)
    rule = checkpoint("BRACKET_PROTOCOL", status="FROZEN_BEFORE_DRAW", freeze=pin(FREEZE_PATH),
                      books=sources(), scripts=[pin(Path(__file__).resolve()),
                          pin(Path(__file__).with_name("s83_1749_inputs.py").resolve())],
                      ordered_rungs=dict(first=720, if_both_read=630, otherwise=780, maximum=3),
                      cuts={rung: cuts(rung) for rung in (720, 630, 780)},
                      mask_rule="Scale the 840-letter cuts, distributing remainders by message order on ties.",
                      readers="floor(83*x/27)", geometry=frozen_rule["geometry"], law="L1249", cards=83,
                      read_minimum=1007, exact_replay_messages=9,
                      opened_shuffle="English, at the lowest completely read rung; use exact-input proposal reuse.",
                      reuse=frozen_rule["reuse"], reader=frozen_rule["reader"],
                      work_counts=frozen_rule["work_counts"], qualification=frozen_rule["qualification"],
                      cutoff=30, cutoff_use="Report only", awake_limit=BRACKET_SECONDS,
                      alternate_with_pass_control_reserve=SHUFFLE_RESERVE,
                      workers=2, sealed_order=frozen_rule["order"], session_rule=frozen_rule["session_rule"],
                      scope="Synthetic practice only")
    publish("Freeze the 83-card practice bracket before drawing text", [rule_path, OUT / "START.json",
            OUT / "STAGE0_START.json", OUT / "STAGE0.json", Path(__file__).resolve(),
            Path(__file__).with_name("s83_1749_inputs.py").resolve(),
            Path(__file__).with_name("s83_1749_checks.py").resolve()])
    return rule


def bracket():
    rule = bracket_rule()
    start = read(OUT / "STAGE1_START.json") or checkpoint("STAGE1_START", status="RUNNING", free_bytes=free_disk())
    end = min(deadline() - CLOSEOUT_RESERVE, start["awake_seconds"] + deadline() - 14400 + BRACKET_SECONDS)
    assert awake() < end
    intake = opened_draw(rule)
    runner = Runner(end)
    tested = {}

    def rung(count, stop):
        runner.set_end(stop)
        tests = {}
        for lang in ("en", "fi"):
            tag = f"open-{lang}{count}"
            path = OUT / f"DECISION_{tag}.json"
            row = read(path)
            if row is None:
                specs = intake["inputs"][f"open-{lang}"][str(count)]
                answer = read(checked(intake["answers"][f"open-{lang}"]))
                result = runner.solve(tag, specs)
                if result is None:
                    limit = read(OUT / f"LIMIT_{tag}.json")
                    if limit:
                        row = limit | dict(grade=grade_case(limit, answer))
                    else:
                        progress = runner.directory / f"{tag}.starts.json"
                        row = dict(case=tag, status="STAGE_LIMIT_BEFORE_SELECTION", correct=None,
                                   completed_starts=pin(progress) if progress.exists() else None)
                    checkpoint(path.stem, **{k: v for k, v in row.items()
                                           if k not in ("session", "utc", "awake_seconds", "remaining_awake_seconds")})
                else:
                    row = checkpoint(path.stem, **result, grade=grade_case(result, answer))
            tests[lang] = row
        both = all(row.get("grade", {}).get("qualifies") for row in tests.values())
        tested[count] = dict(both_read=both, cases=tests)
        checkpoint(f"RUNG_{count}", status="BOTH_READ" if both else "DID_NOT_READ_BOTH", **tested[count])
        return both

    first = rung(720, end)
    rung(630 if first else 780, end - SHUFFLE_RESERVE if first else end)
    lowest = min((count for count, row in tested.items() if row["both_read"]), default=None)
    null, r_star = None, None
    if lowest is not None and awake() < end:
        runner.set_end(end)
        tag = f"open-shuffle{lowest}"
        match = f"open-en{lowest}"
        packet = read(checked(intake["inputs"]["open-en"][str(lowest)]["packet"]))
        shuffled, changes = make_shuffle(packet, lowest, intake["shuffle_seed"])
        specs = packet_pair(tag, shuffled, WORK / "opened", lowest)
        result = runner.solve(tag, specs, reuse=match)
        if result is not None:
            null = checkpoint(f"DECISION_{tag}", **result, shuffled_cells=changes, grade=shuffle_grade(result))
            if all(null["grade"].values()):
                r_star = lowest
        else:
            null = dict(status="STAGE_LIMIT_BEFORE_FULL_SHUFFLE_DECISION", packet=specs,
                        detail=read(OUT / f"LIMIT_{tag}.json"))
    elif lowest is not None:
        null = dict(status="STAGE_LIMIT_BEFORE_SHUFFLE")
    checkpoint("BRACKET", status="R_STAR_ESTABLISHED" if r_star else "NO_R_STAR", r_star=r_star,
               lowest_opened_pair_read=lowest, rung_order=list(tested), rungs=tested, shuffle=null,
               inputs=pin(OUT / "OPENED_INPUTS.json"), rule=pin(OUT / "BRACKET_PROTOCOL.json"),
               stage_limit_awake=BRACKET_SECONDS, feasibility_only=True)
    paths = [OUT / f"{name}.json" for name in ("STAGE1_START", "OPENED_INPUTS", "BRACKET")]
    for count in tested:
        paths.append(OUT / f"RUNG_{count}.json")
        paths.extend(OUT / f"DECISION_open-{lang}{count}.json" for lang in ("en", "fi"))
    for tag in [f"open-{lang}{count}" for count in tested for lang in ("en", "fi")] + [f"open-shuffle{lowest}"]:
        for prefix in ("PROPOSALS", "LIMIT"):
            path = OUT / f"{prefix}_{tag}.json"
            if path.exists():
                paths.append(path)
    if null and "case" in null:
        paths.append(OUT / f"DECISION_{null['case']}.json")
    publish("Checkpoint the opened 83-card practice bracket", paths)


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    bracket()
