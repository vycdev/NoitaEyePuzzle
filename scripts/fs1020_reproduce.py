"""Offline plant/null regeneration and historical-pin audit; no search/Eye fit."""
from fs1020_common import *
from fs1020_pilot import plant
from fs1020_nulls import keep0

def main():
    checkpoint('regeneration_before');dest=G/'regenerated';dest.mkdir(exist_ok=True);rows=[]
    for item in read(R/'PILOT_INPUT_SEAL1020.json')['plants']:
        tag=item['tag'];A=item['A'];role=item['role'];i=item['i'];truth,p=plant(role,A,i)
        ap=dest/(tag+'_answer.json');pp=dest/(tag+'_packet.json');write(ap,truth);write(pp,p)
        assert sha(ap)==item['answer_sha256']and sha(pp)==item['packet_sha256'];rows.append(dict(tag=tag,answer_sha256=sha(ap),packet_sha256=sha(pp),byte_exact=True))
    nulls=[]
    for item in read(R/'PILOT_INPUT_SEAL1020.json')['null_certificates']:
        tag=item['tag'];i=int(tag[-1]);role=tag.split('_')[0];A=27 if role=='CT'and i<2 else 30
        p=read(G/'packets'/f'{role}_A{A}_p{i%2}.json');n,cert=keep0(p['ciphertext'],C0,item['seed'])
        original=read(G/'packets'/(tag+'.json'))['ciphertext'];assert n==original and cert=={k:v for k,v in item.items()if k!='tag'}
        path=dest/(tag+'.json');write(path,n);nulls.append(dict(tag=tag,byte_exact=True,sha256=sha(path),seed=item['seed']))
    pins=[]
    for row in read(R/'PINS.json')['files']:
        if not row['exists']:continue
        p=Path(row['path']);assert p.exists()and sha(p)==row['sha256'];pins.append(dict(path=str(p),same=True))
    for row in read(R/'PINS_SUPPLEMENT1020.json')['files']:
        p=Path(row['path']);assert sha(p)==row['sha256'];pins.append(dict(path=str(p),same=True))
    write(R/'REGENERATION1020.json',dict(status='PASS',plants=rows,nulls=nulls,preserved_pins=len(pins),pin_rows=pins,no_solver_run=True,no_Eye_arrays_parsed=True))
    checkpoint('regeneration_checkpoint',plants=len(rows),nulls=len(nulls),pins=len(pins))
if __name__=='__main__':main()
