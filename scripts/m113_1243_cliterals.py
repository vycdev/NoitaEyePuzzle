"""Zero-fit literal glyph-order namings, explicitly outside finite seed priors."""
from m113_1243_cmodels import *
import m113_1243_creadability as rb
def first_reader_rank(order,pool):
    rank=0;weight=1;pool=list(pool)
    for v in order[:27]:
        j=pool.index(v);rank+=j*weight;weight*=len(pool);pool.pop(j)
    return rank
def trials(d,ct,decoder=decode,encoder=encode,cellfn=data_cells,basefn=base_order):
    b,t=cellfn(d['recipe'])[0];excluded={ct[b][u]for u in(t-1,t+1)if 0<=u<L[b]and(b,u)in protected()};_,baseperm=basefn(ct,d['recipe']);pool=[v for v in baseperm if v not in excluded];seen=[]
    for g in sum(ct,[]):
        if g not in seen:seen.append(g)
    seen += [g for g in range(83)if g not in seen]
    orders=[('numeric glyph ascending',list(range(83))),('numeric glyph descending',list(range(82,-1,-1))),('first appearance in nine canonical bodies',seen),('reverse first appearance',seen[::-1])];rr=[]
    for name,order in orders:
        desired=[g for g in order if g not in excluded];key=first_reader_rank(desired,pool);q=decoder(d['recipe'],key,ct);r=dict(literal=name,integer_key=str(key),outside_frozen_seed_range=not(d['first']<=key<d['first']+d['count']),fitted_parameters=0,status=q['status'],first_illegality=q.get('cell'),law=q.get('law'),ordinal=q.get('ordinal'),interpretation='Deterministically set the complete first ordered27reader to the natural glyph order; remaining readers use the unchanged64bit-reduced seed schedule. Arbitrary-precision integer literal extension, not a counted unknown-key prior. No score or candidate output selects this order.')
        if q['status']=='LEGAL':
            assert encoder(d['recipe'],key,q['plaintext'],ct)==ct;r.update(full_text=''.join(ABC[v]for v in q['plaintext']),A27=rb.score(q['plaintext']),lexical=rb.lexical(q['plaintext']),exact_reencryption=True)
        rr.append(r)
    return rr
def main():
    setup();clock('glyph_order_literal_freeze');dump('GLYPH_ORDER_LITERAL_FREEZE1243',dict(utc=utc(),orders=['numeric glyph ascending','numeric glyph descending','first appearance in canonical nine-body order','reverse first appearance'],models='Each admitted design; same framing and physical reader program. Direct arbitrary-precision partial-Lehmer natural namings are literal extensions outside the finite seed priors, with zero fitted parameters. Preserve earlier seed0/last interpretations as separate trials.',code=pin(Path(__file__)),no_fitted_gate_required='Standing owner deterministic natural-key exemption.'));checkpoint('freeze direct glyph-reading-order literal extensions before calls');rb.prepare();ct=read(ROOT/read(G/'actual_cases.json')[0]['input']['path'])['ct'];rows=[dict(name=d['name'],trials=trials(d,ct))for d in designs()];dump('GLYPH_ORDER_LITERAL1243',dict(utc=utc(),rows=rows,legal=sum(q['status']=='LEGAL'for r in rows for q in r['trials']),trials=4*len(rows)));checkpoint('direct natural glyph-order literals all legal texts or first illegality')
if __name__=='__main__':main()
