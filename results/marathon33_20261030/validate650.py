"""Deterministic replay and independent recount after the binding phase stop."""
from run650 import *
import ast, types
def main():
    clock('validation_before');checkfreeze('FREEZE.json')
    # Extract only the pinned611 specification-written slow oracle functions.
    src=D/'vendor632/reused611/audit611.py';tree=ast.parse(src.read_text())
    bodies=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ('slow_detect','slow_floors','slow_lags')]
    ns={'collections':collections,'T':types.SimpleNamespace(FLOORS=P['floors'])}
    exec(compile(ast.Module(body=bodies,type_ignores=[]),str(src),'exec'),ns)
    receipt=[];characters=0;nulls=0;audits=[]
    replay=G/'validation_replay';replay.mkdir(exist_ok=False)
    for stage in ('physical','phase_reference'):
        before=time.monotonic();dest=replay/(stage+'.jsonl')
        node('worker650.cjs',G/stage/'jobs.json',dest,START.timestamp()+13200)
        assert dest.read_bytes()==(G/stage/'packets.jsonl').read_bytes()
        qs=rows(dest);by={(q['id'],q['trial']):q for q in qs}
        for i,q in enumerate(qs):
            if q['control']:null_verify(q,by[q['parent_id'],q['trial']]);nulls+=1
            else:characters+=(Own.verify(q) if q['id'] in ARMS else V.verify(q))
            if stage=='physical' or i<16:
                H=ns['slow_detect'](q['S']);assert H==q['H'];f=ns['slow_floors'](q['S'],H);s=score(q)
                for k,v in f.items():assert s[k]==v,(stage,i,k,s[k],v)
                hits,opp=ns['slow_lags'](q['S']);assert s['lag_counts']==hits and s['opportunities']==opp
                slow_routes(q['S']);audits.append(dict(stage=stage,id=q['id'],trial=q['trial'],passages=len(H),floor_hits=f['hits']))
        receipt.append(dict(stage=stage,rows=len(qs),byte_equal=True,elapsed_seconds=time.monotonic()-before,replay=pin(dest)))
        clock('validation_'+stage+'_checkpoint')
    mech=json.loads((D/'MECHANICAL_CONTROLS.json').read_text())
    # Complete exact mask census independently through the third Python codec.
    from fractions import Fraction
    enumerations=[]
    for arm in ARMS:
        for n in (7,8,9):
            m=n//2;local=dict(id=arm,n=n,m=m,A=2,L=list(range(n)),tapes=[])
            if arm=='D_BATCH_SUM':
                # Public tapes are pulled from independently replayed toy key specs.
                # They are requested from first implementation only as supplied keys.
                continue
            binary=list(itertools.product((0,1),repeat=4));count=0
            prefix=[t%2 for t in range(24)];tail=[t%2 for t in range(13)]
            for a in binary:
                for b in binary:
                    for mid in binary:
                        x=prefix+list(a)+list(mid)+list(b)+tail;y=prefix+[1-v for v in a]+list(mid)+[1-v for v in b]+tail
                        sx=Own.codec(local,x);sy=Own.codec(local,y)
                        count+=''.join('1' if u==v else '0' for u,v in zip(sx,sy))==TARGET
            saved=next(z for z in mech['arms'][arm]['conditional_mask'] if z['N']==n)
            assert count==saved['exact_mask_numerator']
            enumerations.append(dict(arm=arm,N=n,numerator=count,denominator=4096,exact=str(Fraction(count,4096))))
    # Rebuild the reference and Eye count gate from saved structural rows only.
    reference=json.loads((D/'PHASE_REFERENCE.json').read_text());packetrows=rows(G/'phase_reference/packets.jsonl')
    rebuilt=[dict(trial=q['trial'],language=q['language'],book=q['book'],**residues(q['H'])) for q in packetrows]
    assert rebuilt==reference['rows'];values=sorted(r['concentration'] for r in rebuilt);assert [values[1],values[62]]==reference['central95']
    eye=json.loads((D/'EYE_RESIDUES.json').read_text());c=[0]*4
    for r in eye['passage_rows']:assert r['difference']==r['other_start']-r['start'] and r['residue']==r['difference']%4;c[r['residue']]+=1
    assert c==eye['counts'] and max(c)/18==eye['concentration']
    gate=json.loads((D/'PHASE_GATE.json').read_text());assert gate['status']=='NO_COVARIANT_ARM' and not gate['kept']
    # Replay arithmetic/serialization tests with no new source groups.
    assert finalizer_controls()==json.loads((D/'FINALIZER_CONTROLS.json').read_text())
    assert detector_controls()==json.loads((D/'DETECTOR_FIXTURES.json').read_text())
    save('VALIDATION.json',dict(status='PASS',independent_characters=characters,nulls_checked=nulls,replays=receipt,slow_blocks=len(audits),slow_passages=sum(a['passages'] for a in audits),audits=audits,independent_mask_enumerations=enumerations,third_encoder_scope='Every original in physical controls and all64 K0 reference groups; three non-deck complete4096-case mask censuses per toyN; deck toy census already matched independent JS inverse-location encoder.',slow_oracle_source=pin(src),eye_raw_rereads=0,canonical_reference_and_eye_gate_rebuild=True,finalizer_and_fixture_rebuild=True,main='No main groups exist after binding phase stop; all-corner replay is vacuous, not a positive recovery claim.'))
    clock('validation_checkpoint')
if __name__=='__main__':main()
