"""Rebuild only fresh synthetic1168 inputs in a new owned destination; no Eye read."""
from tp1168_source import *
import argparse,unicodedata,urllib.request,shutil

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--destination',required=True);parser.add_argument('--rebuild-null',action='store_true');args=parser.parse_args();dest=(ROOT/args.destination).resolve();assert dest.is_relative_to(G) and not dest.exists();dest.mkdir()
    for sub in ('books','inputs','answers','tmp','cache','outputs'):(dest/sub).mkdir()
    res=read(R/'RESERVATIONS1168.json');needed=set(res['roles']['pilot']);sealed={Path(p['path']).name:p['sha256'] for p in read(R/'PILOT_INPUT_SEAL1168.json')['inputs']}
    for item in read(R/'DECODER_FREEZE1168.json')['implementation']:assert pin(ROOT/item['path'])==item,'FROZEN_IMPLEMENTATION_DRIFT'
    for b in res['books']:
        if b['book'] not in needed:continue
        path=G/f'books/pg{b["book"]}.txt';raw=path.read_bytes() if path.exists() else urllib.request.urlopen(b['url'],timeout=30).read();assert hashlib.sha256(raw).hexdigest()==b['raw_sha256'],'PUBLIC_SOURCE_DRIFT'
        text=raw.decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',text);hi=re.search(r'\*\*\* END OF .*?\*\*\*',text);body=unicodedata.normalize('NFC',text[lo.end():hi.start()].lower());norm=''.join(c for c in body if c in ABC);assert hashlib.sha256(norm.encode()).hexdigest()==b['normalized_sha256'];(dest/f'books/A27_{b["book"]}.txt').write_text(norm);(dest/f'books/pg{b["book"]}.txt').write_bytes(raw)
    nullbuild=read(R/'NULL_BUILD1168.json')
    for item in nullbuild['source']:assert pin(ROOT/item['path'])==item,'FROZEN_NULL_SOURCE_DRIFT'
    if (G/'null995.dylib').exists() and not args.rebuild_null:
        assert pin(G/'null995.dylib')['sha256']==read(R/'DECODER_FREEZE1168.json')['null_binary']['sha256'];shutil.copyfile(G/'null995.dylib',dest/'null995.dylib')
    else:subprocess.run(['clang++','-O2','-std=c++17','-shared','-fPIC',*[str(ROOT/item['path']) for item in nullbuild['source']],'-o',str(dest/'null995.dylib')],check=True,timeout=90)
    import tp1168_source as source
    source.G=dest;rows=[]
    for i,seed in enumerate(res['pilot_seeds']):
        source.make_packet(seed,res['roles']['pilot'][i],'pilot'+str(i));ct=read(dest/f'inputs/pilot{i}.json')['ciphertext'];assert hashlib.sha256((dest/f'inputs/pilot{i}.json').read_bytes()).hexdigest()==sealed[f'pilot{i}.json'];meta=read(dest/f'inputs/pilot{i}_meta.json');null,cert=source.null_api()['null904'](ct,res['pilot_null_seeds'][i],meta['pairs']);write(dest/f'inputs/pilot_null{i}.json',dict(ciphertext=null));assert hashlib.sha256((dest/f'inputs/pilot_null{i}.json').read_bytes()).hexdigest()==sealed[f'pilot_null{i}.json'];rows.append(dict(seed=seed,characters=1027,status='PASS'))
    write(dest/'REPRODUCTION1168.json',dict(status='PASS',rows=rows,no_Eye_original_read=True));print(json.dumps(dict(status='PASS',destination=str(dest),plants=len(rows),characters=len(rows)*1027)))
if __name__=='__main__':main()
