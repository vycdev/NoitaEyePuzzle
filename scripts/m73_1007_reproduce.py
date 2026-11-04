"""Rebuild or replay exposed synthetic1007cases in a new owned directory.

Never reads, hashes, imports or searches the Eye packet. Existing scientific
receipts are not overwritten. --run-synthetic is an exposed replay, not a gate.
"""
import os,sys
os.environ['PYTHONDONTWRITEBYTECODE']='1';sys.dont_write_bytecode=True
from pathlib import Path
import m73_1007_common as C
ORIGINAL_R=C.R;ORIGINAL_G=C.G
run=ORIGINAL_G/('reproduction_'+C.datetime.datetime.now(C.datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
C.R=run;C.G=run/'generated';C.START=C.datetime.datetime.now(C.datetime.timezone.utc)
for p in [C.R,C.G,*[C.G/n for n in ['tmp','cache','books','inputs','outputs','answers']]]:p.mkdir(parents=True,exist_ok=True)
for n in ['TMPDIR','TMP','TEMP']:os.environ[n]=str(C.G/'tmp')
os.environ.update(XDG_CACHE_HOME=str(C.G/'cache'),CLANG_MODULE_CACHE_PATH=str(C.G/'cache/clang'))
from m73_1007_common import *
import urllib.request,unicodedata,struct,shutil
def prepare():
    records=read(ORIGINAL_R/'SCREEN_SOURCES1007.json')['rows']+[x for x in read(ORIGINAL_R/'GATE_SOURCES1007.json')['rows']if'rejected'not in x]
    copied=[]
    for row in records:
        bid=row['book'];want=row.get('normalized_sha256',row.get('sha256'));cached=ORIGINAL_G/'books'/f'A27_{bid}.txt';dest=G/'books'/cached.name
        if cached.exists():shutil.copyfile(cached,dest)
        else:
            url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
            request=urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle-local-hobby-research/1.0'})
            with urllib.request.urlopen(request,timeout=35)as response:raw=response.read()
            if'raw_sha256'in row:assert hashlib.sha256(raw).hexdigest()==row['raw_sha256'],'PUBLIC_SNAPSHOT_CHANGED'
            (G/'books'/f'pg{bid}.txt').write_bytes(raw);text=raw.decode('utf-8-sig')
            a=re.search(r'\*\*\* START OF .*?\*\*\*',text);z=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert a and z
            text=''.join(c for c in unicodedata.normalize('NFC',text[a.end():z.start()]).lower()if c in ALPH['A27']);dest.write_text(text)
        assert sha(dest)==want,(bid,'NORMALIZED_SOURCE_CHANGED');copied.append(dict(book=bid,sha256=sha(dest)))
    counts=[1]*19683;totals=[27]*729
    for bid in [4980,2917]:
        text=(G/'books'/f'A27_{bid}.txt').read_text();nums=[ALPH['A27'].index(c)for c in text]
        for a,b,c in zip(nums,nums[1:],nums[2:]):counts[(a*27+b)*27+c]+=10;totals[a*27+b]+=10
    table=[round(1e6*math.log(counts[i]/totals[i//27]))for i in range(19683)]
    (G/'language.bin').write_bytes(struct.pack('<19683i',*table));assert sha(G/'language.bin')==read(ORIGINAL_R/'LANGUAGE1007.json')['sha256']
    commands=[['clang++','-O3','-std=c++17','-dynamiclib','scripts/m73_1007_engine.cpp','-o',str(G/'engine.dylib')],['clang++','-O3','-std=c++17','-dynamiclib','scripts/m73_1007_r4.cpp','-o',str(G/'r4.dylib')],['clang++','-O3','-std=c++17','-dynamiclib','scripts/m73_1007_null_kernel.cpp','scripts/m73_1007_null_detect.cpp','-o',str(G/'null.dylib')]]
    for args in commands:subprocess.run(args,check=True,env=os.environ)
    write(R/'PREPARED.json',dict(label='PASS',books=copied,language_sha256=sha(G/'language.bin'),binaries={p.name:sha(p)for p in[G/'engine.dylib',G/'r4.dylib',G/'null.dylib']},eye_read_or_hash=False,run_directory=str(R)))
def synthetic():
    from m73_1007_extended import M,Native,V
    from m73_1007_prepare import packet
    from m73_1007_nulls import null904
    eng=Native();rows=[]
    for stage in ['pilot','r4_pilot','gate']:
        gen=read(ORIGINAL_R/f'{stage.upper()}_GENERATED1007.json');books=[4980,2917]if stage!='gate'else read(ORIGINAL_R/'GATE_SOURCES1007.json')['chosen']
        qs=gen['proposals'];n=4 if stage=='gate' else 2
        for j in qs:
            for i in range(n):
                if stage=='r4_pilot':base=1007240000;source=base+i;keyseed=base+1000+i;nullseed=base+2000+i;name=f'pilot_r4_12_{i}'
                else:
                    base=1007200000 if stage=='pilot' else 1007300000;source=base+10*j+i;keyseed=base+10000+10*j+i;nullseed=base+20000+10*j+i;name=f'{stage}_{j:02d}_{i}'
                src=packet(books[i],source);key=random.Random(keyseed).randrange(M.DOMAINS[j]);ct=M.encode(j,key,src['plaintext'])
                nul,c=null904(ct,nullseed,src['pairs']);assert nul is not None,c
                for tag,cipher in [(name,ct),(name+'_null',nul)]:
                    record=next(p for p in gen['plan']if p['name']==tag);ip=G/'inputs'/f'{tag}.json';write(ip,dict(ciphertext=cipher,proposal=j));assert sha(ip)==record['input_sha256'],(tag,'PUBLIC_REPLAY_INPUT_MISMATCH')
                    z=eng.run(tag,j,cipher,1200)
                    for h in z['top']:assert V.encode(j,h['key'],h['plaintext'])==cipher
                    if tag.endswith('_null'):assert z['complete']and z['legal_keys']==0
                    rows.append(dict(name=tag,complete=z['complete'],legal_keys=z['legal_keys'],selected_score=z['top'][0]['score']if z['top']else None))
    write(R/'SYNTHETIC_REPLAY.json',dict(label='PASS',rows=rows,eye_read_or_hash=False,fresh_gate_credit=False))
def main():
    stage('reproduction_prepare',prepare)
    if'--run-synthetic'in sys.argv:stage('exposed_synthetic_replay',synthetic)
    print(str(R),flush=True)
if __name__=='__main__':main()
