"""Static crib-class anatomy and exposed solver diagnostics; no domain guesses."""
from bf1092_common import *
from bf1092_recount import classes
def main():
    rows=[]
    for name in ('PILOT1092','FULLTEXT1092','LADDER1092'):
        if not (R/(name+'.json')).exists():continue
        for row in read(R/(name+'.json'))['rows']:
            p=read(ROOT/row['call']['input']['path']);z=read(ROOT/row['call']['output']['path']);groups=classes(p);flat=sum(p['crib'],[]);known=flat[:];gid={q:i for i,g in enumerate(groups) for q in g};named=0;inconsistent=0
            for group in groups:
                values={flat[q] for q in group if flat[q]>=0};inconsistent+=len(values)>1
                if len(values)==1:
                    named+=1
                    for q in group:known[q]=next(iter(values))
            guards=collections.Counter()
            offsets=[sum(len(t) for t in p['cipher'][:b]) for b in range(len(p['cipher']))]
            for h in p['passages']:
                if h['start']<3 or h['other_start']<3:guards['unavailable']+=1;continue
                statuses=[]
                for d in range(-3,h['length']):
                    x=offsets[h['i']]+h['start']+d;y=offsets[h['j']]+h['other_start']+d
                    statuses.append('TRUE' if gid[x]==gid[y] or known[x]>=0 and known[x]==known[y] else 'FALSE' if known[x]>=0 and known[y]>=0 else 'LATENT')
                guards['FALSE' if 'FALSE' in statuses else 'LATENT' if 'LATENT' in statuses else 'TRUE']+=1
            build=ROOT/row['call']['output']['path'];build=build.with_suffix('.build.json')
            rows.append(dict(name=row['name'],status=row['status'],literal_positions=sum(v>=0 for v in flat),classes=len(groups),named_classes=named,latent_classes=len(groups)-named,propagated_named_positions=sum(v>=0 for v in known),inconsistent_classes=inconsistent,static_transport_guards=dict(guards),solver={k:z[k] for k in ('backend','nodes','max_depth','exact_matching_calls','root_open_bank_coordinates','deepest_open_bank_coordinates','deepest_open_actions','deepest_open_readers','path_variables','variables','build_seconds','transport_constraints','statistics','reason_unknown') if k in z},last_build=read(build) if build.exists() else None))
    write(R/'ANATOMY1092.json',dict(rows=rows,scope='Named/latent counts and guards are static consequences of the literal cribs and equality classes, not internal SMT variable domains or solution counts. Native deepest domains describe an encountered propagated node. UNKNOWN supplies no model exclusion.'))
if __name__=='__main__':main()
