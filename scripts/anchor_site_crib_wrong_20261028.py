"""Prepare independent public natural-text wrong cribs with the exact opening tree."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import json,random,sys,hashlib,subprocess,time
from anchor_site_crib_run_20261028 import ROOT,OUT,GEN,clock,pin,ENV
from anomaly_scan_20261025 import normalize,natural_tree,source_packet,LENGTHS,PREFIX,lcp
OPEN=[24,24,24,5,9,5,20,20,20]

def prepare():
    clock('Before heldout natural-source wrong-crib preparation')
    sources={}
    for lang,rel in [('en','data/reference_texts/kalevala_english_pg5186.txt'),('fi','data/reference_texts/kalevala_finnish_pg7000.txt')]:
        raw=(ROOT/rel).read_text(encoding='utf8');a='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang=='fi' else '')+' '
        # Exclude public-domain file wrappers; retain natural book contents.
        if '*** START OF' in raw:raw=raw[raw.index('\n',raw.index('*** START OF'))+1:]
        if '*** END OF' in raw:raw=raw[:raw.index('*** END OF')]
        text=normalize(raw,a);tree,counts=natural_tree(text)
        if not tree['candidates']:raise RuntimeError(f'No complete natural opening tree in {rel}')
        c=dict(text=text,alphabet=a,tree=tree);sources[lang]=c
        with (GEN/f'wrong_corpus_{lang}.json').open('x') as f:json.dump(c,f,separators=(',',':'))
        print(json.dumps(dict(language=lang,**counts)),flush=True)
    rows=[]
    for i in range(8):
        lang='fi' if i%2 else 'en';c=sources[lang];rng=random.Random(281703+700000+i*71)
        p=source_packet(c['text'],c['alphabet'],c['tree'],rng)
        true_input=json.loads((GEN/'inputs'/f'fresh_{i}_opening.json').read_text())
        assert p['plaintext']!=true_input['known']
        for level in ['opening','32','64','96']:
            known=[row[:OPEN[j] if level=='opening' else int(level)] for j,row in enumerate(p['plaintext'])]
            assert known!=json.loads((GEN/'inputs'/f'fresh_{i}_{level}.json').read_text())['known']
            q=dict(A=len(c['alphabet']),alphabet=c['alphabet'],ciphertext=true_input['ciphertext'],known=known)
            name=f'wrong_{i}_{level}'
            with (GEN/'inputs'/f'{name}.json').open('x') as f:json.dump(q,f,separators=(',',':'))
            with (GEN/'inputs'/f'{name}.txt').open('x') as f:
                f.write(f"{q['A']} 9\n")
                for pp,cc in zip(q['known'],q['ciphertext']):f.write(f"{len(cc)} {len(pp)}\n"+' '.join(map(str,pp))+'\n'+' '.join(map(str,cc))+'\n')
            rows.append(dict(name=name,id=i,language=lang,level=level,source_positions=p['positions'],input=pin(GEN/'inputs'/f'{name}.json')))
    with (OUT/'WRONG_INPUTS.json').open('x') as f:json.dump(dict(rows=rows,sources=[pin(ROOT/p) for p in ['data/reference_texts/kalevala_english_pg5186.txt','data/reference_texts/kalevala_finnish_pg7000.txt']],scope='Exact natural windows, tree matched; distinct public books from source plants; no character substitutions; seeded conditional sample, not all plausible guesses',clock=clock('Wrong-crib preparation checkpoint')),f,indent=2)

if __name__=='__main__':prepare()
