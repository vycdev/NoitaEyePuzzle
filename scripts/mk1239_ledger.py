"""Lane-one shared ledger, compact brief and map maintenance."""
from mk1239_common import *
def update(final=False):
    setup();clock('ledger');p=ROOT/'notes/IDEAS.md';s=p.read_text();head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();fold=[]
    for path in subprocess.check_output(['git','ls-tree','-r','--name-only',head,'notes/pending'],text=True).splitlines():
        if path.endswith('_IDEAS_ROWS.md') and (ROOT/path).exists():
            raw=subprocess.check_output(['git','show',head+':'+path]);s+='\n\n<!-- FOLDED1239 '+path+' '+hashlib.sha256(raw).hexdigest()+' -->\n'+raw.decode();(ROOT/path).unlink();fold.append(path)
    dump('LEDGER_FOLD1239'+('_FINAL' if final else ''),dict(utc=utc(),head=head,paths=fold))
    block='''<!-- BEGIN_SMALLKEY1239 -->
### MARATHON112 / SMALLKEY — step 1239

|Tier 1 hypothesis|Expected observation and test|Result and scope|
|---|---|---|
|Correct copied-window geometry, mapped from 1233|Compare actual S3 windows and entry comparisons, rather than old aligned spans.|NOTHING readable: all 18 windows are isomorphs and nonliteral; 17/18 entry comparisons differ, with literal (5,54)/(7,58). Three broad late Klein readings survive both roots on Eye and all eight parents; two neutral-template subfamilies die with parents. [1233 report](MARATHON111_20261109.md).|
|TC/K0 recovery power, mapped from 1234|A full-text key solver should recover fresh synthetic keys before another decoder campaign.|UNCLEAR for the broad puzzle rule: unknown actions recover 0/4 even with text supplied; supplying text and actions gives 4/4 naming solutions. Both decoder arms rest; no new TC/K0 run here. [1234 report](TCKEY_20261109.md).|
|Short paid namings on a corrected copy-making action host|Enumerate every key after synthetic admission and a fresh held-back recovery gate.|RUNNING: exact recipes, costs, controls and results in [MARATHON112](MARATHON112_20261110.md). No broad mechanism exclusion follows from an empty restricted key set.|
<!-- END_SMALLKEY1239 -->'''
    if '<!-- BEGIN_SMALLKEY1239 -->' in s:s=re.sub(r'<!-- BEGIN_SMALLKEY1239 -->.*?<!-- END_SMALLKEY1239 -->',block,s,flags=re.S)
    else:s+='\n\n'+block+'\n'
    summary='We checked disk use and collected the corrected copied-passage findings from the previous runs.\nThe earlier large-key decoder still needs more supplied information than an unknown-message search can use.\nThis run tests short, fully listed puzzle keys on a rule that can produce the copied patterns.\nFresh practice books and recovery checks come before any search of the real messages.\nNo readable Eye text has appeared so far.'
    tag='<!-- BEGIN_DAILY_STEP1239 -->\n## Daily summary — November 10, 2026, step 1239\n\n'+summary+'\n<!-- END_DAILY_STEP1239 -->'
    if '<!-- BEGIN_DAILY_STEP1239 -->' in s:s=re.sub(r'<!-- BEGIN_DAILY_STEP1239 -->.*?<!-- END_DAILY_STEP1239 -->',tag,s,flags=re.S)
    else:s=tag+'\n\n'+s
    p.write_text(s)
    d=read(ROOT/'data/research-map.json');nodes=d['nodes'];by={n['id']:n for n in nodes}
    for n in nodes:
        if 'TC/K0' in n.get('next','') or 'TC2 key solver' in n.get('next',''):
            n['next']='Rest the TC/K0 decoder line after the unpowered 1234 full-text test. Test short fully enumerable naming priors on corrected copy-making hosts.'
    key='smallkey-copy-host-1239';node=dict(id=key,parent='stateful',title='Short paid namings on corrected copied-action words / 1239',kind='test',status='open',description='Short-key decoding campaign with fresh synthetic recovery gates.',entryCondition='Correct actual eighteen S3 windows and entry geometry; fixed action law, fixed naming recipe, paid finite key domain.',rule='Right-composed involution actions from the corrected 1233 host, with fully enumerated global naming recipes.',observed='Disk audit, ledger correction and source reservations precede plants. See current report for admission and decoding counts.',limits='Restricted finite key sets only. No family exclusion or new cipher SIGNAL follows from empty key sets. No TC/K0 work.',next='Complete synthetic admission and fresh recovery gates before any exhaustive Eye search.',revisitWhen='A distinct explicitly specified short naming prior or credible readable plaintext.',evidence=[dict(label='MARATHON112 SMALLKEY',path='notes/MARATHON112_20261110.md'),dict(label='Corrected geometry and action hosts',path='notes/MARATHON111_20261109.md'),dict(label='Unpowered full-text TC/K0 recovery',path='notes/TCKEY_20261109.md')])
    if key in by:by[key].update(node)
    else:nodes.append(node)
    write(ROOT/'data/research-map.json',d)
    (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**No readable Eye text appeared.** MARATHON112 tests short, fully enumerable keys on a corrected copied-action host. Synthetic admission and fresh recovery gates precede real-message searches.\n\n[Current report](notes/MARATHON112_20261110.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)\n\nNEXT: Complete the short-key admission, gate and exhaustive decoding chain.\n')
    subprocess.run([PY,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
if __name__=='__main__':update()
