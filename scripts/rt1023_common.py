"""Independent puzzle audit, step 1023. No historical solver imports."""
from pathlib import Path
import datetime as dt, hashlib, json, subprocess, os, time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/redteam_hybrid_1023_20261104'
GEN = OUT/'generated'
HIST = Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/hybrid_naming_1019_20261104')
LMROOT = HIST.parent/'language_naming_1013_20261104'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
START = '2026-11-04T18:27:37+00:00'
for p in [OUT, GEN, GEN/'tmp', GEN/'inputs', GEN/'outputs', GEN/'answers', GEN/'books']:
    p.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(GEN/'tmp'), PYTHONPYCACHEPREFIX=str(GEN/'cache'),
                  OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1')

def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    Path(p).write_text(json.dumps(x,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
    p=Path(p)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)} if p.exists() else {'path':str(p),'missing':True}
def checkpoint(stage, **kw):
    now=dt.datetime.now(dt.timezone.utc)
    row={'stage':stage,'utc':now.isoformat(),'charged_minutes':(now-dt.datetime.fromisoformat(START)).total_seconds()/60,**kw}
    with (OUT/'CLOCK1023.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    if row['charged_minutes']>200: raise RuntimeError('200-minute conservative machine ceiling')
    return row

def readers(n,a):return [3*i for i in range(a)] if n==83 and a==27 else [n*i//a for i in range(a)]
def action(n,a,x,k,letter):
    """Literal chart pull, constructed through independent physical coordinates."""
    bank=[2*i for i in range(a)]; rest=[i for i in range(n) if i not in bank]
    c=readers(n,a); h=[None]*n
    for t in range(a):h[c[t]]=bank[(t+k)%a]
    remaining=[i for i in range(n) if i not in h]
    for site,val in zip([i for i in range(n) if h[i] is None],remaining):h[site]=val
    hinv=[h.index(i) for i in range(n)]
    b=(letter+k)%a
    t=list(range(n))
    if b:
        for seq,shift in [(bank,b+x),(rest,3*b+x)]:
            for rank,site in enumerate(seq):t[site]=seq[(rank+shift)%len(seq)]
    return [hinv[t[(h[site]+1)%n]] for site in range(n)]

def physical(n,a,w,q, ct=None,text=None, reset=True):
    """Move labelled cards to inverse-pull destinations, rather than solver origins."""
    if sorted(q)!=list(range(n)):raise ValueError('nonbijective card naming')
    if len(w)!=4 or w[2:]!=[0,0] or not all(0<=v<a for v in w):raise ValueError('illegal A4 keyword')
    acts=[action(n,a,w[0],w[1],i) for i in range(a)]
    dest=[[p.index(i) for i in range(n)] for p in acts]
    rs=readers(n,a); decoded=[]; encrypted=[]; pos=q[:]
    bodies=ct if ct is not None else text
    for j,body in enumerate(bodies):
        if reset or j==0:pos=q[:]
        pt=[];out=[]
        for z in body:
            if text is None:
                if pos[z] not in rs:raise ValueError('glyph is outside read bank')
                letter=rs.index(pos[z])
            else:letter=z
            glyph=pos.index(rs[letter]);out.append(glyph);pt.append(letter)
            pos=[dest[letter][v] for v in pos]
        decoded.append(pt);encrypted.append(out)
    return decoded,encrypted

def grade(n,a,ct,w,q,answer):
    total=sum(map(len,answer['text']))
    try:
        pt,enc=physical(n,a,w,q,ct=ct)
        original,original_ct=physical(n,a,answer['w'],answer['q'],text=answer['text'])
        diffs=[(j,i) for j,b in enumerate(pt) for i,v in enumerate(b) if v!=answer['text'][j][i]]
        reen=enc==ct and physical(n,a,w,q,text=pt)[1]==ct
        leading=all(i==0 for j,i in diffs)
        # Both complete legal physical keys are a direct ciphertext-equivalence witness.
        cert=reen and original_ct==ct
        return {'correct':total-len(diffs),'total':total,'residual':diffs,'leading_only':leading,
                'certificate':'EXACT' if not diffs else ('LEADING_TWO_LEGAL_KEYS' if leading else 'TWO_LEGAL_KEYS'),
                'reencrypts':reen,'certified':cert,'owner_pass':cert and total-len(diffs)>=.98*total}
    except ValueError as e:return {'correct':0,'total':total,'owner_pass':False,'error':str(e)}
