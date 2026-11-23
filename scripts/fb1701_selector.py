"""Conservative use of the existing body floor before matched references."""

from rg1678_panel import reference_names
from tk1693_selector import decide, references


def resolve(name, raw, pools, statuses, frozen):
    if raw is None:
        return None, "unresolved", []
    proof = raw.get("floor_proof") or {}
    if raw["status"] == "FLOOR_SILENT":
        assert proof["status"] == "FLOOR_SILENT" and proof["floor_bits"] == frozen["absolute"]["min_mean_log2_bits"]
        assert proof["upper_bits"] is None or proof["upper_bits"] < proof["floor_bits"]
        return None, "all legal readings below absolute mean floor", []
    if raw["status"] != "COMPLETE":
        return None, "unresolved", []
    missing = [ref for ref in reference_names(name)
               if statuses.get(ref) not in (None, "COMPLETE", "RADIUS_UNSAT")]
    if missing:
        if proof.get("status") == "FLOOR_SILENT":
            assert proof["floor_bits"] == frozen["absolute"]["min_mean_log2_bits"]
            assert proof["upper_bits"] is None or proof["upper_bits"] < proof["floor_bits"]
            return None, "all legal readings below absolute mean floor", []
        selected = raw["absolute"]["eligible"]
        if selected is not None and selected["score"] < frozen["absolute"]["min_mean_log2_bits"]:
            return None, "exact top reading below absolute mean floor", []
        if raw["profiles"]["5"]["evidence"]["candidates"] == 0:
            return None, "empty pool", []
        return None, "unresolved matched reference", missing
    pick, reason = decide(raw, references(name, pools), frozen)
    return pick, reason, []
