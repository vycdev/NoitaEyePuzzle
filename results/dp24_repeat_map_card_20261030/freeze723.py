from common723 import *
import collections
def allocation(n,base,stage,all_null=False):
    out=[]
    for i in range(n//2):
        for li,lang in enumerate(('en','fi')):
            nb=3 if li==0 else 6;r=(i//4)%nb+(0 if li==0 else 3)
            t=base+18*i+((r-base)%9)+9*li
            rot=(r+1)%3 if r<3 else 3+(r-3+1)%6
            out.append(dict(block=2*i+li,trial=t,source_trial=t-r+rot,language=lang,replica=i%4,stage=stage,source_book_index=rot,null=all_null))
    assert len({x['trial'] for x in out})==n
    if not all_null:
        for lang in ('en','fi'):
            cells=collections.defaultdict(list)
            for x in out:
                if x['language']==lang:cells[x['source_book_index'],x['replica']].append(x)
            quotas={k:len(v)//4 for k,v in cells.items()};remain=n//8-sum(quotas.values())
            for k in sorted(cells,key=lambda k:(-(len(cells[k])%4),k))[:remain]:quotas[k]+=1
            for k,v in cells.items():
                v.sort(key=lambda x:hashlib.sha256(canonical([723000000,'null_support',x['trial']]).encode()).hexdigest())
                for x in v[:quotas[k]]:x['null']=True
    return out
def audits(a):
    pool=[x for x in a if x['null']];selected=[]
    # Two in each language-specific prototype; book coverage is decided solely
    # from allocation metadata and never from generated outcomes.
    for lang in ('en','fi'):
        used=set()
        for rep in range(4):
            v=[x for x in pool if x['language']==lang and x['replica']==rep]
            for _ in range(2):
                q=min((x for x in v if x['block'] not in selected),key=lambda x:(x['source_book_index'] in used,x['block']))
                selected.append(q['block']);used.add(q['source_book_index'])
    assert len(set(selected))==16
    assert {x['source_book_index'] for x in pool if x['block'] in selected}==set(range(9))
    regen=[]
    for lang in ('en','fi'):
        for rep in range(4):regen.append(next(x['block'] for x in pool if x['language']==lang and x['replica']==rep and x['block'] not in selected))
    return selected,regen
def run():
    clock('freeze_before')
    a=allocation(4096,723200000,'main');p=allocation(32,723100000,'pilot',True)
    audit,regen=audits(a);assert sum(x['null'] for x in a)==1024
    assert not {x['trial'] for x in a}&{x['trial'] for x in p}
    save(D/'ALLOCATION.json',a);save(D/'PILOT_ALLOCATION.json',p)
    save(D/'AUDIT_IDS.json',dict(slow_16=audit,regenerate_8=regen,disjoint=True,selection='metadata only, two per language/prototype covering all nine books; seed rebuild one per language/prototype, disjoint'))
    protocol=dict(step=723,start_utc=START.isoformat(),hard_awake_seconds=CAP,reserve_seconds=RESERVE,namespace=723000000,synthetic_only=True,worker_processes=1,numerical_threads=1,
      row_order=ORDER,main_blocks=4096,language_blocks=dict(en=2048,fi=2048),null_common_blocks=1024,prototypes='all eight byte-preserved 662 DP24 prototypes; replica=language-local ordinal mod4',
      book_allocation='full book/prototype crossing, quotas differ by at most1 within language; same one-position book rotation as662',
      null_selection='512/language; per book/prototype proportional quotas, largest remainder then SHA256([723000000,null_support,trial]) ascending; no outcomes',
      source='exact 662 TB3/A+BE3 nine-book factory; source edit namespace723000000; fresh trial and label draws; core/K0 retain frozen legal seed laws with fresh trials',
      reset='shared identity per voice, same prototype and output lookup across all9 bodies; K0 own independent legal key on actual common plaintext',
      R_J_M='R=sum sizes of nontrivial passage-position components; J=number of those components; M=R-J. Exclude self, opening, repeated-label and singleton joins.',T=load(D/'TARGET_RECOUNT.json')['point'],
      J5='passages>=18,extras>=13,known closures>=69,noncommuting>=119,triangle support>=25,zero conflicts',
      C5='J5 and no doubles and45<=S2<=95 and positive opportunity denominators and144*early_hits<=6*early_opportunities and144*next_hits>=8*next_opportunities; offset report-only',
      Q='R>=363 and J>=111 and M>=252',E='Q and C5',late_intersection='E and E8<=227/1000 (report separately)',
      H_order=H_ORDER,H_spec='exact644 masks, constants, missing/infinity and nearest-rank/LOO outside-count depth; exposed conditional placement, no transferred verdicts or weights',
      H_instrument='own recomputation from named completed632/644 receipts; must reproduce90/18 and5/11/0/63 before main; otherwise H_INSTRUMENT_FAILED',
      sensitivity='2000 planned4096 paired allocations each at(.01,.001,0) and(.0055,.0055,0); actual one-sided exact discordance consumer p<.01; detection lower exact95%>.80 required; only specified surrogate contrast',
      bootstrap='2000 whole-source-block resamples independently within fixed language/book/prototype cells, carrying all roles; pointwise intervals; eight single-language-prototype deletions; no subset search',
      runtime_gate='excluded32 block all-role complete pipeline; twice remaining measured forecast plus1500 reserve must fit, including all8192 original physical checks,2048 null checks,64 slow audits,32seed objects,2000 resamples and delivery; no shrink',
      failures='retain failed sources, capped nulls, undefined and missing rows without replacement; completion bounds at allocated denominators',
      repairs='one fix-and-rerun per harness bug; retain failed attempts; no late checks backdated',
      validation='all8192 successful originals physical encode/decode; all generated null constraints;16preselected distinct balanced main blocks4roles slow discovery/floors/H;8disjoint blocks4roles genuine seed regeneration; separate report/bootstrap/depth reconstruction',
      no_weights=True,no_verdict_transfer=True,readable_unknown_text=False)
    save(D/'PROTOCOL_723.json',protocol)
    save(D/'FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[pin(D/n) for n in ('AUTHENTICATION.json','PROTOCOL_723.json','ALLOCATION.json','PILOT_ALLOCATION.json','AUDIT_IDS.json')]))
    clock('freeze_checkpoint')
if __name__=='__main__':run()
