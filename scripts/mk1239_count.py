"""Exact alias/union accounting, with independent factoradic base reconstruction."""
from mk1239_models import *
def base_python(recipe):
    state=0x12390000+recipe-12;mask=(1<<64)-1;out=list(range(83))
    for i in range(82,0,-1):
        state=(state+0x9e3779b97f4a7c15)&mask;x=state;x=((x^(x>>30))*0xbf58476d1ce4e5b9)&mask;x=((x^(x>>27))*0x94d049bb133111eb)&mask;x^=x>>31;j=x%(i+1);out[i],out[j]=out[j],out[i]
    return out
def lcs(a,b):
    prev=[0]*84
    for x in a:
        row=[0]
        for j,y in enumerate(b):row.append(prev[j]+1 if x==y else max(prev[j+1],row[-1]))
        prev=row
    return prev[-1]
def main():
    setup();clock('exact_key_union');disk('union_audit');eyes=read(R/'EYE1239.json');empty={r['name'] for r in eyes['rows'] if r['packet']=='Eye' and r['legal_keys']==0};ad=read(R/'ADMISSION1239.json');union=set();rows=[]
    for d in designs():
        if d['name'] not in empty:continue
        rec=next(r for r in ad['rows'] if r['name']==d['name']);path=ROOT/rec['key_census']['table']['path'];assert pin(path)==rec['key_census']['table'];data=path.read_bytes();keys={data[o:o+83] for o in range(0,len(data),83)};assert len(keys)==rec['key_census']['distinct_namings'];before=len(union);union|=keys;rows.append(dict(name=d['name'],nominal=d['count'],distinct=len(keys),new_to_union=len(union)-before))
    path=G/'outputs/primary_distinct_union.bin'
    with path.open('wb') as f:
        for key in sorted(union):f.write(key)
    primary=len(union);del union;tail=read(R/'TAIL_SUMMARY1239.json')['rows'] if (R/'TAIL_SUMMARY1239.json').exists() else [];kept=[r for r in tail if r['passed'] and r['Eye_legal']==0];bases=[];overlaps=[]
    subprocess.run(['clang++','-O3','-std=c++17','scripts/mk1239_union.cpp','-o',str(G/'union_auditor')],check=True)
    for r in kept:
        d=r['design'];base=base_python(d['recipe']);assert base==sigma(d,0);bases.append(base);bp=G/'outputs'/('union_base_'+str(r['round'])+'.bin');bp.write_bytes(bytes(base));op=G/'outputs'/('union_overlap_'+str(r['round'])+'.json');subprocess.run([str(G/'union_auditor'),str(path),str(bp),str(d['count']),str(op)],check=True);result=read(op);assert result['primary_distinct']==primary and result['factoradic_count']==d['count'];overlaps.append(dict(round=r['round'],**result))
    pairs=[]
    for a,b in itertools.combinations(range(len(kept)),2):
        def digits(count):
            p=1;k=0
            while p<count:p*=83-k;k+=1
            return k
        bound=83-max(digits(kept[a]['keys']),digits(kept[b]['keys']));value=lcs(bases[a],bases[b]);pairs.append(dict(rounds=[kept[a]['round'],kept[b]['round']],LCS=value,necessary_for_intersection=bound,disjoint=value<bound))
    disjoint=all(p['disjoint'] for p in pairs);total=primary+sum(r['keys'] for r in kept)-sum(r['overlap'] for r in overlaps) if disjoint else None
    dump('KEY_UNION1239',dict(utc=utc(),primary=rows,primary_distinct_union=primary,primary_union_pin=pin(path),tail=overlaps,pairwise=pairs,pairwise_disjoint=disjoint,total_distinct_excluded=total,proof='A bounded-rank factoradic naming selects at most k prefix elements from a fixed base; the remaining output suffix follows that base. A permutation common to two such sets gives a common base subsequence of length at least83-max(k1,k2). Exact LCS below that threshold proves disjointness. The separate native auditor counts every primary-union permutation lying in each tail set, and uses no decoder implementation. Subtract those overlaps once when all tail sets are pairwise disjoint.',scope='All counted initial naming permutations use the same fixed law0physicalhost. Other action hosts or arbitrary83!namings remain open. Complete empty Eye censuses only; capped/failed/ungated ranges excluded from the union count.',code=[pin(Path(__file__)),pin(ROOT/'scripts/mk1239_union.cpp')]))
    print('EXACT_DISTINCT_KEY_UNION',total,'PRIMARY',primary,'TAIL',len(kept),flush=True)
if __name__=='__main__':main()
