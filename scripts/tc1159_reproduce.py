"""Reconstruct step1159 synthetic puzzle packets without solver or Eye access."""
from tc1159_source import *
import argparse,shutil,urllib.request,unicodedata

def digest_object(obj):
    raw=(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--destination',required=True,type=Path);args=ap.parse_args()
    dest=args.destination.resolve();assert dest.is_relative_to(G) and not dest.exists();dest.mkdir(parents=True)
    for name in ('books','inputs','outputs'): (dest/name).mkdir()
    f=read(R/'DECODER_FREEZE1159.json');res=read(R/'RESERVATIONS1159.json');lad=read(R/'LADDER1159.json');saved=read(R/'REPLAY1159.json')
    for p in f['implementation']:assert pin(ROOT/p['path'])==p
    for b in res['books']:
        bid=b['book'];rawpath=G/f'books/pg{bid}.txt'
        raw=rawpath.read_bytes() if rawpath.exists() else urllib.request.urlopen(b['url'],timeout=30).read()
        assert hashlib.sha256(raw).hexdigest()==b['raw_sha256'],('PUBLIC_BOOK_VERSION_CHANGED',bid)
        text=raw.decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',text);hi=re.search(r'\*\*\* END OF .*?\*\*\*',text)
        body=unicodedata.normalize('NFC',text[lo.end():hi.start()].lower());norm=''.join(c for c in body if c in ABC)
        assert hashlib.sha256(norm.encode()).hexdigest()==b['normalized_sha256']
        (dest/f'books/pg{bid}.txt').write_bytes(raw);(dest/f'books/A27_{bid}.txt').write_text(norm)
    checked=[];keys_by_case=collections.defaultdict(list)
    for k in saved['reduced_witness_capsule']:keys_by_case[k['case']].append(k['key'])
    controls=read(R/'CONTROLS_E1_1159.json')
    for row in controls['packets']:
        i=row['case'];rr=row['attempts'][-1];n=rr['n'];a=2;key=uniform_key(1154000100+i,n,a);pt=[[0]*n,[1]+[0]*n,[0,1,1,0,1,0]*2]
        ct=physical(pt,key['T'],key['q'],n,a);crib=pt if rr['crib']=='full' else [x[:2] if rr['crib']=='two' else [] for x in pt]
        packet=dict(ciphertext=ct,crib=crib,n=n,a=a,cap=120,enumerate_all=True)
        assert digest_object(packet)=={k:rr['input'][k] for k in ('bytes','sha256')}
        for k in keys_by_case[i]:assert legal(k['T'],n,a) and ct==physical(k['plaintext'],k['T'],k['q'],n,a)==encode(k['plaintext'],pulls(k['T'],n),k['q'],n,a)
        write(dest/f'inputs/control{i}.json',packet);checked.append(dict(kind='control',case=i,sha256=digest_object(packet)['sha256']))
    api=source_api();api['G']=dest;plants={};meta={};answers={}
    gate=read(R/'OWNER_GATE1159.json')
    roles=[('pilot',f['pilot_seeds'],res['roles']['pilot'],'FREE'),('structured',f['pilot_seeds'],res['roles']['pilot'],'BLOCK3')]
    if gate.get('rows'):roles.append(('gate',f['gate_seeds'],res['roles']['gate'],'FREE'))
    for prefix,seeds,books,naming in roles:
        for i,(seed,bid) in enumerate(zip(seeds,books)):
            kind=prefix+str(i);src=api['packet']('A27',bid,seed,conditioned=False);assert api['provenance'](src)==1027
            key=uniform_key(seed+10000)
            if naming=='BLOCK3':
                rng=random.Random(seed+20000);q=list(range(83))
                for lo in range(0,83,3):
                    block=q[lo:lo+3];rng.shuffle(block);q[lo:lo+3]=block
                key['q']=q
            ct=physical(src['plaintext'],key['T'],key['q']);assert legal(key['T']) and ct==encode(src['plaintext'],pulls(key['T']),key['q']);framing(ct)
            plants[kind]=ct;answers[kind]=dict(key=key,source=src,naming=naming);meta[kind]=dict(seed=seed,book=bid,pairs=src['pairs'],naming=naming)
            write(dest/f'inputs/{kind}.json',dict(ciphertext=ct))
    # The unchanged strict-null program is built in the new destination only.
    sources=[ROOT/'scripts/lfn981_null_kernel.cpp',ROOT/'scripts/lfn981_null_detect.cpp']
    subprocess.run(['clang++','-O2','-std=c++17','-shared','-fPIC',*map(str,sources),'-o',str(dest/'null995.dylib')],check=True,timeout=60)
    na=null_api();na['G']=dest;null_count=0
    for prefix,seeds,books,naming in roles:
        nullseeds=f['gate_null_seeds'] if prefix=='gate' else f['pilot_null_seeds']
        for i,seed in enumerate(nullseeds):
            parentkind=prefix+str(i);kind=prefix+'_null'+str(i);ct,cert=na['null904'](plants[parentkind],seed,meta[parentkind]['pairs']);assert ct is not None
            request=dict(parent=plants[parentkind],seed=seed,pairs=meta[parentkind]['pairs']);result=dict(status='PASS',ciphertext=ct,certificate=cert)
            # Original compact manifest authenticates ignored build files.
            manifest=read(R/'GENERATED_MANIFEST1159.json');by_path={x['path']:x for x in manifest['files']}
            original=str((G/f'outputs/{kind}_build.json').relative_to(ROOT));pinrow=by_path[original]
            assert digest_object(result)=={k:pinrow[k] for k in ('bytes','sha256')}
            write(dest/f'inputs/{kind}_request.json',request);write(dest/f'outputs/{kind}_build.json',result);plants[kind]=ct;null_count+=1
    # Recreate every attempted frozen ladder input, including its precise crib.
    rows=lad['rows']+([lad['structured']] if lad.get('structured') else [])
    if gate.get('rows'):rows.append(dict(rung=gate['rung'],plants=gate['rows'],nulls=gate['nulls']))
    rung_inputs=0
    for row in rows:
        rung=row['rung']
        for rec in row.get('plants',[])+row.get('nulls',[]):
            name=rec['name'];kind=name[len(rung['id'])+1:];parentkind=kind.replace('_null','');truth=answers[parentkind];pt=truth['source']['plaintext'];length=rung['length']
            packet=dict(ciphertext=plants[kind],crib=pt if length=='full' else [r[:min(length,OPEN[b]) if rung.get('opening') else length] for b,r in enumerate(pt)],cap=rung['cap'])
            if rung.get('fixed_naming'):packet['fixed_q']=truth['key']['q']
            if rung.get('naming_model'):packet['naming_model']=rung['naming_model']
            assert digest_object(packet)=={k:rec['input'][k] for k in ('bytes','sha256')},('INPUT_REPLAY_MISMATCH',name)
            write(dest/f'inputs/{name}.json',packet);rung_inputs+=1
    receipt=dict(status='PASS',books_verified=len(res['books']),source_key_packets=len(answers),source_characters=1027*len(answers),strict_synthetic_nulls=null_count,reduced_controls=len(checked),reduced_selected_keys=sum(map(len,keys_by_case.values())),frozen_ladder_inputs=rung_inputs,original_Eye_reads=0,cached_Eye_reads=0,solver_calls=0,outputs='Historical selected tiny keys are checked from the compact committed capsule. No new search or recovery credit.')
    write(dest/'REPRODUCTION1159.json',receipt);print(json.dumps(receipt),flush=True)

if __name__=='__main__':main()
