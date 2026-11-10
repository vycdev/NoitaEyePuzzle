"""A source-free reachable-card bound for a common-reset puzzle deck."""
from ef1247_run import *

def generator_rank(u):
    # Minimal number of transpositions = N minus number of cycles, including
    # fixed points. This also counts a spanning forest for its card orbits.
    return len(u)-len(shape(dict(enumerate(u)))['cycles'])
def reachable(actions,readers):
    n=len(actions[0]);d=DSU(n)
    for u in actions:
        for x,y in enumerate(u):d.union(x,y)
    roots={d.find(x) for x in readers}
    return [x for x in range(n) if d.find(x) in roots]

def finite_checks():
    checks=0
    # Complete tiny move tables and reader banks, independent graph reachability
    # versus closure under every move. No sampled plaintext premise is needed.
    for n,A in [(3,1),(3,2),(4,1),(4,2)]:
        perms=list(itertools.permutations(range(n)))
        for actions in itertools.product(perms,repeat=A):
            rank=sum(generator_rank(u) for u in actions)
            for readers in itertools.combinations(range(n),A):
                graph=set(reachable(actions,readers));orbit=set(readers)
                while True:
                    new=orbit|{u[x] for u in actions for x in orbit}
                    if new==orbit:break
                    orbit=new
                assert graph==orbit
                assert len(orbit)<=A+rank
                k=max(sum(x!=y for x,y in enumerate(u)) for u in actions)
                assert len(orbit)<=A*max(k,1)
                checks+=1
    return checks

def run():
    checkpoint('continuation_rank_before')
    finite=finite_checks();rows=[]
    for kind in KINDS:
        vals=[]
        for i in range(30):
            rng=random.Random(1247900000+100*KINDS.index(kind)+i)
            deck,actions=key(kind,rng)
            total_rank=sum(generator_rank(u) for u in actions)
            reach=reachable(actions,[3*a for a in range(27)])
            assert len(reach)<=min(83,27+total_rank)
            vals.append(dict(total_rank=total_rank,reachable_cards=len(reach),maximum_support=max(sum(x!=y for x,y in enumerate(u)) for u in actions)))
        rows.append(dict(kind=kind,keys=30,reachable_range=[min(x['reachable_cards'] for x in vals),max(x['reachable_cards'] for x in vals)],total_rank_range=[min(x['total_rank'] for x in vals),max(x['total_rank'] for x in vals)]))
    pilot=json.loads((G/'pilot_rows.json').read_text())
    output=[]
    for kind in KINDS:
        a=[r['metrics']['core1071']['labels'] for r in pilot if r['kind']==kind]
        if kind.startswith('support'):
            k=int(kind[7:]);assert max(a)<=min(83,27*k)
        output.append(dict(kind=kind,packets=len(a),observed_labels_range=[min(a),max(a)]))
    ct=eye();L=len(set(sum(ct,[])))
    dump('REACHABLE_CARD_RANK',dict(observed_labels=L,reader_sites=27,minimum_total_generator_rank=L-27,minimum_maximum_generator_support=math.ceil(L/27),
       theorem='With A fixed readers and a common reset deck, every output lies in a generator orbit meeting the readers. Join each cycle of every U_a by a tree; these forests have total edge count sum ind(U_a), where ind(U)=N-number_of_cycles(U). Thus distinct output labels <= A+sum ind(U_a). If each support<=k, ind(U_a)<=k-1 for nonidentity moves, hence labels<=A*k (identity case separately <=A).',
       consequence='For A27 and 83 observed glyphs, sum ind(U_a)>=56. All full moves of support<=3 give at most81 reachable glyphs and are impossible, regardless of plaintext copies, key prior, glyph naming or text length. At least one full move has support>=4. This does not exclude sparse T_a after a common rotation.',
       parity_extension='If the written model additionally requires every full U_a even, support<=4 permits only rank<=2, so at least one full move needs support>=5. Not assumed for general C0.',
       alphabet_sensitivity='For A30, rank>=53; support<=2 is excluded but support3 is not excluded by this argument. The A27 premise is explicit.',
       exhaustive_tiny_checks=finite,native_random_key_checks=270,native_controls=rows,matched_pilot_label_counts=output))
    checkpoint('continuation_rank_complete',exhaustive_checks=finite)

if __name__=='__main__':run()
