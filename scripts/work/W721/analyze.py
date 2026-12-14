"""W721 analysis: merge eye cells with the two nulls, apply the fixed decision rules, write compact tables."""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w721lib as w

OUT = w.OUTDIR + "/"


def key_val(L):
    return 10 ** 6 if L is None else L


def main():
    eye = json.load(open(OUT + "eye.json"))
    nd = json.load(open(OUT + "null_decks.json"))["res"]
    ns = json.load(open(OUT + "null_shuffle.json"))["res"]
    rows = []
    leads = []
    for c in eye["cells"]:
        kd = "%s|%s|%s" % (c["rule"], c["kmode"], c["hyp"])
        ks = "%s|%s|%s|%s" % (c["deck"], c["rule"], c["kmode"], c["hyp"])
        dn = nd[kd]
        sn = ns[ks]
        nulls = [x for x in dn + sn]
        nullL = [x[0] for x in nulls if not isinstance(x[0], str)]
        n_rej = sum(1 for x in nulls if isinstance(x[0], str))
        row = dict(deck=c["deck"], rule=c["rule"], kmode=c["kmode"], hyp=c["hyp"], status=c["status"])
        if c["status"] == "ok":
            L = c["minL"]
            row.update(minL=L, minL2=c["minL_2"], minL41=c["minL_41"], rows=c["rows"], comps=c["comparisons"],
                       cycle_rows=c.get("cycle_rows"), clock_nodes=c.get("clock_nodes"),
                       chance_log10=c.get("chance_log10"), verified=c.get("verified"))
            below_all = all(key_val(L) < key_val(x) for x in nullL) and len(nullL) > 0
            frac_le = sum(1 for x in nullL if key_val(x) <= key_val(L)) / max(len(nullL), 1)
            row.update(null_n=len(nullL), null_rejected=n_rej, null_frac_le=round(frac_le, 3),
                       null_none=sum(1 for x in nullL if x is None),
                       null_min=min((x for x in nullL if x is not None), default=None),
                       null_decks_none=sum(1 for x in dn if x[0] is None),
                       null_shuf_none=sum(1 for x in sn if x[0] is None))
            lead = L is not None and c.get("chance_log10") is not None and c["chance_log10"] <= -6 and below_all
            row["lead"] = lead
            if lead:
                leads.append(row)
        rows.append(row)
    json.dump({"rows": rows, "leads": leads}, open(OUT + "analysis.json", "w"), indent=0)
    # summaries
    st = collections.Counter(r["status"] for r in rows)
    print("status", dict(st))
    ok = [r for r in rows if r["status"] == "ok"]
    print("none", sum(1 for r in ok if r["minL"] is None), "consistent", sum(1 for r in ok if r["minL"] is not None))
    print("verified", sum(1 for r in ok if r["verified"]), "/", len(ok))
    print("leads", len(leads))
    for r in leads:
        print("LEAD", r)
    return rows


if __name__ == "__main__":
    main()
