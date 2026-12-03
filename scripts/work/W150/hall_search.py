"""Revisit only the capped omission cases with exact capacitated matching propagation."""

import argparse
import json
import os
import subprocess

import prepare
import run
import shadows

HERE = prepare.HERE
GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS
NATIVE = GENERATED / "hall_native"


def build():
    NATIVE.mkdir(exist_ok=True)
    env = dict(os.environ, TMPDIR=str(NATIVE))
    replacements = {
        "solve": ("        } while (changed);", "            if (!hall::supported(domains, capacity_, changed)) return false;\n"),
        "audit": ("        } while (options != prior);", "            if (!hall::slots_feasible(options, quota_)) return false;\n"),
    }
    for route, (anchor, insert) in replacements.items():
        name = f"{route}.cpp"
        initial = (HERE / name).read_text()
        assert initial.count(anchor) == 1
        source = '#include "hall.hpp"\n' + initial.replace(anchor, insert + anchor)
        path = NATIVE / name
        path.write_text(source)
        subprocess.run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Wpedantic",
                        "-I", str(HERE), str(path), "-o", str(NATIVE / route)],
                       env=env, check=True)
    subprocess.run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Wpedantic",
                    str(HERE / "hall_validation.cpp"), "-o", str(NATIVE / "validate")],
                   env=env, check=True)
    result = json.loads(subprocess.check_output([NATIVE / "validate"], text=True))
    assert result["graphs"] == 64827
    prepare.write(RESULTS / "hall_validation.json", dict(time=prepare.utc(), **result))


def model_fit(edition, packet, remaining):
    began = run.cpu()
    units = packet["units"]
    quota = packet["quota"]
    windows = [dict(glyphs=row["glyphs"], source="".join(row["blocks"])) for row in packet["windows"]]
    primary = run.invoke("hall_primary", "feasible", "omission", units, quota, windows, remaining * 0.53)
    first = primary["results"][0]
    independent = None
    if first["status"] != "SAT":
        left = remaining - run.cpu() + began
        independent = run.invoke("hall_audit", "feasible", "omission", units, quota, windows, left)
    latter = independent["results"][0] if independent else None
    answer = {}
    if first["status"] == "SAT" or (latter and latter["status"] == "SAT"):
        witness = first if first["status"] == "SAT" else latter
        assert first["status"] != "UNSAT"
        run.key_witness("omission", units, quota, windows, witness["key"])
        shadow = {glyph: units[v] for glyph, v in enumerate(witness["key"]) if v >= 0}
        answer = dict(status="SAT", matching_width_histograms=sum(
            shadows.balanced_path(row, shadow) is not None for row in packet["windows"]),
                      chart_slots=shadows.needed_slots(shadow, prepare.ALPHABET[edition]))
    elif first["status"] == "UNSAT" and latter["status"] == "UNSAT":
        answer = dict(status="UNSAT")
    else:
        answer = dict(status="UNKNOWN")
    return dict(answer, primary=primary, audit=independent, added_cpu=run.cpu() - began)


def run_cases():
    run.NATIVE["hall_primary"] = NATIVE / "solve"
    run.NATIVE["hall_audit"] = NATIVE / "audit"
    repairs = prepare.read(RESULTS / "repair.json")["results"]
    output = {}
    for edition, cases in repairs.items():
        secret = prepare.read(GENERATED / f"primary_{edition}_answer.json")
        clean = {row["case"]: row for row in secret["packets"] if row["arm"] == "units"}
        results = []
        for prior in cases:
            if prior["result"]["status"] == "SAT":
                continue
            used = prior["combined_cpu"]
            increment = int(prior["quota"] == "extra")
            packet = dict(clean[prior["case"]], units=secret["units"],
                          quota=[q + increment for q in secret["capacity"]])
            result = model_fit(edition, packet, max(0., 29.5 - used))
            total = used + result["added_cpu"]
            assert total < 30
            results.append(dict(result, case=prior["case"], quota=prior["quota"], cpu_combined=total))
            print(edition, prior["case"], prior["quota"], result["status"], round(total, 4), flush=True)
        output[edition] = results
    prepare.write(RESULTS / "hall_capped.json", dict(time=prepare.utc(), results=output))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "run"))
    args = parser.parse_args()
    {"build": build, "run": run_cases}[args.stage]()
