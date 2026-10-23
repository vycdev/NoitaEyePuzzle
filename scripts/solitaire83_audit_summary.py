"""Compact receipts and manifest for the completed bounded audit.

--inspected records the operator's completed reading, never infers readability
from a score. Source downloads are inert UTF-8 and live only under generated/.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

from solitaire83_and_affine_audit import ROOT, OUT, GEN, load, save, sha, messages, FRAMES

LP="6dfd9022505e73b46e5481450cea65f2b9b0ef7f"
FP="1b6da7c70d7e3d960c65451413366d4cc53e1a27"
NP="45d064942f6b1bf13dffb3529cac3fc0f2d3ff2f"
SOURCE_FILES=[
    ("results/card_trick_key_sweep_20261023/generated/community/corpus/threads/silm\u00e4-cryptography-817530812454010910.md",
     f"https://raw.githubusercontent.com/lamia-zamia/Noita_eyes/{LP}/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md",None),
    ("results/class_xgak_20261023/generated/upstream/index.html",f"https://raw.githubusercontent.com/FrobtheBuilder/eye-cipher-field-notes/{FP}/index.html","831256fc06092743b163c223c60cd8656081995e"),
    (str((GEN/"sources/community_isomorph_data.py").relative_to(ROOT)).replace("\\","/"),f"https://raw.githubusercontent.com/lamia-zamia/Noita_eyes/{LP}/corpus/files/1448923684629647472_isomorph_data.py","0f3d9fbab44cd905fb37bfb0d4e82b4bd1eebce4"),
    (str((GEN/"sources/noiteyes_diag.json").relative_to(ROOT)).replace("\\","/"),f"https://raw.githubusercontent.com/allthemalware/noiteyes/{NP}/data/isomorphs_diag.json",None),
    (str((GEN/"sources/noiteyes_README.md").relative_to(ROOT)).replace("\\","/"),f"https://raw.githubusercontent.com/allthemalware/noiteyes/{NP}/README.md",None),
    (str((GEN/"sources/noiteyes_affinefit.py").relative_to(ROOT)).replace("\\","/"),f"https://raw.githubusercontent.com/allthemalware/noiteyes/{NP}/tools/affinefit.py",None),
    (str((GEN/"sources/noiteyes_affinefit_report.json").relative_to(ROOT)).replace("\\","/"),f"https://raw.githubusercontent.com/allthemalware/noiteyes/{NP}/data/affinefit_report.json",None),
    (str((GEN/"sources/frob_tree.json").relative_to(ROOT)).replace("\\","/"),f"https://api.github.com/repos/FrobtheBuilder/eye-cipher-field-notes/git/trees/{FP}?recursive=1",None),
]


def pin(p):
    b=p.read_bytes()
    return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=sha(b))


def main(inspected):
    source=[]
    for path,url,blob in SOURCE_FILES:
        p=ROOT/path;b=p.read_bytes()
        actual=hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
        if blob:assert blob==actual
        source.append(dict(**pin(p),url=url,git_blob=actual if blob else None))
    save("SOURCES.json",dict(files=source,primary_rules_url="https://www.schneier.com/academic/solitaire/",
                             primary_rules_access="Read via web tool, version1.2; no claim of an archived full page hash.",
                             source_execution="None of the downloaded community Python/HTML was executed. Only named literal isomorph dictionaries parsed by ast.literal_eval.",
                             thread_line_convention="Literal newline; proposal lines97761..97762, follow-up97773..97777"))
    protocol=load("PROTOCOL.json");trials=load("TRIALS.json")
    assert protocol["source_sha256"]==sha((ROOT/"scripts/solitaire83_and_affine_audit.py").read_bytes())
    reading=load("generated/READING.json");transcripts=load("generated/TRANSCRIPTS.json")
    assert sum(len(g["top"]) for g in reading)==trials["reading_items"]==115
    assert not any(r["complete_valid"] for r in transcripts)
    grouped=defaultdict(list)
    for row in transcripts:grouped[(row["key_id"],row["variant"])].append(row)
    pairs=[]
    for (key,variant),rows in sorted(grouped.items()):
        selected=next(g["top"] for g in reading if g["pair"]==[key,variant])
        pairs.append(dict(key_id=key,variant=variant,settings=len({r["setting"] for r in rows}),message_trials=len(rows),
                          complete_valid=sum(r["complete_valid"] for r in rows),longest=max(r["longest_length"] for r in rows),read=len(selected),
                          verdict="NOTHING: no sustained Finnish/English; no complete valid text" if inspected else "PENDING INSPECTION"))
    save("SUMMARY.json",dict(pairs=pairs,settings=trials["settings"],trials=trials["message_trials"],reading_items=115,
                             inspected=inspected,readable_outputs=0 if inspected else None,complete_valid=0,gate_credit=0))
    if inspected:
        save("INSPECTION.json",dict(reading_file=pin(GEN/"READING.txt"),groups=len(reading),full_strings_read=115,
            items=[dict(pair=g["pair"],items=[[r["setting"],r["message"]] for r in g["top"]]) for g in reading],
            assessment="All115 ranked full strings read with invalid positions retained; no sustained Finnish or English. Zero complete valid outputs. Chance fragments not promoted.",
            execution_receipt_status="TRIALS.json records PENDING at execution time; this separate inspection receipt resolves that status without rewriting its counters.",
            score_is_only_viewing_priority=True,unknown_key_recovery_runs=0,gate_credit=0))
    msgs=messages();frames={}
    for name,start in dict(FRAMES,tail51=51).items():
        n=sum(max(0,len(m)-start-1) for m in msgs.values())
        frames[name]=dict(start=start,within_message_transitions=n,expected_iid83=n/83,p_zero_iid83=(82/83)**n)
    save("FRAMING_REPEATS.json",dict(frames=frames,note="No boundary across messages. Full includes nine c0-to-c1 marker boundaries; c1-onward is the external-metadata sensitivity."))
    save("CORRECTIONS.json",dict(
        strict_ASCII_preflight="A comparison of published setS found '~' at the canonical zero. The explicit tilde-zero alias is recorded; setS is not used in the nine-map proof. No cipher output, key or accepted result changed.",
        slope_output_routing="Original enumeration wrote1124621 bytes before compaction. The full new task-owned result was preserved at generated/AFFINE_SLOPE_ROWS.json; committed receipt now holds aggregate counters/hash. Final source only changes output routing, and the originally executed source is retained as an ignored snapshot. No slope enumeration was rerun for this change.",
        original_executed_slopes=pin(GEN/"sources/EXECUTED_affine_isomorph_slopes.py"),
        final_slopes=pin(ROOT/"scripts/affine_isomorph_slopes.py")))
    paths=("scripts/solitaire83_and_affine_audit.py","scripts/affine_isomorph_audit.py","scripts/affine_isomorph_slopes.py",
           "scripts/affine_isomorph_system.py","scripts/solitaire83_audit_summary.py")
    files=[pin(p) for p in sorted(GEN.rglob("*")) if p.is_file()]
    commands=[
        "Restore exact inert public sources at paths/URLs in SOURCES.json, or reuse their matching cached bytes; do not execute downloaded code.",
        "python -X utf8 scripts/solitaire83_and_affine_audit.py prepare",
        "python -X utf8 scripts/solitaire83_and_affine_audit.py trials",
        "python -X utf8 scripts/solitaire83_and_affine_audit.py affine",
        "python -X utf8 scripts/affine_isomorph_slopes.py",
        "python -X utf8 scripts/affine_isomorph_system.py",
        "Read every full string in generated/READING.txt, then python -X utf8 scripts/solitaire83_audit_summary.py --inspected",
    ]
    save("MANIFEST.json",dict(generated_files=files,total_generated_bytes=sum(p["bytes"] for p in files),
                             final_scripts=[pin(ROOT/p) for p in paths],dependencies="Python3.12 standard library only; no installed/downloaded solver",
                             seeds=[2026102301,2026102302,2026102303],regeneration=commands,
                             preservation="Use a fresh task-owned output path and explicit new deadline in a regeneration copy; never overwrite historical receipts or automatically restart capped cases.",
                             algorithmic_counts="Deterministic; timings and the point reached by a wall-clock cap depend on hardware. Source-restoration/API serialization and historical execution snapshot are provenance artifacts, not simulated cipher output."))
    print(json.dumps(dict(pairs=len(pairs),reading_items=115,generated_files=len(files),generated_bytes=sum(p["bytes"] for p in files))))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inspected",action="store_true")
    main(p.parse_args().inspected)
