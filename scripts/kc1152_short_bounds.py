"""Rigorous upper counting bounds for committed short-rule puzzle families."""
from kc1152_count import api
from kc1152_common import *
import sa1060_physical as physical
def screen(rule,w):
    act=physical.maps(rule,27,w);rs=[83*a//27 for a in range(27)]
    inv=[act[0].index(p) for p in range(83)]
    # Flushed FIFO3contexts 00x000 have the common deck prefix C followed by
    # action_x. Relative to 000000, relabelling is C Px P0^-1 C^-1.
    relative=[tuple(P[inv[p]] for p in range(83)) for P in act]
    comm=next(((x,y,p) for x in range(27) for y in range(x) for p in range(83) if relative[x][relative[y][p]]!=relative[y][relative[x][p]]),None)
    F=None
    for x in range(27):
        left={act[x][r]:i for i,r in enumerate(rs)}
        for y in range(27):
            if x==y:continue
            for j,r in enumerate(rs):
                p=act[y][act[0][r]]
                if p in left:
                    F=dict(contextA=[0,0,x,0,0,0],contextB=[0,0,y,0,0,0,0],clocks=[6,7],sourceA=(left[p]-3)%27,sourceB=(j-3)%27,cancelled_common_prefix_site=p);break
            if F:break
        if F:break
    if F is None:
        sites=collections.defaultdict(list)
        for x in range(27):
            for z in range(27):
                for u,r in enumerate(rs):sites[act[x][act[z][r]]].append((x,z,u))
        for y in range(27):
            for v in range(27):
                for j,r in enumerate(rs):
                    p=act[y][act[v][act[0][r]]]
                    match=next(((x,z,u) for x,z,u in sites[p] if x!=y),None)
                    if match:
                        x,z,u=match;F=dict(contextA=[0,0,x,z,0,0,0],contextB=[0,0,y,v,0,0,0,0],clocks=[7,8],sourceA=(u-3)%27,sourceB=(j-3)%27,cancelled_common_prefix_site=p);break
                if F:break
            if F:break
    if F is None:
        # Exact union of occupied sites over every intermediate source word,
        # with a witness word retained per site. This does not average banks
        # or assume the two body histories have the same letters.
        occupied={r:([],u) for u,r in enumerate(rs)}
        for k in range(42):
            following={}
            for z,P in enumerate(act):
                for p,(word,u) in occupied.items():following.setdefault(P[p],([z]+word,u))
            left=collections.defaultdict(list)
            for x,P in enumerate(act):
                for p,(word,u) in occupied.items():left[P[p]].append((x,word,u))
            for y,P in enumerate(act):
                for p,(rightword,v) in following.items():
                    site=P[p];match=next(((x,word,u) for x,word,u in left[site] if x!=y),None)
                    if match:
                        x,word,u=match;F=dict(contextA=[0,0,x]+word+[0,0,0],contextB=[0,0,y]+rightword+[0,0,0],clocks=[6+k,7+k],sourceA=(u-3)%27,sourceB=(v-3)%27,cancelled_common_prefix_site=site);break
                if F:break
            if F:break
            occupied=following
    return dict(keyword=w,noncommuting_copy_relabellings=comm is not None,commutator_witness=comm,UNARY_SCREEN1100_F=F is not None,F_witness=F,scope='Exact flushed-FIFO3 context witness for the committed encoder, not quantitative replication of every observed copy mask.')
def main():
    clock('short_rule_bounds_before')
    menus=dict(B2=[27]*6,H3=[3]*3+[4]*3,L1=[16]*6,T1=[27]*6)
    write(R/'SHORT_DECLARATIONS1152.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),after_Eye=True,independent_scope='Analytic completion of inventoried synthetic models only; not a new Eye fit or route selection.',domains=menus,naming='83!free',reach='For any fixed prior-three-letter history, a->a+sum(x+1)mod27 is a bijection; deck readers are27distinctsites. Therefore exactly27glyphs per valid prefix, independent of the delayed action.',witness_menu='For i=0..26, keyword_j=i mod domain_j. This fixed finite menu is only for existential mechanism witnesses. Paid mechanical family remains the full Cartesian product.',alias_scope='Exact alias count unfinished. Use the certified N paid tuple count as an upper bound on distinct all-text encryption maps. E1027 upper bounds are hundreds of orders below1e-6, so classification is rigorous, but these are not claimed exact class-count receipts.'))
    reports=[]
    for rule,domains in menus.items():
        M=math.prod(domains);Q=math.factorial(83);r=api()['admission_report'](label=rule+'_FREE_BOUND',mechanical_count=M,naming_count=Q,alias_classes=M*Q,reach=[27],first_death=lambda raw:None,proof=dict(paid='Exact Cartesian product of canonical six-digit domains from sa1055_controls.canonical times83!initialnamings.',aliases='The number of distinct all-source maps is at most the number of paid tuples. This is a certified upper bound, not an exact equality.',reach='The contextual source-rank shift is bijective and readers are distinct; each fixed key accepts iid glyphs with probability27/83 per valid prefix.'))
        r['certified_alias_classes_upper_bound']=r.pop('alias_classes')
        r['expected_random_alias_classes1027_upper_bound']=r.pop('expected_random_alias_classes1027')
        r['exact_alias_classes']=None;r['aliases_per_class']=None
        r['generic_api_uniform_survive49_unusable']=r.pop('uniform_survive49')
        witnesses=[]
        for i in range(27):
            s=screen(rule,[i%d for d in domains]);witnesses.append(s)
            if s['noncommuting_copy_relabellings'] and s['UNARY_SCREEN1100_F']:break
        r.update(classification='IDENTIFIABLE',classification_basis='E49exact>=1; Eclasses1027certifiedupper<=1e-6. Alias equality not asserted.',horizon_status='NOT_RUN; generic None means unresolved.',screens=witnesses,passes_both_screens=any(s['noncommuting_copy_relabellings'] and s['UNARY_SCREEN1100_F'] for s in witnesses),decoder_calls=0,Eye_calls=0)
        reports.append(r)
    write(R/'SHORT_BOUNDS1152.json',dict(reports=reports,exact_alias_counts_complete=False))
    clock('short_rule_bounds_checkpoint',models=4)
if __name__=='__main__':main()
