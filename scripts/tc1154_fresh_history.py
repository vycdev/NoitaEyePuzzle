"""Post-run provenance audit of safe reservation blobs at the original pin.

This supplements, rather than backdates, the pre-plant current-tree audit.
It never reads puzzle payloads, scratch, raw/truth folders, or other clones.
"""
from tc1154_common import *

def main():
    clock('stage5_reservation_history_before');res=read(R/'RESERVATIONS1154.json');head=res['origin_main']
    command=['git','log','--raw','--no-abbrev','--format=%H',head,'--',':(glob)results/*/RESERVATION*.json']
    data=subprocess.run(command,cwd=ROOT,text=True,capture_output=True,check=True,timeout=60).stdout
    blobs={};commit=None
    for line in data.splitlines():
        if re.fullmatch('[0-9a-f]{40}',line):commit=line;continue
        if not line.startswith(':'):continue
        fields=line.split('\t');path=fields[-1];parts=Path(path).parts
        if len(parts)!=3 or not re.fullmatch(r'RESERVATIONS?\w*\.json',Path(path).name,re.I):continue
        if any(x in path.lower() for x in ('/generated/','/truth/','/raw/','/answers/','long_job','joint_long')):continue
        values=fields[0].split();sha=values[3]
        if sha=='0'*40:continue
        blobs.setdefault(sha,[]).append(dict(commit=commit,path=path))
    assert blobs,'NO_SAFE_METADATA_BLOBS'
    write(G/'reservation_history_inventory.json',dict(original_pin=head,blobs=blobs,before_blob_content_reads=True))
    proc=subprocess.Popen(['git','cat-file','--batch'],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:raw,err=proc.communicate(('\n'.join(blobs)+'\n').encode(),timeout=90)
    except subprocess.TimeoutExpired:proc.kill();proc.communicate();raise
    assert proc.returncode==0,err.decode();offset=0;ids=set();hashes=set();parse_errors=[];collisions=[]
    wanted=set(res['reserved_ids']);wanted_hash={b[k] for b in res['books'] for k in ('raw_sha256','normalized_sha256','collapsed_sha256')}
    def walk(x,trail,found_ids,found_hash):
        key=trail[-1].lower() if trail else ''
        if isinstance(x,dict):
            for k,v in x.items():walk(v,trail+[k],found_ids,found_hash)
        elif isinstance(x,list):
            if re.search(r'book|(?:^|_)(?:reserved|used|selected|source|gutenberg|pg)(?:_ids?)?$',key):
                found_ids.update(v for v in x if type(v) is int and 10<v<100000)
            for v in x:walk(v,trail,found_ids,found_hash)
        elif type(x) is int and key in ('book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'):
            found_ids.add(x)
        elif isinstance(x,str):
            found_ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)))
            found_hash.update(re.findall(r'\b[0-9a-f]{64}\b',x))
    for expected in blobs:
        end=raw.index(b'\n',offset);header=raw[offset:end].decode().split();assert header[:2]==[expected,'blob']
        size=int(header[2]);payload=raw[end+1:end+1+size];offset=end+size+2
        try:x=json.loads(payload)
        except Exception as exc:parse_errors.append(dict(blob=expected,error=str(exc)));continue
        ii=set();hh=set();walk(x,[],ii,hh);ids.update(ii);hashes.update(hh)
        if wanted&ii or wanted_hash&hh:collisions.append(dict(blob=expected,locations=blobs[expected],book_ids=sorted(wanted&ii),hashes=sorted(wanted_hash&hh)))
    assert offset==len(raw)
    receipt=dict(status='PASS' if not collisions and not parse_errors else 'REVIEW_REQUIRED',original_pin=head,unique_safe_metadata_blobs=len(blobs),reservation_changes=sum(map(len,blobs.values())),distinct_book_ids=len(ids),distinct_hashes=len(hashes),selected_book_ids=sorted(wanted),collisions=collisions,parse_errors=parse_errors,inventory=pin(G/'reservation_history_inventory.json'),timing='Post-run supplementary provenance audit, not claimed to precede plant generation. The actual pre-plant current-tree audit and its limitations remain in RESERVATIONS1154.',payload_access='Exact safe reservation blob objects only; zero original/cached Eye reads, private fixture reads, solver calls or other-clone access.')
    write(R/'FRESHNESS_HISTORY1154.json',receipt);clock('stage5_reservation_history_checkpoint',status=receipt['status'],blobs=len(blobs),collisions=len(collisions))

if __name__=='__main__':main()
