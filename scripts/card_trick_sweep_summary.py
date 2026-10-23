"""Compact receipts/ledger from the completed literal sweep; no new trials.

Only exact owned files and pure cipher definitions are read. --ledger writes
the authorized IDEAS update after the retained reading packet has been inspected.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import re

import card_trick_key_sweep as sweep

ROOT, OUT, GEN = sweep.ROOT, sweep.OUT, sweep.GEN


def fingerprint(c):
    e=sweep.Engine(c);f=e.f
    key=dict(family=f,frame=c["frame"],plaintext=e.A)
    if f=="cyclic_gak":key.update(deck=e.D(e.v["deck"]),R=e.R,sign=e.v["sign"])
    elif f=="fixed_insertion":key.update(deck=e.D(e.v["deck"]),R=e.R,depth=e.v["depth"])
    elif f=="keyword_xgak":key.update(deck=e.D(e.v["deck"]),R=e.R,actions=e.actions)
    elif f=="chaocipher83":key.update(left=e.D(e.v["left"]),right=e.D(e.v["right"]),R=e.R,nadir=e.v["nadir"])
    elif f=="solitaire83":key.update(deck=e.sol_start.deck,sigma=e.D("numericmix"),channel=e.v["channel"])
    elif f=="lc4":key.update(grid=e.grid,sigma=e.sigma,shape=e.v["shape"])
    elif f=="mirdek":key.update(state=e.mir_start,sigma=e.sigma,n=e.n)
    elif f=="gromark":key.update(C=e.gro["C"],primer=e.gro["primer"],sigma=e.sigma,n=e.n)
    elif f=="class_xgak":key.update(key=e.classkey)
    elif f.endswith("_hold"):key.update(deck=e.D(e.v["deck"]),R=e.R,shuffles=e.shuffles)
    elif f=="inverse_pull":key.update(deck=e.D(e.v["deck"]),R=e.R)
    return sweep.sha(json.dumps(key,ensure_ascii=True,sort_keys=True,separators=(",",":")).encode())


def duplicate_receipt():
    # This runs before the newly generated ledger section is inserted.
    query=re.compile(r"card.?trick|magic.?card|ABDMGICRTK|ABADMAGICCARDTRICK",re.I)
    records=[]
    for name in ("notes/IDEAS.md","REPORT.md"):
        b=(ROOT/name).read_bytes();lines=b.decode("utf-8-sig").split("\n")
        hits=[dict(line=i+1,text=line.rstrip("\r")) for i,line in enumerate(lines) if query.search(line)]
        records.append(dict(path=name,bytes=len(b),sha256=sweep.sha(b),hits=hits))
    sweep.save("DUPLICATE_CHECK.json",dict(utc=datetime.now(timezone.utc).isoformat(),query=query.pattern,files=records,interpretation="Before this ledger insertion, IDEAS has one phrase/alphabet compatibility row and REPORT no hit. No literal-key decryption use found in those two requested documents. This is a targeted documentation search, not a claim about every unexported community experiment."))


def summarize():
    sweep.cores();configs=sweep.load("generated/CONFIGS.json")
    seen={};aliases=[];pairs=[];totals=Counter();unique_by=Counter()
    config_by_id={c["id"]:c for c in configs}
    for c in configs:
        fp=fingerprint(c)
        if fp in seen:aliases.append(dict(id=c["id"],representative=seen[fp],model_sha256=fp))
        else:seen[fp]=c["id"];unique_by[c["candidate"]]+=1
    for candidate in sweep.CANDIDATES:
        result=sweep.load(f"RESULT_{candidate}.json")
        reading=sweep.load(f"generated/READING_{candidate}.json")
        totals.update({k:result[k] for k in ("settings","message_trials","all_valid_messages","complete_nine_settings","complete_numeric_inverse_checks","reading_items")})
        for group in reading:
            pair=group["pair"];rows=[r for r in result["settings_receipts"] if r["pair"]==pair]
            ids=[r["id"] for r in rows];candidate,family,usage=pair.split("/")
            pairs.append(dict(pair=pair,candidate=candidate,family=family,usage=usage,settings=len(rows),setting_id_min=min(ids),setting_id_max=max(ids),message_trials=group["message_trials"],all_valid_messages=group["all_valid_messages"],complete_nine_settings=group["complete_nine_settings"],numeric_inverse_checks=sum(r["complete_raw_inverse_checks"] for r in rows),longest_valid_run=max(x["longest_length"] for x in group["top"]),reading_items=len(group["top"]),reading_ids=[dict(id=x["id"],message=x["message"]) for x in group["top"]],assessment="NOTHING: ranked full outputs read; no sustained Finnish/English; no complete valid message or ordinary from-text re-encryption candidate."))
    assert len(pairs)==117 and totals["settings"]==7452 and totals["message_trials"]==67068
    assert totals["all_valid_messages"]==totals["complete_nine_settings"]==0
    sweep.save("ALIASES.json",dict(rule="Exact same effective numeric model, plaintext order and framing, without equivalence/gauge normalization. Computed after execution; execution totals include aliases. This is no recovery-gate equivalence rule.",unique_settings=len(seen),alias_settings=len(aliases),new_unique_settings_by_candidate=dict(unique_by),aliases=aliases))
    sweep.save("SUMMARY.json",dict(completed_utc=datetime.now(timezone.utc).isoformat(),totals=dict(totals),families=len(sweep.FAMILIES),family_key_usage_pairs=len(pairs),unique_effective_settings=len(seen),repeated_effective_settings=len(aliases),pairs=pairs,assessment="No readable passage recognized in all 443 declared ranked full output strings; 0 complete valid message trials. Isolated fragments are not evidence. Nothing here excludes a cipher family or the keyword under an unspecified encoder.",counter_correction="RESULT setting field halted_messages actually counts messages containing at least one None raw token. Some stateless-clock families can resume known later tokens. It is NOT a count of permanent state halts; do not use it as one.",gate_credit=0,unknown_key_fits=0,matched_null_runs=0))
    sweep.save("INSPECTION.json",dict(utc=datetime.now(timezone.utc).isoformat(),status="COMPLETE",inspector="Primary Codex agent, direct tool-visible reading in this session",candidates={k:dict(items=sweep.load(f"RESULT_{k}.json")["reading_items"],reading_json_sha256=sweep.sha((GEN/f"READING_{k}.json").read_bytes()),reading_txt_sha256=sweep.sha((GEN/f"READING_{k}.txt").read_bytes()),scope="Every top item in all39 family/usage pairs; full strings, UNKNOWN retained. Repeated long UNKNOWN tails displayed either literally or with exact run count. Zero all-valid outputs needed extra complete-text reading.",verdict="No coherent Finnish/English passage") for k in sweep.CANDIDATES},total_items=totals["reading_items"],no_stochastic_language_model_or_fit=True,isolated_examples="SISU, LUMI and short function-word-like fragments occur amid invalid slots/gibberish; none is a substantive continuation or a result.",numeric_replay_scope="Raw internal token replay verifies the implementation's partial carrier decoding; it is distinct from ordinary valid plaintext re-encryption, for which no actual candidate passed."))
    print(json.dumps(dict(totals=dict(totals),unique=len(seen),aliases=len(aliases),pairs=len(pairs),unique_by_candidate=dict(unique_by))))
    return pairs


def ledger(pairs):
    p=ROOT/"notes/IDEAS.md";old=p.read_text("utf-8-sig")
    assert "## Literal card-trick keyword sweep - October 23" not in old
    previous,body=old.split("# Idea ledger",1)
    summary=("This summary covers the literal altar-key sweep completed on October 23, 2026.\n"
             "We tried the proposed card-trick phrase and two speculative letter orders in thirteen cipher and shuffle families.\n"
             "None of the tested combinations produced a complete valid message or readable Finnish or English.\n"
             "The altar image is referenced by sacrificial-altar functions in the Mines and Snowy Depths scripts, but its placement near the Eye Messages was not established.\n"
             "The results are recorded for review, and the best next task is to specify and check the community's three-joker Solitaire idea on public examples.\n\n")
    section=("\n\n## Literal card-trick keyword sweep - October 23\n\n"
             "One owner-authorized Tier 1 task; no unknown-key fitting, crib or recovery-gate credit. "
             "The hypothesis in every row is that this literal family/key use gives sustained readable Finnish or English with exact ordinary re-encryption. "
             "All settings were declared and checked on known-key synthetic text before the canonical exposed all-nine file was opened. "
             "The [report](CARD_TRICK_KEY_SWEEP_20261023.md), [exact protocol](../results/card_trick_key_sweep_20261023/PROTOCOL.json), "
             "[pair receipts](../results/card_trick_key_sweep_20261023/SUMMARY.json) and [reading receipt](../results/card_trick_key_sweep_20261023/INSPECTION.json) define the finite scope. "
             "Each row includes the three declared plaintext alphabets and framings, with family-specific literal variants. "
             "Counts are executed settings, including exact aliases identified afterward; not independent hypotheses. "
             "No family exclusion or keyword rejection under an unspecified encoder follows.\n\n"
             "Key use: **passphrase** keys state/deck with the candidate literal and standard plaintext order; "
             "**alphabet_key** keys with the complete deduplicated A..Z alphabet and standard plaintext order; "
             "**plaintext_order** keys state/deck with the candidate literal and also uses its mixed plaintext order. "
             "There is no order-only ablation. EN27 is A..Z plus SPACE; FI30 is A..Z then ÅÄÖ and SPACE; EN36 is A..Z then 0..9. "
             "Any other internal carrier slot is UNKNOWN, retained in place.\n")
    labels={"community":"Community phrase: ABADMAGICCARDTRICK; alphabet ABDMGICRTKEFHJLNOPQSUVWXYZ", "symmetry1":"Speculative symmetry-score leader: ABDIGQUCKM; alphabet "+sweep.mixed(sweep.CANDIDATES["symmetry1"],sweep.AZ),"symmetry2":"Other tied speculative symmetry-score leader: ABDIGQUMKC; alphabet "+sweep.mixed(sweep.CANDIDATES["symmetry2"],sweep.AZ)}
    for candidate in sweep.CANDIDATES:
        section+="\n"+labels[candidate]+".\n\n| Family / key use | Literal test and expected observation | Result and numerical line |\n| --- | --- | --- |\n"
        for r in pairs:
            if r["candidate"]!=candidate:continue
            section+=f"| {r['family']} / {r['usage']} | {r['settings']} declared settings, nine original messages each; read ranked full outputs and require sustained text plus exact re-encryption. | **NOTHING**: 0/{r['message_trials']} complete valid messages, 0 complete nine-message settings; longest valid fragment {r['longest_valid_run']} slots; {r['reading_items']} ranked strings read. |\n"
    section+=("\nTotal: **117 family/key-use rows, 7,452 executed settings, 67,068 message trials, 443 ranked strings read, zero complete valid messages and zero readable passages**. "
              "The 14,904 known-key implementation round trips earn no original-key recovery credit. "
              "The altar callbacks are registered in coalmine/snowcave code, but the three checked tile atlases contain no matching spawn marker; active placement and Eye proximity remain unestablished. "
              "The community already proposed this phrase, missing-A alphabets, Monge/false-shuffle leads and a 25-letter/state-tag split, without a documented named-cipher keyword sweep in the targeted export hits. "
              "Stop after documentation checks, commit and push; any next task requires new owner/orchestrator direction.\n")
    p.write_text(summary+"Previous October 23 altar-alphabet summary:\n"+previous+"# Idea ledger"+section+body,encoding="utf8",newline="\n")
    (OUT/"PAIR_ROWS.md").write_text(section,encoding="utf8",newline="\n")


def manifest():
    sweep.manifest()
    receipt=sweep.load("MANIFEST.json")
    receipt["dependencies"]={"sweep":"Python3.12 standard library only", "context_followup":"Pillow12.0.0 reused at results/altar_partition_source_20261023/generated/deps; no new installation or download", "game_code_executed":False}
    receipt["regenerate"].insert(2,"python -X utf8 scripts/card_trick_context.py followup")
    receipt["regenerate"][-1]="python -X utf8 scripts/card_trick_sweep_summary.py --manifest"
    receipt["regenerate"].insert(-1,"After direct reading: python -X utf8 scripts/card_trick_sweep_summary.py (use --ledger only for a fresh ledger without this section)")
    receipt["task_source_pins"]={name:dict(bytes=(ROOT/name).stat().st_size,sha256=sweep.sha((ROOT/name).read_bytes())) for name in ("scripts/card_trick_context.py","scripts/card_trick_key_sweep.py","scripts/card_trick_sweep_summary.py")}
    sweep.save("MANIFEST.json",receipt)


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--ledger",action="store_true");parser.add_argument("--manifest",action="store_true");args=parser.parse_args()
    if args.manifest:
        manifest();raise SystemExit(0)
    if not (OUT/"DUPLICATE_CHECK.json").exists():duplicate_receipt()
    pairs=summarize()
    if args.ledger:ledger(pairs)
