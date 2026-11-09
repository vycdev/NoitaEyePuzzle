"""Lane1 ledger/map duty; committed pending rows only, no running-task payloads."""
from tk1234_common import *
def update(phase='progress'):
    clock('ledger_'+phase);ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();fold=[]
    for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev,'notes/pending'],text=True).splitlines():
        if p.endswith('_IDEAS_ROWS.md') and (ROOT/p).exists():
            raw=subprocess.check_output(['git','show',rev+':'+p]);s+='\n\n<!-- FOLDED1234 '+p+' '+sha(raw)+' -->\n'+raw.decode();(ROOT/p).unlink();fold.append(p)
    dump('LEDGER_FOLD_'+phase+'_1234',dict(utc=utc(),revision=rev,paths=fold))
    completed=[read(p) for p in R.glob('OPEN_PANEL_*_1234.json')]
    harder=[read(p) for p in R.glob('PANEL_*.json') if p.name!='PANEL_native2_1a.json']
    selected=sum(d.get('solved',0) for d in completed+harder)
    third='The harder key searches and every partial-text level still produced no complete key.' if not selected else f'Later practice searches produced {selected} complete key solutions across the recorded comparisons, while the frozen partial-text levels all remained unsolved.'
    summary='We built a faster card-action check and verified it on one thousand small examples.\nWith the practice text and letter actions supplied, all four full-size naming tests were solved.\n'+third+'\nWe kept the fresh recovery books unused and did not decode the real messages.\nNo readable Eye text appeared, and unfinished searches remain open questions.'
    s=re.sub(r'<!-- BEGIN_DAILY_STEP1234 -->.*?<!-- END_DAILY_STEP1234 -->','<!-- BEGIN_DAILY_STEP1234 -->\n## Daily summary — November 9, 2026, step 1234\n\n'+summary+'\n<!-- END_DAILY_STEP1234 -->',s,flags=re.S)
    block='''<!-- BEGIN_TCKEY_ROWS1234 -->
### TCKEY — step 1234

|Tier 1 idea|Test and result|Scope|
|---|---|---|
|TC2 lazy row supports|Exact bitset triangle/disjoint-edge projection; 1,000/1,000 independent finite support comparisons and 30/30 native complete small-model key sets.|No 5.6-million-action list. Legal even radius two, all 83 cards, A27, reset/emission order, and no doubles remain exact.|
|Known-plaintext key solver|Text and actions supplied: 4/4 exact full-size naming/re-encryption in 0.234–0.310 seconds. Unknown-action and hidden-text panels cap.|This control supplies more information than the 1231 actions-only component. It neither regrades that result nor passes an owner gate.|
|Route, chart, and action-parameter comparisons|30/30 complete small-model key sets per recorded exact encoding; fresh 600-second full-size comparison panels are in the report.|Correctness controls receive no recovery credit. Brief worker-limit exceptions and the later exclusive dispatcher are documented.|
|TC/K0 partial-text and decoding gate|All six frozen rungs recover 0/4 at 90 seconds per call; L* is not established. '''+phase+''' checkpoint: see [report](TCKEY_20261109.md).|CAPPED is UNKNOWN. No owner gate, Eye fit, or menu call. The longer-job draft remains unsubmitted.|
<!-- END_TCKEY_ROWS1234 -->'''
    if '<!-- BEGIN_TCKEY_ROWS1234 -->' in s:s=re.sub(r'<!-- BEGIN_TCKEY_ROWS1234 -->.*?<!-- END_TCKEY_ROWS1234 -->',block,s,flags=re.S)
    else:s+='\n\n'+block+'\n'
    ledger.write_text(s)
    d=read(ROOT/'data/research-map.json');nodes=d['nodes'];by={n['id']:n for n in nodes};host='continuing-atlas-hosts-s3-1230'
    node=dict(id=host,parent='stateful',title='Rested 1216 atlas-host line: 34 continuing hosts under S3 / 1230',description='Scoped continuing-host closure; the retired atlas-host line stays rested.',kind='test',status='excluded',entryCondition='The 34 exact continuing hosts, all 16 orientations, common 83-card naming, and literal S3 plaintext-equality premise.',rule='S3-constrained continuing transports for SWAP_REGISTER83, TROPICAL_GUARD83, SADDLE_REFRACTION83, and SPIRAL_REFRACTORY83; 34 finite variants.',observed='All 34 Eye/eight-parent roots reject; 4,896 independent orientation certificates. SWAP T1 R_S3 UNSAT. Seven gated variants close by exact root implication. Spiral release lower bound is at least five; every Saddle full-host release minimum is infinite by the retained-prefix theorem.',limits='Copied plaintext remains a hypothesis. No Eye-versus-parent contrast or broader TC/stateful-family exclusion. Earlier capped 1226 R without S3 remains UNKNOWN. Necessary-closure bounds are not full encoder minima.',next='Rest the 1216 atlas-host line. Develop the TC/K0 key solver on synthetic practice puzzles.',revisitWhen='Only new owner direction for a distinct concrete law or a complete legal witness contradicting a stated finite-host certificate.',evidence=[dict(label='S3CONT 1230 scope and certificates',path='notes/S3CONT_20261109.md')])
    if host in by:by[host].update(node)
    else:nodes.append(node)
    for n in nodes:
        if '1216' in n.get('rule',''):
            n['next']='Rest the 1216 atlas-host line; see the 1230 scoped closure. Continue synthetic TC/K0 key-solver work.'
            if not any(e['path']=='notes/S3CONT_20261109.md' for e in n.get('evidence',[])):n.setdefault('evidence',[]).append(dict(label='1230 host-line closeout',path='notes/S3CONT_20261109.md'))
    n=by['coreskel3-1225-s3'];n['next']='Improve full-size TC2 unknown-action recovery on fresh synthetic plants; capped solver calls are not cipher exclusions.'
    if not any(e['path']=='notes/TCKEY_20261109.md' for e in n['evidence']):n['evidence'].append(dict(label='TCKEY1234synthetic key solver and ladder',path='notes/TCKEY_20261109.md'))
    write(ROOT/'data/research-map.json',d)
    subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
if __name__=='__main__':update(sys.argv[1] if len(sys.argv)>1 else 'progress')
