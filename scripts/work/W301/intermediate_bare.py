"""Check whether each of the proper reset merges already forces 18 bare bags."""
from itertools import combinations
import time

from decision_runner import (BULK, OUT, decision, eye, literal_legal, menu_paths, model,
                             read_json, records, save, utc, witness)
from intermediate import intermediate


def run():
    routes = eye()
    old = read_json(OUT / "first5_inputs.json")["verified_bare"]
    assert old["slots"] == 18
    partition = [tuple(row["bag"]) for row in old["witness"]]
    for arm, groups in intermediate():
        start = time.process_time()
        name = f"{arm}_bare17"
        setup = model(name, 83, 17, [])
        result = decision(name, arm, 83, 17, 17, 15, 15, routes, groups, setup)
        if result["decision"] == "YES":
            result["bare_interval"] = [17, 17]
        else:
            strict = set(records(menu_paths(arm, "csv", 1)))
            upper = witness(routes, groups, partition, strict, 18, 18)
            result["replayed_eighteen"] = upper
            result["bare_interval"] = [18, 18] if result["decision"] == "NO" else [17, 18]
            if result["decision"] == "NO" and result["proof_bytes"] == 1:
                pivot, = (BULK / f"{name}.proof").read_bytes()
                alternatives = sorted(set(range(83)) - {pivot})
                for source in routes.values():
                    for b, c in combinations(alternatives, 2):
                        assert not literal_legal(source, groups, tuple(sorted((pivot, b, c))), 2)
                result["direct_no_triples"] = {"glyph": pivot, "checked_each_source": 3321}
        result["python_cpu_total"] = time.process_time() - start
        save(name, result)
        print(arm, "bare count", result["bare_interval"], result["search_cpu"], flush=True)


if __name__ == "__main__":
    run()
