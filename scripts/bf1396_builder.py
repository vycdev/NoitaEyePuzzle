"""Frozen builder and sound input-only bank conditioning in task-owned paths."""
from bf1396_common import *
from concurrent.futures import ThreadPoolExecutor
import random
import types

POOL_CAPS = [1200, 1200, 1200, 600, 600, 600]
CLOSE_RESERVE = 180


class PoolChild:
    """Run one frozen native helper inside its pool worker's process group."""

    def __init__(self, args, **kwargs):
        self.start = awake()
        self.proc = subprocess.Popen(args, **kwargs)
        self.reaped = False
        event("HELPERS", event="launch", pid=self.proc.pid, argv=list(map(str, args)))

    def __getattr__(self, key):
        return getattr(self.proc, key)

    def wait(self, timeout=None):
        deadline = awake() + timeout if timeout is not None else math.inf
        try:
            while self.proc.poll() is None:
                if awake() >= deadline:
                    raise subprocess.TimeoutExpired(self.proc.args, timeout)
                if rss(self.proc.pid) > 3 << 30:
                    raise RuntimeError("Frozen pool helper exceeded 3 GiB")
                try:
                    self.proc.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if self.proc.poll() is None:
                self.proc.kill()
            self.proc.wait()
            if not self.reaped:
                event("HELPERS", event="reap", pid=self.proc.pid, elapsed=awake() - self.start,
                      returncode=self.proc.returncode)
                self.reaped = True
        return self.proc.returncode


def observed_run(args, **kwargs):
    timeout = kwargs.pop("timeout", None)
    check = kwargs.pop("check", False)
    proc = PoolChild(args, **kwargs)
    ret = subprocess.CompletedProcess(args, proc.wait(timeout))
    if check:
        ret.check_returncode()
    return ret


def pool_worker(tag, index):
    from scipy.optimize import linear_sum_assignment
    freeze = read(RB / "FROZEN_BUILDER_PINS.json")
    seed = freeze["pool_seeds"][tag][index]
    cap = POOL_CAPS[index]
    ns = dict(globals(), ABC="abcdefghijklmnopqrstuvwxyz ", linear_sum_assignment=linear_sum_assignment)
    ns["subprocess"] = types.SimpleNamespace(Popen=PoolChild, run=observed_run)
    defs("rx1254_soft.py", {"sinkhorn", "evidence", "initialise"}, ns)
    defs("nh1266_soft.py", {"hard", "anchors", "model_banks", "bootstrap", "joint_step", "joint_relax"}, ns)
    defs("tt1298_child.py", {"prepare", "solve"}, ns)
    op = G / "outputs" / f"POOL_{tag}_{index}.json"
    assert not op.exists()
    os.environ["TT1298_STARTED_MONO"] = str(time.monotonic())
    ns["solve"](OLD / "inputs" / (tag + ".json"), op, cap, seed)
    data = read(op)
    checkpoint(f"POOL_{tag}_{index}", status="SEALED", cap=cap, seed=seed,
               seconds=data["seconds"], key_output=pin(op))


def launch_pool(tag, index):
    cap = POOL_CAPS[index]
    elapsed = clock(f"POOL_CHECK_{tag}_{index}", launch=True)
    if elapsed + cap + CLOSE_RESERVE + 15 >= 12600:
        raise TimeoutError("Frozen pool cap does not fit before closeout")
    timed([PY, "-B", __file__, "pool", tag, index], f"POOL_{tag}_{index}", cap + 15)
    return read(R / f"POOL_{tag}_{index}.json")


def expand(tag, components):
    keys = []
    for row in components:
        spec = check_pin(row["key_output"])
        keys.append(read(ROOT / spec["path"])["key"]["T"])
    packet = read(OLD / "inputs" / (tag + ".json"))
    # The final six-pool union is identical to 1388's final prefix expansion.
    # Earlier diagnostic prefix expansions do not feed the builder.
    pool = G / "inputs" / (tag + ".pool")
    pool.write_text(" ".join(map(str, [len(keys)] + [v for key in keys for row in key for v in row])) + "\n")
    source = OLD / "inputs" / (tag + ".in")
    bank = G / "banks" / (tag + "_d2_deg.bank")
    receipt = bank.with_suffix(".json")
    elapsed = timed([G / "banks_tool", "build", source, G / f"lm_{packet['language']}.bin",
                     pool, bank, 2, 1, receipt, "-"], "EXPAND_" + tag, 180)
    checkpoint("BANK_" + tag, status="SEALED", components=components,
               pool=pin(pool), bank=pin(bank), expansion_worker_seconds=elapsed,
               builder_worker_seconds=sum(row["seconds"] for row in components) + elapsed,
               row_counts=read(receipt)["counts"])
    return bank


