"""Regenerate pinned synthetic packets in a new owned directory; no Eye access."""
from tc2_1165_source import *
import argparse,urllib.request,unicodedata,shutil

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--destination',type=Path,required=True);args=ap.parse_args();dest=args.destination.resolve();assert dest.is_relative_to(G) and not dest.exists();(dest/'books').mkdir(parents=True)
    res=read(R/'RESERVATIONS1165.json');manifest=read(R/'GENERATED_MANIFEST1165.json') if (R/'GENERATED_MANIFEST1165.json').exists() else None
    expected={p['path']:p['sha256'] for p in manifest['entries']} if manifest else {}
    books={b['book']:b for b in res['books']};checks=[];kinds=['pilot0','pilot1']
    if (R/'REPLAY1165.json').exists():kinds=[x['kind'] for x in read(R/'REPLAY1165.json')['plant_checks']]
    for kind in kinds:
        phase='pilot' if kind.startswith('pilot') else 'gate';i=int(kind[-1]);seed=res['pilot_seeds' if phase=='pilot' else 'gate_seeds'][i];bid=res['roles'][phase][i];book=books[bid];old=G/f'books/pg{bid}.txt';raw=old.read_bytes() if old.exists() else urllib.request.urlopen(book['url'],timeout=30).read();assert hashlib.sha256(raw).hexdigest()==book['raw_sha256'],'PINNED_PUBLIC_BYTES_DRIFT'
        text=raw.decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',text);hi=re.search(r'\*\*\* END OF .*?\*\*\*',text);norm=''.join(c for c in unicodedata.normalize('NFC',text[lo.end():hi.start()].lower()) if c in ABC);assert hashlib.sha256(norm.encode()).hexdigest()==book['normalized_sha256']
        (dest/f'books/pg{bid}.txt').write_bytes(raw);(dest/f'books/A27_{bid}.txt').write_text(norm)
        ns=dict(globals(),G=dest,CACHE={},ALPH={'A27':ABC},validate_framing=framing);defs('scripts/n1x995_source.py',['packet','provenance'],ns);src=ns['packet']('A27',bid,seed,conditioned=False);assert ns['provenance'](src)==1027
        key=uniform_key(seed+10000);ct=physical(src['plaintext'],key['T'],key['q']);p=dest/f'{kind}.json';write(p,dict(ciphertext=ct));original=str((G/f'inputs/{kind}.json').relative_to(ROOT));want=expected.get(original) or pin(G/f'inputs/{kind}.json')['sha256'];assert pin(p)['sha256']==want
        write(dest/f'{kind}_answer.json',dict(key=key,source=src,naming='FREE'));checks.append(dict(kind=kind,seed=seed,book=bid,ciphertext_sha256=want,passed=True))
    write(dest/'REPRODUCE1165.json',dict(status='PASS',checks=checks,characters=len(checks)*1027,original_Eye_reads=0,solver_calls=0,scope='Synthetic inputs only; no new recovery or gate credit. Pinned public bytes must match; source drift stops rather than silently changing inputs.'))
    print(json.dumps(dict(status='PASS',packets=len(checks),characters=len(checks)*1027,destination=str(dest))),flush=True)
if __name__=='__main__':main()
