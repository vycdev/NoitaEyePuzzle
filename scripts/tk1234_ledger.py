"""Lane1 ledger/map duty; committed pending rows only, no running-task payloads."""
from tk1234_common import *
def update(phase='progress'):
    clock('ledger_'+phase);ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();fold=[]
    for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev,'notes/pending'],text=True).splitlines():
        if p.endswith('_IDEAS_ROWS.md') and (ROOT/p).exists():
            raw=subprocess.check_output(['git','show',rev+':'+p]);s+='\n\n<!-- FOLDED1234 '+p+' '+sha(raw)+' -->\n'+raw.decode();(ROOT/p).unlink();fold.append(p)
    dump('LEDGER_FOLD_'+phase+'_1234',dict(utc=utc(),revision=rev,paths=fold))
    completed=[read(p) for p in R.glob('OPEN_PANEL_*_1234.json')];selected=sum(d['solved'] for d in completed)
    third='The harder key searches and every partial-text level still produced no complete key.' if not selected else f'Later practice searches produced {selected} complete key solutions across the recorded comparisons.'
    summary='We built a faster card-action check and verified it on one thousand small examples.\nWith the practice text and letter actions supplied, all four full-size naming tests were solved.\n'+third+'\nWe kept the fresh recovery books unused and did not decode the real messages.\nNo readable Eye text appeared, and unfinished searches remain open questions.'
    s=re.sub(r'<!-- BEGIN_DAILY_STEP1234 -->.*?<!-- END_DAILY_STEP1234 -->','<!-- BEGIN_DAILY_STEP1234 -->\n## Daily summary — November 9, 2026, step 1234\n\n'+summary+'\n<!-- END_DAILY_STEP1234 -->',s,flags=re.S)
    block='''<!-- BEGIN_TCKEY_ROWS1234 -->
### TCKEY — step1234

|Tier1 idea|Test and result|Scope|
|---|---|---|
|TC2 lazy row supports|Exact bitset triangle/disjoint-edge projection,1000/1000independent finite support oracles;30/30native complete-key-set controls.|No5.6million-action domain lists. Legal even radius2,83cards,A27,reset/emission/no-double unchanged.|
|Known-plaintext key solver|Text+actions supplied4/4full-size exact naming/re-encryption in.234–.310seconds. Hidden-action and hidden-text development pilots cap.|The text+action control is stronger information than the1231actions-only component; it does not regrade that result or pass an owner gate.|
|Integer route and glyph-chart comparison|30/30complete reduced key sets per CP-SAT route and supplied-action chart encoding.|One numerical worker per call; no Eye input, no recovery credit from correctness controls.|
|TC/K0 partial-text and decoding gate|'''+phase+''' checkpoint; see [report](TCKEY_20261109.md) and compact receipts.|CAPPED is UNKNOWN. No Eye fit unless fresh owner gate passes.|
<!-- END_TCKEY_ROWS1234 -->'''
    if '<!-- BEGIN_TCKEY_ROWS1234 -->' in s:s=re.sub(r'<!-- BEGIN_TCKEY_ROWS1234 -->.*?<!-- END_TCKEY_ROWS1234 -->',block,s,flags=re.S)
    else:s+='\n\n'+block+'\n'
    ledger.write_text(s)
    d=read(ROOT/'data/research-map.json');nodes=d['nodes'];by={n['id']:n for n in nodes};host='continuing-atlas-hosts-s3-1230'
    node=dict(id=host,parent='stateful',title='Rested1216atlas-host line:34continuing hosts underS3 /1230',description='Scoped continuing-host closure; no reopening of the retired atlas-host line.',kind='test',status='excluded',entryCondition='The34exact continuing hosts, all16orientations, common83-card naming and literalS3plaintext-equality premise.',rule='S3-constrained continuing transports for SWAP_REGISTER83,TROPICAL_GUARD83,SADDLE_REFRACTION83,SPIRAL_REFRACTORY83;34finite variants.',observed='All34Eye/eight-parent roots reject;4896independent orientation certificates. SWAP T1 R_S3 UNSAT. Seven gated variants close by exact root implication. Spiral release lower>=5; every Saddle full-host release minimum infinite by the retained prefix theorem.',limits='Copied plaintext remains a hypothesis. No Eye-versus-parent contrast or broader TC/stateful-family exclusion. Earlier capped1226RwithoutS3 remainsUNKNOWN. Unequal necessary-closure bounds are not full encoder minima.',next='Rest the1216atlas-host line. Develop the TC/K0 key solver on synthetic practice puzzles.',revisitWhen='Only new owner direction for a distinct concrete law or a complete legal witness contradicting a stated finite-host certificate.',evidence=[dict(label='S3CONT1230scope and certificates',path='notes/S3CONT_20261109.md')])
    if host in by:by[host].update(node)
    else:nodes.append(node)
    for n in nodes:
        if '1216' in n.get('rule',''):
            n['next']='Rest the1216atlas-host line; see the1230scoped closure. Continue synthetic TC/K0 key-solver work.'
            if not any(e['path']=='notes/S3CONT_20261109.md' for e in n.get('evidence',[])):n.setdefault('evidence',[]).append(dict(label='1230host-line closeout',path='notes/S3CONT_20261109.md'))
    n=by['coreskel3-1225-s3'];n['next']='Improve full-size TC2 unknown-action recovery on fresh synthetic plants; capped solver calls are not cipher exclusions.'
    if not any(e['path']=='notes/TCKEY_20261109.md' for e in n['evidence']):n['evidence'].append(dict(label='TCKEY1234synthetic key solver and ladder',path='notes/TCKEY_20261109.md'))
    write(ROOT/'data/research-map.json',d)
    subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
if __name__=='__main__':update(sys.argv[1] if len(sys.argv)>1 else 'progress')
