"""Independent physical replay of sealed synthetic TCLADDER receipts."""
from tq1283_common import *
from tq1283_model import source,lm_score
import numpy as np
def physical(text,key,n):
    out=[];rs=readers(n);pushes=[inverse([(v+1)%n for v in t]) for t in key['T']]
    for row in text:
        locations=inverse(key['q']);body=[]
        for x in row:
            body.append(locations.index(rs[x]));locations=[pushes[x][v] for v in locations]
        out.append(body)
    return out
def projection(packet,key):
    n=packet['n'];rs=readers(n);letters={r:j for j,r in enumerate(rs)};tables=np.load(G/f'lm_{packet["language"]}.npz')
    pushes=[inverse([(v+1)%n for v in t]) for t in key['T']];total=0.;valid=0;known=0;texts=[]
    for ct,crib in zip(packet['ciphertext'],packet['crib']):
        locations=inverse(key['q']);text=[]
        for y,forced in zip(ct,crib):
            r=locations[y];x=letters.get(r)
            if x is None:total-=12
            else:valid+=1
            if forced is not None:
                if r==rs[forced]:total+=20;known+=1
                else:distance=abs(r-rs[forced]);total-=.3*min(distance,n-distance)
                x=forced
            k=min(4,len(text)+1);history=tuple(text[-(k-1):]) if k>1 else ()
            values=tables[f'lp{k}'][history]
            if x is None:x=int(np.argmax(values))
            total+=float(values[x]);text.append(x);locations=[pushes[x][v] for v in locations]
        texts.append(text)
    return dict(text=texts,objective=total,reader_hits=valid,crib_hits=known)
def run(live=True):
    if live:clock('replay_before')
    protocol=read(R/'PROTOCOL.json')
    for row in protocol['pins']:assert pin(ROOT/row['path'])==row
    assert pin(ROOT/protocol['binary']['path'])==protocol['binary']
    assert pin(R/'LM.json')==protocol['LM'];assert pin(R/'SOURCES.json')==protocol['sources']
    for model in read(R/'LM.json')['models']:
        for field in ('tables','native_table'):assert pin(ROOT/model[field]['path'])==model[field]
    sourcebooks=read(R/'SOURCES.json')['books']
    for b in sourcebooks:assert pin(ROOT/b['body']['path'])==b['body']
    for line in (R/'INPUTS.jsonl').read_text().splitlines():
        captured=json.loads(line)
        for field in ('input','answer'):assert pin(ROOT/captured[field]['path'])==captured[field]
    seals={};fresh_seals=[];fresh_grades=[]
    for file in sorted(R.glob('SEAL_*.json')):
        seal=read(file)
        graded=read(R/('GRADE_'+file.name[len('SEAL_'):]))
        assert dt.datetime.fromisoformat(graded['graded_utc'])>=dt.datetime.fromisoformat(seal['sealed_utc'])
        if any(row['tag'].startswith(('knownfresh','fresh')) for row in seal['rows']):
            fresh_seals.append(dt.datetime.fromisoformat(seal['sealed_utc']))
            fresh_grades.append(dt.datetime.fromisoformat(graded['graded_utc']))
        for row in seal['rows']:
            assert pin(ROOT/row['output']['path'])==row['output'];seals[row['tag']]=dict(file=file.name,time=seal['sealed_utc'])
    if fresh_seals:assert max(fresh_seals)<=min(fresh_grades),'FRESH_GRADED_BEFORE_ALL_OUTPUTS_SEALED'
    records=[]
    for row in read(R/'SUMMARY.json')['rows']:
        tag=row['tag'];assert tag in seals
        p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'))
        b=next(b for b in sourcebooks if b['id']==ans['book']);pt,draws=source((ROOT/b['body']['path']).read_text(),ans['seed'],'shuffle' in tag)
        key,tries=keygen(ans['seed']+10**13,p['n'],law=ans['law'])
        assert pt==ans['plaintext'] and draws==ans['draw_offsets'] and key==ans['key'] and tries==ans['rejection_attempts']
        assert physical(pt,key,p['n'])==p['ciphertext'];assert decrypt(p['ciphertext'],key,p['n'])==pt
        rec=dict(tag=tag,source_key_ciphertext_regeneration=True,planted_physical_characters=1027,output_seal=seals[tag]['file'],graded_after_seal=True)
        if 'key' in out:
            assert legal(out['key'],p['n']);check=projection(p,out['key'])
            assert check['text']==out['plaintext'];assert abs(check['objective']-out['objective'])<1e-7
            for k in ('reader_hits','crib_hits'):assert check[k]==out[k]==row[k]
            assert abs(lm_score(out['plaintext'],p['language'])-row['selected_LM'])<1e-7
            assert sum(x==y for rr,tt in zip(pt,out['plaintext']) for x,y in zip(rr,tt))==row['characters_correct']
            assert sum(x==y for x,y in zip(key['q'],out['key']['q']))==row['names_correct']
            cert=certificate(p,out['key'],out['plaintext']);assert cert==out['certificate']==row['certified']
            if cert:assert physical(out['plaintext'],out['key'],p['n'])==p['ciphertext']
            rec.update(selected_projection_replay=True,certificate=cert,reported_character_name_counts_equal=True)
        records.append(rec)
    children=[json.loads(line) for line in (R/'CHILDREN.jsonl').read_text().splitlines()]
    assert sorted(r['pid'] for r in children if r['event']=='launch')==sorted(r['pid'] for r in children if r['event']=='reap')
    result=dict(status='PASS',rows=records,planted_physical_characters=len(records)*1027,all_children_reaped=True,decoder_source_pins_unchanged=True,binary_pin_unchanged=True,all_fresh_outputs_sealed_before_any_fresh_grade=bool(fresh_seals),stage0=pin(R/'STAGE0.json'),formal_blinding=False,limit='Answer separation and sealing are procedural. No OS isolation claim; only this task synthetic answers are opened.')
    if live:
        dump('REPLAY',result);clock('replay_after')
    else:
        assert read(R/'REPLAY.json')==result
        print(json.dumps(dict(status='PASS',cases=len(records),historical_receipts_unchanged=True)))
if __name__=='__main__':run(live=False)
