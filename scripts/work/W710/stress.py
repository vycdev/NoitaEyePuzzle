"""Additional cross-implementation checks on fresh synthetic packets only."""
from collections import Counter
import os
from common import C,GEN,S,I,H,P,bind,Index,decks,indep,main,check,random,time,write
import short
import free
import private
import masks
import masks_verify
import space
import space_verify
import inside
import inside_verify
import pieces
import pieces_verify
import edit
import edit_verify
import counts
import count_audit
import events
import event_test
import event_verify
from free_spaces import supported
from masks import Set

def anagrams(d,prev,w,z,a,b,size,record):
    # The two shuffled passages have exactly the same character counts.
    ch=next(iter(counts.histograms(a,size)))
    assert ch==next(iter(counts.histograms(b,size)))
    cap=[counts.capacities(d,y,prev) for y in (w,z)]
    # Native Hall grids cover counts 0..7. Every planted letter needs
    # at most three. Check the full domains first, then verify that clipping
    # unused higher capacities preserves each demand exactly.
    full=counts.domains(*cap)
    if max(map(max,cap))>7: record['above_audit_grid']+=1
    assert max(ch)<=3
    cap=[bytes(min(v,7) for v in column) for column in cap]
    slots=counts.domains(*cap)
    assert all(slots[n][n]==full[n][n] for n in ch)
    assert counts.has_matching(tuple(sorted(slots[n][n] for n in ch if n)))
    vals=(H*64)()
    count_audit.verify(a,len(a),size-1,*cap,0,vals)
    assert vals[32:34]==[1,1]
    row=(C.c_uint64*1)()
    limits=bytes(max(j for j,v in enumerate(r) if v) for r in slots)
    assert supported(size,ch,1,ch,1,limits,len(limits),1,row)==1
    dx,dy=[events.dp(d,y,prev) for y in (w,z)]
    assert [dx,dy]==[events.positions(d,y,prev) for y in (w,z)]
    full_events=events.domains(dx,dy)
    m,n,u,v,t=events.domains([r[:8] for r in dx],[r[:8] for r in dy])
    for h in ch:
        for i,col in enumerate((u,v,t),2):
            assert col[h*n+h]==full_events[i][h*full_events[1]+h]
    bounds=dict(a=m,b=n,u=u,v=v,support=t)
    plain=a.replace(bytes([size-1]),b'')
    for src,spacing in ((a,False),(plain,True)):
        ans=event_test.test(src,size-1,spacing,m,n,u,v,t)
        assert not ans['cap'] and ans['passing']>=1
        if not spacing:
            got=event_verify.validate({ch:1},bounds,ans)
            assert got['first_failure']['possible']==1
    record['count_controls']+=1

def mask_checks(d,prev,w,text,a,sp,record):
    all_visits=masks.patterns(d,w,prev)
    phys=edit_verify.bank(d,w,prev)
    assert all_visits==list(phys)
    losses=masks.losses(all_visits,text,64)
    x=(C.c_ubyte*len(losses))()
    masks_verify.histogram(phys,len(phys),text,len(x),64,x)
    assert losses==bytes(x) and losses[0]==0
    record['loss_checks']+=len(x)
    for case in [(0,22,42,22),(0,21,21,22),(21,19,40,24)]:
        expected=pieces.compute(text,phys,case)
        t=(H*3)()
        pieces_verify.audit(d,w,prev,text,len(text),phys,len(phys),*case,t)
        assert t[:]==expected and expected[2]>0
        record['piece_checks']+=1
    stripped=text.replace(bytes([sp]),b'')
    local,stats=space.local(d,prev,w,stripped,sp)
    real=sum(1<<j for j,c in enumerate(a[:32]) if c==sp)
    assert (0,real) in local
    bank=edit_verify.bank(d,w[:32],prev)
    codes=(C.c_uint64*100000)()
    raw=(H*2)()
    n=space_verify.verify(d,prev,w,stripped,len(stripped),sp,bank,len(bank),len(codes),codes,raw)
    assert [(i>>32,i&0xffffffff) for i in codes[:n]]==local
    assert raw[0]==stats['total']
    record['spacing_placements']+=raw[0]
    return bank

def packet(d,size,rng,rep,record):
    a=bytes(rng.sample([j%size for j in range(64)],64))
    b=bytes(rng.sample(list(a),64))
    starts=rng.sample(range(83),size)
    steps=rng.choices(range(1,83),k=size)
    steps[a[0]]=82
    bank=[[d[(slot+j*step)%83] for j in range(83)] for slot,step in zip(starts,steps)]
    prev=bank[a[0]][0] if rep%2 else -1
    w,z=[bytes(indep.encode(bank,x,prev)) for x in (a,b)]
    assert [w,z]==[bytes(main.encode(bank,x,prev)) for x in (a,b)]
    assert check(d,prev,w,z,a,b)==(64,0)
    assert private.assess(private.emissions(a[:32],w,prev),private.emissions(b[:32],z,prev))==2
    text=a+b
    with Index(text) as idx:
        primary=idx.run(d,prev,w,z)
        brief=short.evaluate(idx,d,prev,w,z)
        assert primary['joint'][2]>0 and not primary['cap']
        assert brief['depth']==32 and brief['count']==primary['joint'][0]
    n=len(text)-63
    audit=bind(C.CDLL(str(GEN/'replay.dylib')),'audit',[S,S,I,S,I,P])
    mark=bind(C.CDLL(str(GEN/'local_marks.dylib')),'mark',[S,S,I,S,I,P])
    for h,y in enumerate((w,z)):
        hist=(H*65)()
        audit(d,y,prev,text,n,hist)
        q=primary['local'][h]
        assert hist[:]==q['domain']+q['matching']+[q['kept']]
        result=(C.c_ubyte*n)()
        mark(d,y,prev,text,n,result)
        assert result[64*h]==32
        record['marginals']+=n
    for k in (32,48,64):
        m=free.count(text,w,z,prev,k)[0]
        if k==32:
            choices=(I*(2*n*n))()
            assert private.retrieve(text,len(text),w,z,prev,n*n,choices)==m
        assert m>0
    x,y=[inside.view(text,len(text),v,prev) for v in (w,z)]
    info=inside.run(x,y,d)
    inside.close(x)
    inside.close(y)
    assert info['max_joint']==64
    for y in (w,z):
        out=(H*10000)()
        assert inside_verify.audit(d,y,prev,text,len(text),len(out),out)>0
    anagrams(d,prev,w,z,a,b,size,record)
    v=mask_checks(d,prev,w,text,a,size-1,record)
    if rep<2:
        # Disturb the supplied sequence at one or two arbitrary positions.
        for s in (text,text[1:],text[:4]+b'\0\1'+text[4:]):
            y,z=((C.c_ubyte*(len(s)+1))() for _ in range(2))
            edit.cheap(v,len(v),s,len(s),2,y)
            edit_verify.audit(v,len(v),s,len(s),z)
            assert bytes(y)==bytes(z) and y[0]<=2
            record['edit_boundaries']+=len(y)
    record['packets']+=1

def main_checks():
    assert os.environ.get('W710_CHECKED')=='1'
    tic=time.monotonic()
    record=Counter()
    rng=random.Random(710)
    for size in (27,30):
        for d in decks().values():
            for rep in range(4): packet(d,size,rng,rep,record)
            print(record,flush=True)
    assert record['count_controls']==record['packets']==16
    write('stress.json',dict(controls=record,seconds=time.monotonic()-tic))

if __name__=='__main__':
    main_checks()
