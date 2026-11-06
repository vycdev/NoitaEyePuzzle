"""Static source-class anatomy of capped SMT calls; no search or domain claims."""
from jp1088_common import *
from jp1088_recount import classes
def main():
    rows=[]
    for row in read(R/'BENCHMARK1088.json')['rows']:
        if not row['rung'].startswith('P'):continue
        p=read(ROOT/row['call']['input']['path']);groups=classes(p);flat=sum(p['crib'],[])
        assert digest(groups)==p['class_digest'];gid={};known={}
        for i,g in enumerate(groups):
            vals={flat[q] for q in g if flat[q]>=0};assert len(vals)<=1
            if vals:known[i]=next(iter(vals))
            for q in g:gid[q]=i
        lens=list(map(len,p['cipher']));off=[sum(lens[:i]) for i in range(len(lens))]
        fixed=lambda b,t:gid[off[b]+t] in known
        true_guards=0;false_guards=0
        for h in p['passages']:
            pairs=[(gid[off[h['i']]+h['start']+d],gid[off[h['j']]+h['other_start']+d]) for d in (-3,-2,-1)]
            true_guards+=all(x==y or x in known and y in known and known[x]==known[y] for x,y in pairs)
            false_guards+=any(x in known and y in known and known[x]!=known[y] for x,y in pairs)
        bp=(ROOT/row['call']['output']['path']).with_suffix('.build.json')
        rows.append(dict(id=row['id'],rung=row['rung'],status=row['status'],cap_seconds=row['call']['cap_seconds'],
          plaintext_classes=len(groups),explicitly_named_classes=len(known),latent_classes=len(groups)-len(known),
          literal_crib_positions=sum(v>=0 for v in flat),copy_propagated_named_positions=sum(len(g) for i,g in enumerate(groups) if i in known),
          known_rolling_indices=sum(all(fixed(b,u) for u in range(max(0,t-3),t+1)) for b,n in enumerate(lens) for t in range(n)),
          known_delayed_drivers=sum(fixed(b,t-3) for b,n in enumerate(lens) for t in range(3,n)),
          context_guards_true_from_input=true_guards,context_guards_false_from_input=false_guards,
          context_guards_not_proved_from_input=18-true_guards-false_guards,
          initial_label_variables=83,free_nonorigin_reader_variables=26,action_endpoint_variables=324,
          dependent_action_images=2241,affine_coefficients=2 if p.get('affine_prior') else None,
          last_build=read(bp) if bp.exists() else None,
          certified_full_key_returned=row['certificate'] is not None,
          search_depth=None,remaining_internal_domains=None))
    write(R/'ANATOMY1088.json',dict(rows=rows,
          scope='Static counts from frozen input equalities/cribs, plus last saved build stage. These are not internal SMT domains or proof of variables remaining unfixed. Capped SMT runs expose no certified domain/depth census. Native domain snapshots are in BENCHMARK rows.'))
    print(canon(dict(rows=len(rows),summary=[{k:r[k] for k in ('id','latent_classes','copy_propagated_named_positions','context_guards_true_from_input')} for r in rows])))
if __name__=='__main__':main()
