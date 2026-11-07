"""Fresh owned-directory reconstruction of synthetic plants; no Eye import/fit."""
from tc1154_source import *
import argparse,shutil,urllib.request,unicodedata

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--destination',required=True);args=parser.parse_args()
    dest=(ROOT/args.destination).resolve();assert dest.is_relative_to(G) and dest!=G and not dest.exists()
    (dest/'books').mkdir(parents=True);(dest/'inputs').mkdir();(dest/'answers').mkdir()
    res=read(R/'RESERVATIONS1154.json');freeze=read(R/'DECODER_FREEZE1154.json')
    cases=[('development0',1154001000,res['roles']['train'][0])]+[(f'pilot{i}',seed,res['roles']['pilot'][i]) for i,seed in enumerate(freeze['pilot_seeds'])]
    if read(R/'OWNER_GATE1154.json')['status'] in ('PASS','FAIL'):
        cases += [(f'gate{i}',seed,res['roles']['gate'][i]) for i,seed in enumerate(freeze['gate_seeds'])]
    for bid in sorted({b for _,_,b in cases}):
        meta=next(b for b in res['books'] if b['book']==bid);p=G/f'books/A27_{bid}.txt';target=dest/f'books/A27_{bid}.txt'
        if p.exists():shutil.copyfile(p,target)
        else:
            raw=urllib.request.urlopen(meta['url'],timeout=25).read();assert hashlib.sha256(raw).hexdigest()==meta['raw_sha256']
            text=raw.decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',text);hi=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert lo and hi
            body=unicodedata.normalize('NFC',text[lo.end():hi.start()].lower());target.write_text(''.join(c for c in body if c in ABC))
        assert pin(target)['sha256']==meta['normalized_sha256']
    ns=dict(globals(),G=dest,CACHE={},ALPH={'A27':ABC},validate_framing=framing)
    defs('scripts/n1x995_source.py',['packet','provenance'],ns);rows=[]
    for name,seed,bid in cases:
        src=ns['packet']('A27',bid,seed,conditioned=False);assert ns['provenance'](src)==1027
        key=uniform_key(seed+10000);ct=encode(src['plaintext'],pulls(key['T']),key['q']);assert physical(src['plaintext'],key['T'],key['q'])==ct
        answer=dict(source=src,key=key);ip=dest/f'inputs/{name}.json';ap=dest/f'answers/{name}.json'
        write(ip,dict(ciphertext=ct));write(ap,answer)
        # Compare only the task's synthetic packets after reconstruction. No
        # original or cached Eye packet, historical answer or private fixture.
        assert read(ip)==read(G/f'inputs/{name}.json');assert read(ap)==read(G/f'answers/{name}.json')
        rows.append(dict(name=name,seed=seed,book=bid,input=pin(ip),answer=pin(ap),characters=1027))
    receipt=dict(status='PASS',destination=str(dest.relative_to(ROOT)),packets=rows,characters=1027*len(rows),original_or_cached_Eye_reads=0,solver_calls=0,extra_gate_credit=0)
    write(dest/'RECONSTRUCTION.json',receipt);write(R/'REPRODUCE_FRESH1154.json',receipt)

if __name__=='__main__':main()
