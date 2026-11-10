"""Frozen one-sided fixed-point placement for the Noita copy-map hypothesis."""
from fx1271_measure import *
from fx1271_fastcheck import FastNative
from fx1271_common import Native as PinnedNative
import bisect
LAWS=['C0nd','W16','W12','W8','L1249'];LANGS=['en','fi']

def load_key():
    ns=dict(globals())
    for name,ff in [('kc1152_models.py',{'readers','banks'}),('tc2_1165_models.py',{'defect','endpoint','legal','pulls','uniform_key'}),('wd1259_model.py',{'wide_local','wide_legal','wide_key'}),('ws1262_common.py',{'key'})]:defs(G/'frozen'/name,ff,ns)
    return ns['key']

# Pure historical source/encoder/replay routines; no historical initialization.
_H=dict(globals());defs(G/'frozen/ms1269_controls.py',{'source','_groups','encode','physical','validate_one','corpora'},_H)
encode,physical,validate_one,corpora=[_H[k] for k in ('encode','physical','validate_one','corpora')]

class Experiment:
    def __init__(self):
        self.plan=read(R/'PROTOCOL.json');self.c=contract()['S3'];self.corps=corpora();self.key=load_key()
        self.trim=self.plan['trim'];self.ws=windows(self.c,self.trim);self.d=partition(self.ws,self.c['background'],self.c['best_edit_cells']);self.native=FastNative(self.ws,self.c['background'])
        src=partition(self.c['original_windows'],self.c['background'],[]);gg=collections.defaultdict(list)
        for v in range(sum(L)):gg[src.find(v)].append(v)
        self.groups=list(gg.values())
    def source(self,corpus,seed):
        rng=random.Random(seed);raw=[]
        for n in L:
            k=rng.randrange(len(corpus)-n);raw.extend(corpus[k:k+n])
        for g in self.groups:
            a=raw[min(g)]
            for v in g:raw[v]=a
        pt=[raw[o:o+n] for o,n in zip(OFF,L)]
        for b,t in self.c['best_edit_cells']:
            a=rng.randrange(26);pt[b][t]=a+(a>=pt[b][t])
        return pt
    def packet(self,law,lang,index,phase,validate=False):
        phaseid={'reference':1,'standin':2,'main':3,'check':4}[phase]
        seed=1271000000000+phaseid*10**9+(lang=='fi')*10**8+index
        pt=self.source(self.corps[lang][index%2],seed)
        if validate:
            ref,_=_H['source'](self.c,self.corps[lang][index%2],seed);assert ref==pt,'SOURCE_PROJECTION_CHANGED'
        deck,moves,meta=self.key(law,seed+10**7*(LAWS.index(law)+1));ct,states=encode(pt,deck,moves)
        maps=self.native.run(ct,self.c['best_edit_cells']);s=statistic(maps,self.d)
        if validate:
            validate_one(pt,deck,moves,ct,states,maps,self.d)
            assert PinnedNative(self.ws,self.c['background']).run(ct,self.c['best_edit_cells'])==maps
        return dict(law=law,language=lang,index=index,phase=phase,book_index=index%2,**s,validated=validate)

def freeze():
    clock('stage2_freeze_before');b=read(R/'BRANCHES.json');sel=read(R/'SELECTED.json')['rows'];raw=next(x for x in sel if x['tag']=='S3' and x['trim']==0)
    assert raw['statistic']['nonzero_fixed_arrows']==16
    assert all(x['statistic']['nonzero_fixed_arrows']==16 for x in sel if x['tag']=='S3')
    decision=dict(primary='fixed_per_nonzero_run',trim=0,boundary_artifact=False,reason='All16 selected-S3 fixed arrows survive both full-source trim rebuilds. Each leave-one-window-out retains15 or16;14 arrows belong to fixed background, so a candidate-copy-boundary interpretation does not explain the count. Full branch trimmed ranges are in BRANCHES.',before_any_control=True)
    dump('STAGE1_DECISION',decision)
    plan=dict(version='fx1271-v1',statistic='fixed_per_nonzero_run',trim=0,tail='one-sided upper',p='(1 + number of controls >= Eye)/(N+1), ties included',correction=6,laws_for_rejection=['C0nd','W16','W12'],descriptive_laws=['W8','L1249'],reject='Corrected p < 0.01 in BOTH languages for a law; untested widths and priors stay open.',geometry='Selected1267 S3 original18 windows, fixed opening+mask background, edits(6,70),(7,83); same1269 implied mode0 maps and reduced-product-length formula.',source='A27 accent-folded prose; earliest-cell projection onto full original equality+background geometry, then two different-letter physical mutations; two alias-checked fresh works/language, equal alternation; no cipher-based selection.',keys='Exact1262 priors, random reset names, readers3a, all729 no-double conditioning; W(s) is perturbation T support after+1, not full move U support.',pilot=dict(reference_law='C0nd',reference_per_language=2048,heldout_per_law_language=10,heldout_laws=['W8','L1249'],pass_rule='At least6/10 W8 stand-ins have raw upper-tail p<0.0017 against same-language C0nd reference, in EACH language. L1249 descriptive only.',threshold=0.0017),main=dict(per_law_per_language=4096,fallback_per_law_per_language=2048,fallback_rule='After pilot rate, choose2048 only if40960 packets at the slower observed per-packet pilot rate plus600s closeout reserve would exceed8950 charged seconds. Freeze chosen N before any main draw.',condition='pilot passes',store='Per-packet scalar statistics only, no synthetic packet plaintext/ciphertext/key dumps.',sensitivity='Reuse same controls for min and max Eye statistic over all940 S3 branches, descriptive sensitivity; no new packets and no added rejection decisions.'),seeds='1271000000000+phase*10^9+I(FI)*10^8+index; phase reference1/standin2/main3/check4. Key seed adds10^7*(law order+1), laws C0nd,W16,W12,W8,L1249. Index alternates books.',worker_limit=2,parallel_compute_workers=1,slow_calls='Timed, reaped sequential batch children; no detach.',eye_key_fits=0,eye_decoder_calls=0,source_pin=pin(R/'SOURCES.json'),alias_check_pin=pin(R/'FINAL_ALIAS_CHECK.json'),branch_pin=pin(R/'BRANCHES.json'),decision_pin=pin(R/'STAGE1_DECISION.json'),code=[pin(ROOT/'scripts'/n) for n in ('fx1271_common.py','fx1271_measure.py','fx1271_fast.cpp','fx1271_fastcheck.py','fx1271_controls.py','fx1271_sources.py','fx1271_aliascheck.py','fx1271_driver.py')])
    dump('PROTOCOL',plan);clock('stage2_frozen')