def probe_call(label, inp, seconds, *args):
    output = G / "outputs" / (label + ".json")
    actual = native(OLD / "refill", inp, output, seconds, *args)
    return output, actual


def cap_remaining():
    elapsed = awake() - read(R / "START.json")["start_awake"]
    return 12600 - elapsed - CLOSE_RESERVE


def repair(tag, packet, bank, root):
    """Same input-selected one-letter and pair fallback as 1388."""
    if root["status"] != "UNSAT":
        checkpoint("REPAIR_" + tag, status="NOT_NEEDED", root_status=root["status"])
        return bank
    bank_rows = bankread(bank)
    available = fullrows()

    def relax(letters, label):
        rows = [available[i] if i in letters else row for i, row in enumerate(bank_rows)]
        dest = G / "banks" / (label + ".bank")
        bankwrite(dest, rows, packet["n"])
        return dest

    def trial(letters, *, prefix, cap):
        label = prefix + "_" + "_".join(f"{i:02}" for i in letters)
        trial_bank = relax(letters, label)
        inp = serialize(packet, label, cap, trial_bank)
        _, outcome = probe_call(label, inp, cap)
        metrics = {key: outcome[key] for key in ("status", "frontier_peak", "first_certificate_seconds",
                    "root_fixed", "best_search_fixed", "nodes", "failures", "elapsed_seconds", "distinct_texts")}
        return dict(letters=letters, **metrics)

    def priority(row):
        if row["distinct_texts"]:
            return (0, row["first_certificate_seconds"], row["letters"])
        return (1, row["frontier_peak"], row["letters"])

    def failure_rank(row):
        return (-row["root_fixed"], -row["best_search_fixed"], -row["nodes"], -row["failures"], row["letters"])

    sweep = []
    for k in range(packet["a"]):
        if cap_remaining() < 1300:
            raise TimeoutError(f"{tag}: repair sweep incomplete at outer time cap")
        sweep.append(trial([k], prefix=tag+"_REPAIR", cap=60))
        checkpoint("REPAIR_PROGRESS_" + tag, trials=sweep)
    candidates = [row for row in sweep if row["status"] != "UNSAT"]
    pairs = []
    if candidates:
        letters = sorted(row["letters"][0] for row in sorted(candidates, key=priority)[:3])
    else:
        least = sorted(sweep, key=failure_rank)[:3]
        for pair in itertools.combinations(sorted(row["letters"][0] for row in least), 2):
            if cap_remaining() < 1540:
                raise TimeoutError(f"{tag}: pair repair does not fit the outer cap")
            pairs.append(trial(list(pair), prefix=tag+"_PAIR", cap=300))
        survivors = [row for row in pairs if row["status"] != "UNSAT"]
        letters = (min(survivors, key=priority) if survivors else min(pairs, key=failure_rank))["letters"]
    final = relax(letters, tag + "_REPAIRED")
    checkpoint("REPAIR_" + tag, status="REPAIRED", root_status=root["status"], letters=letters,
               single_trials=sweep, pair_trials=pairs, bank=pin(final), input_only=True)
    return final


def condition_bank(tag, bank):
    """Run the 1381 probe function against the 1388 native implementation."""
    packet = read(OLD / "inputs" / (tag + ".json"))
    source = serialize(packet, tag + "_ROOT_REPAIR", 60, bank)
    _, root = probe_call(tag + "_ROOT_REPAIR", source, 60, "--probe", "-1", "-")
    if cap_remaining() < 1300:
        raise TimeoutError(f"{tag}: required pre-decode work does not fit")
    bank = repair(tag, packet, bank, root)
    source = serialize(packet, tag + "_SOURCE", 1200, bank)

    def adapted_inputcopy(label, source, cap, bank):
        dest = inputcopy(source, G / "inputs" / (label + ".txt"), cap)
        lines = dest.read_text().splitlines()
        lines[-3] = str(bank)
        dest.write_text("\n".join(lines) + "\n")
        return dest

    def calls(configs):
        results = []
        for cfg in configs:
            if cap_remaining() < cfg["cap"] + 1215:
                raise TimeoutError(f"{tag}: 1381 probing plus 1200 s decode exceeds outer cap")
            out, _ = probe_call(cfg["tag"], cfg["input"], cfg["cap"], *cfg["args"])
            results.append(dict(op=out))
        return results

    ns = dict(globals(), calls=calls, inputcopy=adapted_inputcopy)
    defs("ng1381_run.py", {"load_dom", "ds_stats", "probe_bank"}, ns)
    progress = ns["probe_bank"](tag + "_PROBE", source, bank, 1200)
    return Path(ROOT / progress["bank"]["path"]), Path(ROOT / progress["domains"]["path"])


if __name__ == "__main__":
    assert sys.argv[1] == "pool"
    pool_worker(sys.argv[2], int(sys.argv[3]))
