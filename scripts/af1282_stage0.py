from af1282_solver import *
import csv
def run():
    clock('stage0_before')
    paths=['results/editcells_1267_20261110/REPAIRED_CONTRACT.json','results/mapshape_1269_20261110/EXPLICIT_S3.csv','results/mapshape_1269_20261110/EXPLICIT_U.csv','notes/EYEGEOM_20261110.md','results/eyegeom_1279_20261110/RECIPE.md','data/derived/messages.json','notes/AFFINE_CERTIFICATES_AND_BOMBE_20261029.md','notes/PRIME_DEGREE_GROUP_REGISTERS_20261030.md','notes/EYE_FACTS.md','data/research-map.json']
    dump('PINS',dict(start_utc=START.isoformat(),workers=1,inputs=[pin(ROOT/p) for p in paths]))
    c=read(ROOT/paths[0])['selections'];x=read(ROOT/'data/derived/messages.json')['messages'];ct=[x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')];out=[]
    for tag,b in c.items():
        runs=maps_from(ct,explicit(b['original_windows'],b['best_edit_cells']));saved=b['unproven_literal_windows']
        closure=independent(ct,b['original_windows'],b['background'],b['best_edit_cells'],detail=True)
        for w in runs:
            w['direct_arrows']=w['arrows']
            covering=[r for r in closure['runs'] if r['i']==w['i'] and r['j']==w['j'] and r['t']-r['s']==w['t']-w['s'] and r['s']<=w['s'] and r['s']+r['n']>=w['s']+w['n']]
            assert covering
            assert all(r['arrows']==covering[0]['arrows'] for r in covering)
            w['arrows']=sorted(map(tuple,covering[0]['arrows']))
        key=lambda w:tuple(w[k] for k in ('i','s','j','t','n'))
        assert [key(w) for w in runs]==[key(w) for w in saved]
        assert all(w['arrows']==sorted(map(tuple,z['partial_map'])) for w,z in zip(runs,saved))
        rows=list(csv.DictReader((ROOT/f'results/mapshape_1269_20261110/EXPLICIT_{tag}.csv').open()))
        assert [key(w) for w in runs]==[tuple(int(z[k]) for k in ('i','s','j','t','n')) for z in rows]
        for w,z in zip(runs,rows):
            s=shape(w['arrows']);assert len(w['arrows'])==int(z['defined_arrows']) and len(s['fixed'])==int(z['fixed_points'])
            assert sorted([1]*len(s['fixed'])+[len(v) for v in s['cycles']])==json.loads(z['closed_cycles'])
        ck=lambda w:(key(w),sorted(map(tuple,w['arrows'])))
        assert closure['survives'] and sorted(map(ck,closure['runs']))==sorted(map(ck,b['full_closure_runs']))
        write(G/f'eye_{tag}.json',dict(runs=runs,background=b['background'],original_windows=b['original_windows'],edits=b['best_edit_cells'],closure=closure['runs']))
        certs=[]
        for i,w in enumerate(runs):
            cert=cheap([w['arrows']]);
            if cert:certs.append(dict(runs=[i],certificate=cert))
        for i,j in itertools.combinations(range(len(runs)),2):
            cert=cheap([runs[i]['arrows'],runs[j]['arrows']])
            if cert and len(cert['core'])==2:certs.append(dict(runs=[i,j],certificate=cert))
        out.append(dict(branch=tag,explicit_runs=len(runs),closure_runs=len(closure['runs']),csv_replay=True,closure_replay=True,certificates=certs))
    dump('STAGE0',dict(passed=True,branches=out));clock('stage0_complete',branches=[(x['branch'],len(x['certificates'])) for x in out])
if __name__=='__main__':run()