def batch(law,lang,phase,start,count):
    ex=Experiment();rows=[];t=time.monotonic()
    for index in range(start,start+count):rows.append(ex.packet(law,lang,index,phase,index==start))
    write(G/f'controls_{phase}_{law}_{lang}_{start}.json',dict(rows=rows,seconds=time.monotonic()-t,code=pin(ROOT/'scripts/fx1271_controls.py')))

def collect(phase,law,lang):
    rr=[];seconds=0
    for p in G.glob(f'controls_{phase}_{law}_{lang}_*.json'):
        x=read(p);rr.extend(x['rows']);seconds+=x['seconds']
    rr.sort(key=lambda q:q['index']);assert [q['index'] for q in rr]==list(range(len(rr)))
    return rr,seconds

def upper(vals,x):return (1+sum(v>=x for v in vals))/(len(vals)+1)
def central(vals):
    vals=sorted(vals);return [vals[int(.025*(len(vals)-1))],vals[math.ceil(.975*(len(vals)-1))]]

def pilot():
    clock('stage2_pilot_evaluate_before');out=[];rates=[]
    for lang in LANGS:
        rr,t=collect('reference','C0nd',lang);assert len(rr)==2048;vals=[r['fixed_per_nonzero_run'] for r in rr];rates.append(t/len(rr))
        for law in ('W8','L1249'):
            stand,t=collect('standin',law,lang);assert len(stand)==10;rates.append(t/len(stand))
            pp=[dict(index=r['index'],value=r['fixed_per_nonzero_run'],p=upper(vals,r['fixed_per_nonzero_run'])) for r in stand]
            out.append(dict(language=lang,law=law,reference_central95=central(vals),heldout=pp,successes=sum(p['p']<.0017 for p in pp)))
    passed=all(q['successes']>=6 for q in out if q['law']=='W8')
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();rate=max(rates);n=4096 if elapsed+rate*40960+600<8950 else 2048
    dump('PILOT',dict(passed=passed,packets=4136,rows=out,slowest_measured_seconds_per_packet=rate,main_n_frozen=n if passed else None))
    if not passed:dump('MAIN',dict(status='STOPPED_UNPOWERED',packets=0,rejected=[],p=None,width_ceiling=None))
    else:dump('MAIN_BUDGET',dict(per_law_per_language=n,remaining_seconds=9000-elapsed,rate=rate,expected_main_seconds=rate*2*len(LAWS)*n,reason='Full4096 allowed by measured rate' if n==4096 else 'Fallback2048 needed by measured-rate cap'))
    clock('stage2_complete',pilot_passed=passed,main_n=n if passed else None)

def main_summary():
    clock('stage3_evaluate_before');n=read(R/'MAIN_BUDGET.json')['per_law_per_language'];branches=read(R/'BRANCHES.json')['rows'];raw=next(x for x in branches if x['tag']=='S3' and x['variant']=='raw')['ranges']['fixed_per_nonzero_run'];eyevals={'selected':16/33,'S3_min':raw['min'],'S3_max':raw['max']};rows=[]
    for law,lang in itertools.product(LAWS,LANGS):
        rr,t=collect('main',law,lang);assert len(rr)==n;vals=[r['fixed_per_nonzero_run'] for r in rr]
        for scope,x in eyevals.items():
            p=upper(vals,x);rows.append(dict(law=law,language=lang,eye_scope=scope,eye=x,central95=central(vals),raw_p=p,corrected_p=min(1,6*p),upper_tail_count=sum(v>=x for v in vals),N=n,rejection_eligible=law in ['C0nd','W16','W12'] and scope=='selected'))
    rejected=[law for law in ('C0nd','W16','W12') if all(next(r for r in rows if r['law']==law and r['language']==lang and r['eye_scope']=='selected')['corrected_p']<.01 for lang in LANGS)]
    dump('MAIN',dict(status='MEASURED',packets=n*10,rows=rows,rejected=rejected,widest_tested_not_rejected=next((law for law in LAWS if law not in rejected),None),minimum_corrected_p=6/(n+1),width_ceiling='no ceiling; fixed-point lean only' if not rejected else 'See tested-law placements; rejection under priors is not a hard width bound.'))
    clock('stage3_complete',packets=n*10,rejected=rejected)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['freeze','batch','pilot','main_summary']);ap.add_argument('--law');ap.add_argument('--lang');ap.add_argument('--phase');ap.add_argument('--start',type=int);ap.add_argument('--count',type=int);a=ap.parse_args()
    if a.mode=='batch':batch(a.law,a.lang,a.phase,a.start,a.count)
    else:globals()[a.mode]()
