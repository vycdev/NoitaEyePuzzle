"""Replay only owned synthetic inputs from pinned public corpus text."""
from tk1229_model import *
import argparse
def main():
    p=argparse.ArgumentParser();p.add_argument('--destination',required=True);args=p.parse_args();dest=(ROOT/args.destination).resolve();assert dest.is_relative_to(G.resolve()) and not dest.exists();dest.mkdir(parents=True);matches=[]
    for b in read(R/'SOURCES1229.json')['books']:assert pin(ROOT/b['body']['path'])==b['body']
    from tk1229_closure import observations
    for r in read(R/'PILOT1229.json')['rows']:
        ct,a,states=plant(r['language'],r['seed'],r['count'],r['pool']);tag=f'pilot_{r["pool"]}_{r["language"]}_{r["count"]}_{r["i"]}'
        ip=dest/(tag+'.json');ap=dest/(tag+'_answer.json');write(ip,dict(ciphertext=ct,obs=observations(ct)));write(ap,a)
        assert pin(ip)['sha256']==r['input']['sha256'] and pin(ap)['sha256']==r['answer']['sha256'];matches.append(dict(tag=tag,input_sha256=pin(ip)['sha256'],answer_sha256=pin(ap)['sha256']))
    # The dihedral adapter only reads pinned coordinate provenance on import.
    import tk1229_dihedral as d
    for r in read(R/'D83_PILOT1229.json')['rows']:
        obs,a=d.plant(r['language'],r['seed'],'D83',r['count'],r['pool']);i=(r['seed']-(4123514000 if r['pool']=='P_S3' else 4123515000));tag=f'd83_{r["pool"]}_{i}';ip=dest/(tag+'.json');ap=dest/(tag+'_answer.json');write(ip,dict(obs=obs));write(ap,a)
        assert sha(ip.read_bytes())==sha((G/f'inputs/{tag}.json').read_bytes());assert sha(ap.read_bytes())==sha((G/f'answers/{tag}.json').read_bytes());matches.append(dict(tag=tag,input_sha256=pin(ip)['sha256'],answer_sha256=pin(ap)['sha256']))
    nulls=sorted({r['i'] for r in read(R/'D83_PILOT1229.json')['nulls']})
    for i in nulls:
        obs,a=d.plant(['EN','FI'][i%2],4123524000+i,'D83',0);no=d.null(obs,4123525000+i);ip=dest/f'd83_null{i}.json';write(ip,dict(obs=no));assert sha(ip.read_bytes())==sha((G/f'inputs/d83_null{i}.json').read_bytes());matches.append(dict(tag='d83_null'+str(i),input_sha256=pin(ip)['sha256']))
    write(dest/'matches.json',matches);dump('INPUT_REPLAY1229',dict(utc=utc(),status='PASS',TC_plants=80,D83_plants=len(read(R/'D83_PILOT1229.json')['rows']),D83_nulls=len(nulls),hashes=sum(1+('answer_sha256' in m) for m in matches),matches=pin(dest/'matches.json'),Eye_parent_inputs_read=0,solver_calls=0,command='PYTHONDONTWRITEBYTECODE=1 '+PY+' scripts/tk1229_replay.py --destination '+str(dest.relative_to(ROOT))))
    print('PASS synthetic input replay',len(matches),flush=True)
if __name__=='__main__':main()
