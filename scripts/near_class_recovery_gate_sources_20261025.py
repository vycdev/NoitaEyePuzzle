"""Prepare a new Finnish source pool before its separate recovery freeze.

Three individually unsuitable books are preserved. Pooling supplies natural
opening forks; every eligible 700-character window stays inside one real book.
This helper generates no planted key, plaintext packet, or solver output.
"""
import sys
sys.dont_write_bytecode=True
import near_class_recovery_gate_20261025 as G

def prepare_pool():
    G.clock('Optional Finnish preflight: pool3 new books without boundary windows')
    assert not (G.OUT/'FREEZE_fi.json').exists()
    receipt=G.read(G.OUT/'SOURCE_fi.json');assert receipt['book']==36190 and receipt['complete_tree_roots']==0
    for p,q in [(G.OUT/'SOURCE_fi.json',G.OUT/'SOURCE_fi_36190_PREFLIGHT.json'),(G.GEN/'evaluator'/'corpus_fi.json',G.GEN/'evaluator'/'corpus_fi_36190_PREFLIGHT.json')]:
        assert p.resolve().is_relative_to(G.ROOT) and q.resolve().is_relative_to(G.ROOT) and not q.exists()
        p.rename(q)
    books=[13691,13920,36190];texts=[G.read(G.GEN/'evaluator'/f'corpus_fi_{b}_PREFLIGHT.json')['text'] for b in books];text=' '.join(texts);bounds=[];at=0
    for s in texts:bounds.append((at,at+len(s)));at+=len(s)+1
    tree,meta=G.natural_tree(text)
    def valid(p):return any(lo<=p and p+700<=hi for lo,hi in bounds)
    for width in [20,24]:
        name='at'+str(width);tree[name]={k:[p for p in ps if valid(p)] for k,ps in tree[name].items()};tree[name]={k:ps for k,ps in tree[name].items() if len({text[p+width] for p in ps})>=3}
    candidates=[]
    for c in tree['candidates']:
        if c['b20'] not in tree['at20']:continue
        z=dict(c,a24=[a for a in c['a24'] if a in tree['at24']],b9=[p for p in c['b9'] if valid(p)],b5=[p for p in c['b5'] if valid(p)])
        if z['a24'] and z['b9'] and len({text[p+5] for p in z['b5']})>=2:candidates.append(z)
    tree['candidates']=candidates;tree['starts']=[p for p in tree['starts'] if valid(p)];assert candidates
    G.put(G.GEN/'evaluator'/'corpus_fi.json',dict(alphabet=G.alpha('fi'),text=text,tree=tree,bounds=bounds))
    G.put(G.OUT/'SOURCE_fi.json',dict(language='fi',book=books,source_titles=['Lastuja I–III','Kevät ja takatalvi','Välskärin kertomuksia 1'],raw=[G.pin(G.GEN/'sources'/f'pg{b}.txt') for b in books],urls=[f'https://www.gutenberg.org/ebooks/{b}' for b in books],normalized_sha256=G.sha(text.encode()),normalized_characters=len(text),word_starts=len(tree['starts']),natural_24_triforks=len(tree['at24']),natural_20_triforks=len(tree['at20']),complete_tree_roots=len(candidates),created_utc=G.stamp(),builder=G.pin(G.ROOT/'scripts/near_class_recovery_gate_sources_20261025.py'),corpus_commitment=G.pin(G.GEN/'evaluator'/'corpus_fi.json'),selection='Each individual book had0 complete roots. Pool selected before Finnish case generation on geometric availability only; no cipher/output/language-score selection. Three-book source pool is a separate conditional prior, not an unconditional Finnish power claim.',boundary='Every source prefix and its700-character continuation is wholly inside one book; crossing windows removed before root selection. No manufactured fork.',independence='Different books from development English1400/Finnish11940 and earlier5186/45046. Exact-title/ID search of scripts/notes/README/AGENTS found no earlier use before these new source helpers. New source texts never given to solver or language training.'))
    G.put(G.OUT/'OWNERSHIP_ADDENDUM.json',dict(created_utc=G.stamp(),workers=1,subagents=0,ancillary_owned=['scripts/near_class_recovery_gate_audit_20261025.py','scripts/near_class_recovery_gate_sources_20261025.py'],preflight_receipts=[G.pin(G.OUT/f'SOURCE_fi_{b}_PREFLIGHT.json') for b in books],gate_case_generation=False,english_frozen_sources_unchanged=True))
    print('Finnish natural source pool prepared: '+str(len(candidates))+' complete roots',flush=True)

if __name__=='__main__':prepare_pool()
