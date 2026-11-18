"""Reproduce the three archived Bridge banks before using synthetic answers."""

from op1410_common import (
    BANKS_TOOL, G, OLD, R, ROOT, awake, bankread, bankwrite, budget_bank, check_pin,
    checkpoint, known_prefixes, native_input, pin, read, run, serialize,
    study_inputs, verified_answer,
)


def reproduce(tag, specs):
    start = awake()
    paths = {name: check_pin(spec) for name, spec in specs.items() if name != "answer"}
    packet = read(paths["packet"])
    language = packet["language"]
    lm = G / f"lm_{language}.bin"
    native = G / "inputs" / f"{tag}.in"
    native_input(packet, native)
    banks = {name: G / "banks" / f"{tag}_{name}.bank" for name in
             ("frozen", "core", "provisional_bank", "bank", "rank_order")}
    for name, fallback in (("frozen", "1"), ("core", "0")):
        target = banks[name]
        run([BANKS_TOOL, "build", native, lm, paths["pool"], target, "2", fallback,
             target.with_suffix(".json"), "-"], f"{tag}_{name}", 180)
    relaxed = banks["provisional_bank"]
    run([OLD / "expand", native, lm, "bridge", banks["frozen"], banks["core"], relaxed,
         relaxed.with_suffix(".json")], f"{tag}_expand", 180)
    known = known_prefixes(packet)
    sample = dict(packet, crib=[text for text, _ in known],
                  ciphertext=[cipher for _, cipher in known])
    source = serialize(sample, f"{tag}_filter", 120, relaxed)
    output = G / "outputs" / f"{tag}_filter.json"
    run([OLD / "condition", source, output, "bridge"], f"{tag}_filter", 150)
    assert read(output)["status"] == "ROUND_DONE"
    banks["filtered_bank"] = output.with_suffix(".json.bank")
    frozen = bankread(banks["frozen"])
    candidates = bankread(banks["filtered_bank"])
    n, a = packet["n"], packet["a"]
    count, *values = map(int, paths["pool"].read_text().split())
    assert count == 6 and len(values) == count * n * a
    pool = [tuple(values[i:i+n]) for i in range(0, len(values), n)]
    seeds = [pool[j::a] for j in range(a)]
    final, ranked, _ = budget_bank(frozen, candidates, seeds)
    bankwrite(banks["bank"], final, n)
    bankwrite(banks["rank_order"], ranked, n)
    exact = {}
    for name, path in banks.items():
        if path.read_bytes() != paths[name].read_bytes():
            raise ValueError(f"{tag} {name} did not reproduce byte for byte")
        exact[name] = pin(path)
    return dict(case=tag, bank_files=exact, seconds=awake() - start,
                bank_rows=sum(map(len, final)), known=sum(len(text) for text, _ in known))


def main():
    checkpoint("STAGE0_BEGIN", status="RUNNING")
    for subdirectory in ("inputs", "outputs"):
        (G / subdirectory).mkdir(exist_ok=True)
    models = ROOT / "generated/rb1388"
    runtime = [BANKS_TOOL, OLD / "expand", OLD / "condition"]
    for stem in ("lm", "S"):
        for language in ("en", "fi"):
            name = f"{stem}_{language}.bin"
            link = G / name
            if not link.exists():
                link.symlink_to(models / name)
            assert link.resolve() == models / name
            runtime.append(models / name)
    sources = ["op1410_common.py", "op1410_precheck.py", "tq1283_common.py",
               "tq1283_child.py", "ln1350_run.py", "rb1388_run.py", "lb1370_run.py",
               "bb1406_run.py", "bb1406_expand.cpp", "bb1406_probe.cpp"]
    inputs = study_inputs()
    checkpoint("INPUT_PINS", cases=inputs, runtime=[pin(path) for path in runtime],
               sources=[pin(ROOT / "scripts" / name) for name in sources])
    builds = [reproduce(tag, specs) for tag, specs in inputs.items()]
    checkpoint("BANKS_REPRODUCED", cases=builds)
    for build in builds:
        tag = build["case"]
        specs = inputs[tag]
        packet = read(check_pin(specs["packet"]))
        answer = verified_answer(packet, specs["answer"])
        rows = bankread(check_pin(build["bank_files"]["bank"]))
        missing = [j for j, move in enumerate(answer["key"]["T"]) if tuple(move) not in rows[j]]
        assert missing == [14]
        build.update(missing=missing, retained=packet["a"] - len(missing),
                     messages_roundtripped=len(packet["ciphertext"]),
                     characters_roundtripped=sum(map(len, packet["ciphertext"])))
    checkpoint("STAGE0", status="PASS", cases=builds)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", reason=str(error))
        raise
