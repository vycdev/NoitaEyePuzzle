"""Freeze the opened protocol and run its two plants and matched shuffle."""
from hashlib import sha256
import secrets

from fp1737_checks import pre_read
from fp1737_opened import make_shuffle
from ft1578_runtime import ROOT, environment, interruptible, pin, read, write
from lv1779_plants import ORDER as LANGUAGES, draw, public_books, row_witnesses, true_rows
from lv1779_runtime import (FREEZE, OUT, WORK, checkpoint, configure, confirm_pushed,
                           export, propose, proposal_signature, publish, stage, tick)
from sc1409_replay_io import text_hash
from ss1686_moves import prefix_hits
import sh1723_run as frozen

ORDER = ("EN-A", "FI-A", "EN-A-shuffle")
RULE = OUT / "FREEZE.json"
SEEDS = WORK / "plants" / "opened.seeds.json"


def seed_hash(seed):
    return sha256(seed.to_bytes(16, "big")).hexdigest()


def freeze(sources, exclusions):
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    if RULE.exists():
        return read(RULE), confirm_pushed(RULE)
    stage("STAGE1")
    if not SEEDS.exists():
        write(SEEDS, {tag: secrets.randbits(128) for tag in ORDER})
        SEEDS.chmod(0o600)
    inherited = read(FREEZE)
    code_paths = [ROOT / "scripts" / f"lv1779_{name}.py"
                  for name in ("runtime", "worker", "floor", "plants", "opened")]
    rule = checkpoint(
        "FREEZE", status="FROZEN_BEFORE_OPENED_DRAWS",
        code=list(map(pin, code_paths)), check=pin(OUT / "STAGE0.json"),
        frozen_parent=pin(FREEZE), sources=sources, exclusions=exclusions,
        cases=ORDER, private_seed_sha256={tag: seed_hash(seed) for tag, seed in read(SEEDS).items()},
        layout="Supply all 27 ordered sites from the cyclic non-adjacent bank in the packet.",
        plant_rule="Use the first complete deck with zero adjacent equal glyphs. Never alter or independently reject a row.",
        cuts=inherited["cuts"], known=840, total=1027,
        starts=inherited["start_order"], work_counts=inherited["work_counts"],
        reader=inherited["reader"], worker_count=1,
        minimum_correct=1007, required_messages=9,
        residual_rule="Use independent physical replay for the original and recovered texts against the same nine ciphertexts. "
                      "The recovered key must satisfy every frozen L1249 row rule.",
        shuffle="Use the 1739 protected within-message glyph shuffle of EN-A. Keep the known prefixes, layout, and glyph counts. "
                "Reuse the proposal only if both canonical proposer input hashes are identical. "
                "Give the full packet its own 1500 CPU-second reader.",
        outcome=dict(A="Both qualify and the shuffle gives no key within the frozen stopping rule",
                     B="Exactly one qualifies",
                     C="Neither qualifies",
                     null_veto="If both qualify but the null fails, A is not reached."),
        oracle=dict(rows_cpu_seconds=1500, reset_names_supplied=0,
                    menu="Count planted used rows in the selected frozen ranked lists",
                    proposal="Independently replay the 840 supplied letters",
                    floor_comparisons={"1739": "Recorded supplied-prefix replay and hidden read",
                                       "1772": "W4 selected menu EN 23/24, FI 19/20"}),
    )
    paths = [*code_paths, RULE, *(OUT / f"{name}.json" for name in
             ("START", "PINS", "FLOOR", "CONTROL_INPUTS", "ROUND_TRIPS", "STAGE0_FLOOR_START",
              "STAGE0_CONTROLS_START", "STAGE0_ORACLE_START", "STAGE0", "STAGE1_START"))]
    commit = publish("Freeze the supplied-layout v4w practice panel", paths)[RULE.name]
    checkpoint("STAGE1", status="PUSHED", commit=commit, protocol=pin(RULE))
    return rule, commit


def intake(practice, rule, commit):
    seeds = read(SEEDS)
    assert commit == confirm_pushed(RULE)
    assert {tag: seed_hash(seed) for tag, seed in seeds.items()} == rule["private_seed_sha256"]
    cases, evidence = {}, {}
    for lang, tag in zip(LANGUAGES, ORDER[:2], strict=True):
        packet, key, checks = draw(practice, rule["sources"][lang], seeds[tag])
        pair, prefix = export(tag, packet)
        key_path = WORK / "plants" / f"{tag}.key.json"
        write(key_path, key)
        evidence[tag] = dict(draw={name: checks[name] for name in
                             ("stats", "draws", "doubles_by_draw", "known_key_round_trip")},
                             packet=pin(pair[0]), root=pin(pair[1]), key=pin(key_path),
                             proposal_input=proposal_signature(prefix))
        cases[tag] = packet, key, pair, prefix
    tag = ORDER[-1]
    null, changed = make_shuffle(cases[ORDER[0]][0], seeds[tag])
    pair, prefix = export(tag, null)
    assert null["crib"] == cases[ORDER[0]][0]["crib"] and null["sites"] == cases[ORDER[0]][0]["sites"]
    evidence[tag] = dict(shuffled_positions=changed, packet=pin(pair[0]), root=pin(pair[1]),
                         proposal_input=proposal_signature(prefix))
    cases[tag] = null, None, pair, prefix
    checkpoint("STAGE2_INPUTS", status="COMMITTED", freeze_commit=commit, cases=evidence)
    return cases


