"""Complete finite root census, without naming or guessed source letters."""
from m80_1049_model import *
@functools.lru_cache(None)
def root_tables(root):return tables(83,27,[root//27,root%27,0,0])
def census(ct,candidate,tag,cap=None):
    cap=cap or (60 if candidate=='PINPATH' else 180)
    start=time.monotonic();rows=[];pairs=selected_pairs(ct,83);survivors=[];deaths=collections.Counter()
    for root in range(729):
        if time.monotonic()-start>=cap:
            for rest in range(root,729):rows.append(dict(root=rest,status='UNKNOWN_CAP'));survivors.append(rest)
            break
        rs,moves=root_tables(root)
        ok,domains,info=run_one(ct,83,27,rs,moves)
        pair=None;relation_size=None
        if ok and candidate=='TWINPATH':
            for y,z in pairs:
                ok,relation,pi=run_pair(ct,83,27,rs,moves,y,z,domains)
                relation_size=len(relation)
                if not ok:info=pi;pair=[y,z];break
        status='SURVIVES_NECESSARY_CONSTRAINT' if ok else 'REJECTED'
        if ok:survivors.append(root)
        else:deaths[canon(dict(reason=info[0],body=info[1],label=info[2],reverse_position=info[3],pair=pair))]+=1
        rows.append(dict(root=root,status=status,info=info,pair=pair,
                         final_pair_relation_size=relation_size,one_domain_sha256=digest(domains)))
    complete=all(r['status']!='UNKNOWN_CAP' for r in rows)
    record=dict(candidate=candidate,tag=tag,packet_sha256=digest(ct),roots=729,survivor_count=len(survivors),
      survivor_ids=survivors,complete=complete,unknown_roots=sum(r['status']=='UNKNOWN_CAP' for r in rows),
      pairs=[list(p) for p in pairs] if candidate=='TWINPATH' else [],rows=rows,
      deaths=[dict(**json.loads(k),count=v) for k,v in sorted(deaths.items())],seconds=time.monotonic()-start,
      reading='Necessary projection survival only; no full key or text is produced')
    write(G/'outputs'/f'{tag}.json',record)
    return record
