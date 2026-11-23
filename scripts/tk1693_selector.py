"""The frozen decision using only the pool evidence it can act on."""

from sr1652_rule import REFERENCE_LIFT


def decide(raw, refs, frozen):
    if raw is None or raw["status"] != "COMPLETE":
        return None, "unresolved"
    rule = frozen["stock"]
    profile = raw["profiles"]["5"]["evidence"]
    count = profile["candidates"]
    best = profile["best"]
    lead = profile["lead"]
    selected = raw["absolute"]["eligible"]
    references = [ref["best"] for ref in refs if ref["best"] is not None]
    above_null = not references or (best is not None and best > max(references)+rule["null_margin"])
    unique = count > 1 and selected is not None
    wide = lead is not None and lead >= rule["min_lead"]
    branch = "absolute"

    if len(references) < rule["min_nulls"]:
        fallback = "insufficient matched null evidence"
    elif best is None or profile["variable_letters"] < rule["min_variable"]:
        fallback = "insufficient variation"
    else:
        fallback, branch = None, "1648"
        if not unique:
            return None, "tied top score"
        if not above_null:
            return None, "top score within matched null envelope"
        if not wide:
            return None, "top two candidates too close"

    if not count:
        return None, "empty pool"
    if fallback and count > 1 and not (unique and above_null and wide):
        return None, fallback

    floor = frozen["absolute"]["min_mean_log2_bits"]
    if fallback and (selected["score"] < floor or selected["lift"] < REFERENCE_LIFT):
        return None, "suffix score below the absolute or matched-shuffle floor"
    if selected["score"] < floor:
        return None, "absolute mean below floor"
    if selected["lift"] < max(frozen["threshold"], REFERENCE_LIFT):
        return None, "absolute shuffle lift below floor"
    return selected["certificate"], branch


def references(name, pools):
    from rg1678_panel import reference_names
    return [dict(best=raw["profiles"]["5"]["evidence"]["best"])
            for role in reference_names(name)
            if (raw := pools.get(role)) is not None and raw["status"] == "COMPLETE"]