def assess(packet, expected, found):
    from lr1776_data import physical
    from nj1606_common import replay

    original = physical(packet, expected, "L1249")
    checked = replay(packet, found, "L1249")
    residuals = [[m, i, a, b] for m, (truth, recovered) in
                 enumerate(zip(expected["plaintext"], found["plaintext"], strict=True))
                 for i, (a, b) in enumerate(zip(truth, recovered, strict=True)) if a != b]
    correct = 1027 - len(residuals)
    return dict(correct=correct, hidden_correct=correct - 840, qualifies=correct >= 1007,
                residuals=residuals, same_ciphertext=True, recovered=checked, planted=original,
                text_sha256=text_hash(found["plaintext"]))


def split(tag, packet, key, selected):
    detail = row_witnesses(packet, key)
    oracle = true_rows(tag, packet, key)
    guess = read(ROOT / selected["proposal"]["path"]) if selected is not None else None
    ranks, replay = {}, None
    if guess is not None:
        for letter in detail["used_rows"]:
            menu = guess["rankings"][letter]
            row = key["T"][letter]
            ranks[str(letter)] = menu.index(row) + 1 if row in menu else None
        replay = prefix_hits(packet, guess)
        assert replay == selected["hits"]
    return detail | dict(
        true_row_oracle=oracle, found_rows=sum(rank is not None for rank in ranks.values()) if ranks else None,
        selected_menu_ranks=ranks, supplied_hits=replay, supplied_total=840,
        floor_1739=dict(en0=[840, 840], fi0=[840, 840],
                       menu_rate="The 1739 grade reports no planted-row menu counts."),
        floor_1772_w4={"en": [23, 24], "fi": [19, 20]},
    )


def run_case(tag, case, chosen_en, commit):
    packet, key, pair, prefix = case
    if not read(pair[1])["root_consistent"]:
        proposal = dict(selection=None, starts=[], cpu_seconds=0, status="BASE_ROOT_UNSAT")
        result = dict(status="PROVED_KEYLESS", cpu_seconds=0, witness=None, replay=None, trials={})
    else:
        signature = proposal_signature(prefix)
        if chosen_en and chosen_en["input_signature"] == signature:
            proposal = dict(selection=chosen_en["selection"], starts=[], cpu_seconds=0,
                            input_signature=signature, reused_from=ORDER[0], status="REUSED")
        else:
            proposal = propose(tag, prefix) | dict(status="SELECTED")
        selection = proposal["selection"]
        checkpoint("PROPOSALS_" + tag, case=tag, **proposal)
        result = frozen.read_case(tag, 1, pair, selection)
        if result is None:
            raise TimeoutError(f"The awake cap interrupted the reader for {tag}")
    selection = proposal["selection"]
    witness = read(ROOT / result["witness"]["path"]) if result["witness"] is not None else None
    report = dict(freeze_commit=commit, proposal_cpu_seconds=proposal["cpu_seconds"],
                  selected_start=selection["index"] if selection else None,
                  supplied_replay=selection["hits"] if selection else None)
    if selection:
        report["pre_read"] = pre_read(packet, read(ROOT / selection["proposal"]["path"]))
    if key is None:
        full = (result["cpu_seconds"] >= 1499.5 and result["status"] == "TIME_CAP"
                or result["status"] == "PROVED_KEYLESS")
        report.update(keyless=witness is None and full)
    else:
        report["grade"] = assess(packet, key, witness) if witness is not None else None
        report["qualifies"] = bool(report["grade"] and report["grade"]["qualifies"])
    decision = checkpoint("DECISION_" + tag, case=tag, **result, **report)
    paths = [OUT / f"DECISION_{tag}.json"]
    proposals = OUT / f"PROPOSALS_{tag}.json"
    if proposals.exists():
        paths.append(proposals)
    pushed = publish(f"Record the {tag} supplied-layout v4w practice decision", paths)
    if key is not None and not report["qualifies"]:
        diagnosis = split(tag, packet, key, selection)
        checkpoint("ORACLE_" + tag, status="COMPLETE", case=tag,
                   decision_commit=pushed[paths[0].name], **diagnosis)
    return decision, proposal, pushed[paths[0].name]


def run():
    environment(WORK / "tmp")
    interruptible()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    tick(90)
    practice, sources, exclusions = public_books()
    rule, commit = freeze(sources, exclusions)
    configure()
    stage("STAGE2")
    cases = intake(practice, rule, commit)
    decisions, commits, chosen_en = {}, {}, None
    for tag in ORDER:
        tick(90)
        decisions[tag], proposal, commits[tag] = run_case(
            tag, cases[tag], chosen_en if tag == ORDER[-1] else None, commit
        )
        if tag == ORDER[0] and proposal["selection"] is not None:
            chosen_en = proposal
    count = sum(decisions[tag]["qualifies"] for tag in ORDER[:2])
    silent = decisions[ORDER[-1]]["keyless"]
    letter = ("A" if silent else "NULL_VETO") if count == 2 else "B" if count else "C"
    checkpoint("STAGE2", status="COMPLETE", qualifying_plants=count, shuffle_keyless=silent,
               outcome=letter, decision_commits=commits)


if __name__ == "__main__":
    run()
