"""Frozen table, comparison schema, and prose. Inputs are explicit per-record rows."""
import json, statistics
ARMS=('K0','LF4','AS8','EQ8')
def table(rows, n=8):
    result={}
    for a in ARMS:
        for kind in ('original','null'):
            z=[r for r in rows if (r['id'],r['kind'])==(a,kind)]
            if len(z)!=n or len({r['trial'] for r in z})!=n:raise ValueError('missing or duplicate row')
            result[a+'_'+kind]={'n':n,'lag10':statistics.median(r['lag_counts'][9] for r in z),'S2':statistics.median(r['S2'] for r in z),'E8':statistics.median(r['E8'] for r in z),'support':statistics.median(r['support']['best'] for r in z),'joint':sum(r['joint'] for r in z),'triangle':sum(r['support']['flag'] for r in z),'floors':{k:sum(r['floors'][k] for r in z) for k in z[0]['floors']}}
    return result

def prose(status,tables=None,coverage=None,detail=''):
    if status not in ('AGREEMENT','DISCREPANCY','FAILED_CONTROL','INCOMPLETE','SEALED'):raise ValueError('invalid status')
    out=[f'# AS8/EQ8 historical pilot independent rebuild\n\n**{status}. No readable unknown text appeared or was sought.**\n']
    if tables:
        out.append('\n| Arm | S2 | E8 | Median support | Triangle | Joint |\n|---|---:|---:|---:|---:|---:|\n')
        for name,row in tables.items():out.append(f"| {name} | {row['S2']} | {row['E8']:.6f} | {row['support']} | {row['triangle']}/{row['n']} | {row['joint']}/{row['n']} |\n")
        out.append('\nThese are same-subset medians of the specified historical groups. E8 is the median of each group’s ratio, not a pooled ratio. Floors are contextual; this is an exposed finite census with shared source, key factory, detector, scorer and null algorithm. No family weight or recovery-gate credit follows. Six canonical floors are passages at least 18, extras 13, offsets 4, closures 69, noncommuting 119, and support 25 with no conflict. The null retains openings and fork ticks, body histograms, detected blocks under a common label map, and no adjacent doubles; its 2048 feasibility-conditioned proposals are not a uniform-mixing claim.\n')
    out.append(f'\nComparison coverage: {coverage if coverage is not None else "not yet performed"}. {detail}\n')
    return ''.join(out)

def equality(own,producer):
    """Return field-level exact comparisons; absent schema fields are failures."""
    report={}
    for k in ('source','base_core','original','null','null_receipt','lag_counts','opportunities','S2','E8','support','conflicts','flags'):
        report[k]=k in own and k in producer and own[k]==producer[k]
    return report
