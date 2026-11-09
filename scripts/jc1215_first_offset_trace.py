"""Complete first-tuple root traces with scalar sets and independent matching."""
from jc1215_common import *
from jc1215_models import rankperm,chart
def match(dom):
    owner={}
    def aug(g,seen):
        for x in sorted(dom[g]):
            if x in seen:continue
            seen.add(x)
            if x not in owner or aug(owner[x],seen):owner[x]=g;return True
        return False
    return all(aug(g,set()) for g in sorted(range(83),key=lambda g:len(dom[g])))
def main():
    clock('complete_scalar_first_root_constraints');cfg=read(R/'CONTRAST_FREEZE1215_M1_BEATTY17.json')['config'];old=read(R/'FIRST_CONSTRAINT1215_M1_BEATTY17.json');P=cfg['periods'][0];k=cfg['ranks'][0];u=cfg['multipliers'][0];e=cfg['powers'][0];c=cfg['shifts'][0]
    sites=[(u*pow(a+1,e,83)+c)%83 for a in range(27)];masks=[{rankperm(cfg['base_name'],j+P*k)[x] for x in sites} for j in range(P)];rows=[]
    def allow(b,t,offs):
        m=set()
        for o in (offs if t>=49 else [0]):
            for v in ([0] if t==0 else range(3)):m.update(masks[((t if t<49 else t-ALIGN[b]+o)+v)%P])
        return {chart(b)[x] for x in m} if t>=49 else m
    for i,p in enumerate(read(JOB/'calls/parent_M1_BEATTY17.json')['parents']):
        prior=old['rows'][i];event=prior['first_empty']
        if event is not None:rows.append(prior|dict(first_constraint=event,source='Original scalar group-unary trace'));continue
        ct=p['ct'];dom=[set(range(83)) for _ in range(83)]
        for b,row in enumerate(ct):
            for t,g in enumerate(row):dom[g]&=allow(b,t,cfg['body_offsets'][b])
        assert all(dom)
        for b,row in enumerate(ct):
            if len(cfg['body_offsets'][b])==1:continue
            seen=set();suffix=[];freq=collections.Counter()
            for t in range(49,len(row)):
                q=(row[t],(t-ALIGN[b])%P)
                if q not in seen:seen.add(q);suffix.append((q[0],q[1],t));freq[q[0]]+=1
            suffix.sort(key=lambda q:-freq[q[0]])
            for off in cfg['body_offsets'][b]:
                dd=[s.copy() for s in dom];ok=True
                for g,j,t in suffix:
                    before=len(dd[g]);dd[g]&=allow(b,t,[off])
                    if not dd[g]:event=dict(stage='prefilter_body_offset',body=b,cell=t,glyph=g,base_phase=j,offset=off,before_size=before,after_size=0);ok=False;break
                if event or ok:break
            if event:break
        if event is None and not match(dom):event=dict(stage='prefilter_Hall',reason='No injective naming; individual domains remain nonempty')
        def joint(b,d):
            if b==9:return None
            if len(cfg['body_offsets'][b])==1:return joint(b+1,d)
            for off in cfg['body_offsets'][b]:
                dd=[s.copy() for s in d]
                for t in range(49,len(ct[b])):
                    g=ct[b][t];before=len(dd[g]);dd[g]&=allow(b,t,[off])
                    if not dd[g]:return dict(stage='joint_offset_domain',body=b,cell=t,glyph=g,offset=off,before_size=before,after_size=0)
                if not match(dd):return dict(stage='joint_offset_Hall',body=b,offset=off,reason='No injective naming; individual domains remain nonempty')
                q=joint(b+1,dd)
                if q:return q
            return None
        if event is None:event=joint(0,dom)
        assert event is not None
        rows.append(prior|dict(first_constraint=event,source='Scalar continuation through stable frequency-ordered body-offset unions, exact bipartite matching and joint offset branch'))
    dump('FIRST_CONSTRAINT_COMPLETE1215',dict(utc=utc(),rows=rows,parents=4,all_first_constraints_located=True,Eye_bytes_opened=0,scope='First unaliased outer tuple only; first encountered failed constraint/offset branch. No universal first-death cell is asserted. Hall failure empties the joint assignment set without requiring an empty individual domain.'))
    checkpoint('complete scalar first-constraint locations on all four parents')
if __name__=='__main__':main()
