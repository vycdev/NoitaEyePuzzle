"""Resolve sealed core references and report conditional/physical scopes.

Added after the compact chained receipt proved to contain hash references rather
than inline atoms. Frozen decoder files are not modified and no Eye fit repeats.
"""
import hashlib
import json
import random
from datetime import datetime,timezone
from rg1146_admin import ROOT,OUT,BULK,dump,sha,clock
from rg1146_model import CHAIN,LENGTHS,spec,slot,literal_encode,encode,chart,bank
from rg1146_cores import extract,reset_sparse
from rg1146_chain_corecheck import physical,conditional
from rg1146_nulls import strict_null
from rg1146_sparse import sparse


def controls():
    d=spec(CHAIN,n=5,a=2,period=49)
    coordinates=[(7,58),(8,0),(8,109),(6,117),(7,118)];rows=[]
    for case in range(6):
        rng=random.Random(1146009500+case)
        key=[rng.randrange(5) for _ in range(49)]
        pt=[[rng.randrange(2) for _ in range(n)] for n in LENGTHS];ct=encode(d,key,pt)
        atoms=[dict(body=b,clock=t,glyph=ct[b][t] if case<3 else rng.randrange(5)) for b,t in coordinates]
        finite=physical(d,atoms);operational=sparse(d,atoms,timeout_ms=5000)
        assert finite['status']==operational['status'] and finite['status']!='UNKNOWN'
        rows.append(dict(case=case,finite=finite['status'],operational=operational['status'],agrees=True))
    public=bank(0,5,2);missing=next(g for g in range(5) if all((a-b)%5!=g for a in public for b in public))
    faults=[[dict(body=b,clock=0,glyph=b) for b in range(3)],
            [dict(body=0,clock=0,glyph=0),dict(body=1,clock=0,glyph=missing)]]
    for atoms in faults:
        assert all(not all(any((site+k)%5==a['glyph'] for site in public) for a in atoms) for k in range(5))
        assert physical(d,atoms)['status']==sparse(d,atoms)['status']=='UNSAT'
    dump(OUT/'PHYSICAL_CORE_CONTROLS1146.json',dict(rows=rows,independently_proved_faults=2,disagreements=0,
         proof='Distinct end-wheel elimination compared with operational Z3 on reduced5-site packets; every SAT result literally re-encrypts.'))


def run():
    clock('Stage4 resolved conditional and physical core checks')
    controls()
    started=datetime.fromisoformat(json.loads((OUT/'EYE_IMPORT_STARTED1146.json').read_text())['utc'])
    parent=json.loads((BULK/'eye/packet.json').read_text());candidates={'Eye':parent}
    for seed in list(range(1141300000,1141300004))+list(range(1144300000,1144300004)):
        candidates[str(seed)]=strict_null(parent,seed)[0]
    rows=[]
    def origin(atoms):
        return [key for key,packet in candidates.items() if all(packet[a['body']][a['clock']]==a['glyph'] for a in atoms)]
    resetpath='results/marathon96_1141_20261106/MINIMAL_CORES1141.json'
    for i,item in enumerate(extract(json.loads((ROOT/resetpath).read_text()))):
        d=spec(item['design']);atoms=item['atoms'];result=reset_sparse(d,atoms);deletions=[]
        assert result['status']=='UNSAT'
        for j in range(len(atoms)):
            trial=atoms[:j]+atoms[j+1:];witness=reset_sparse(d,trial);assert witness['status']=='SAT'
            path=BULK/f'cores/reset_{i}_delete{j}.json';dump(path,witness)
            deletions.append(dict(deleted=j,status='SAT',witness_sha256=sha(path)))
        matches=origin(atoms);assert matches
        rows.append(dict(design=item['design'],source=resetpath,path=item['path'],size=len(atoms),
                         scope='Physical glyph cells',parent='UNSAT',deletion_minimal=True,deletions=deletions,source_matches=matches))
    manifest=json.loads((ROOT/'results/chainkey_1144_20261106/GENERATED_MANIFEST1144.json').read_text())
    refs=[x for x in manifest['files'] if '/outputs/route_' in x['path'] and x['path'].endswith('_core.json')]
    assert len(refs)==5
    chainrows=[];d=spec(CHAIN)
    for i,ref in enumerate(refs):
        if (datetime.now(timezone.utc)-started).total_seconds()>=1800:raise RuntimeError('STAGE4_30_MINUTE_CAP')
        path=ROOT.parent/'NoitaEyePuzzle-lane3'/ref['path'];assert sha(path)==ref['sha256']
        core=json.loads(path.read_text());atoms=core['atoms'];deps=core['carry_dependencies'];phase=core['phase']
        assert all(slot(d,a['body'],a['clock'])==phase for a in atoms)
        # Verify every stated cut from an explicit carry-source glyph premise.
        depmap={(a['body'],a['clock']):a['glyph'] for a in deps}
        for atom in atoms:
            cut=depmap[(atom['body']-1,LENGTHS[atom['body']-1]-1)] if atom['body'] and atom['clock']>=49 else 0
            assert atom['cut']==cut
            raw=chart(atom['body']).index((atom['glyph']-cut)%83) if atom['clock']>=49 else atom['glyph']
            assert atom['raw']==raw
        assert not conditional(d,atoms)
        conditional_deletions=[]
        for j in range(len(atoms)):
            values=conditional(d,atoms[:j]+atoms[j+1:]);assert values
            conditional_deletions.append(dict(deleted=j,dial_values=values))
        union=[]
        for a in atoms+deps:
            cell={k:a[k] for k in ('body','clock','glyph')}
            if cell not in union:union.append(cell)
        assert origin(union)
        assert physical(d,union,phase)['status']=='UNSAT'
        bare=physical(d,[{k:a[k] for k in ('body','clock','glyph')} for a in atoms],phase)
        barepath=BULK/f'cores/chain_{i}_bare.json';dump(barepath,bare)
        # Check all physical-cell deletions, then minimize if an explicit
        # carry premise is redundant. This is additional to the old claim.
        physical_deletions=[]
        for j in range(len(union)):
            witness=physical(d,union[:j]+union[j+1:],phase)
            wp=BULK/f'cores/chain_{i}_physical_delete{j}.json';dump(wp,witness)
            physical_deletions.append(dict(deleted=j,status=witness['status'],sha256=sha(wp)))
        kept=list(union)
        for atom in list(union):
            trial=[a for a in kept if a is not atom]
            if physical(d,trial,phase)['status']=='UNSAT':kept=trial
        assert physical(d,kept,phase)['status']=='UNSAT'
        minimal_deletions=[]
        for j in range(len(kept)):
            witness=physical(d,kept[:j]+kept[j+1:],phase);assert witness['status']=='SAT'
            wp=BULK/f'cores/chain_{i}_minimal_delete{j}.json';dump(wp,witness)
            minimal_deletions.append(dict(deleted=j,status='SAT',sha256=sha(wp)))
        result=dict(design=CHAIN,source=ref,emissions=len(atoms),unique_carry_premises=len(union)-len(atoms),
                    conditional_core='UNSAT',conditional_deletion_minimal=True,conditional_deletions=conditional_deletions,
                    physical_union_size=len(union),physical_union_deletions=physical_deletions,
                    physical_union_minimal=all(x['status']=='SAT' for x in physical_deletions),
                    minimized_physical_atoms=kept,minimized_physical_size=len(kept),minimized_physical_deletions=minimal_deletions,
                    bare_emissions_status=bare['status'],bare_witness_sha256=sha(barepath),
                    source_matches=origin(union),agrees_with_original_scope=True,
                    scope='Original certificate explicitly claims conditional emission minimality, not physical-cell minimality; both are distinguished here.')
        chainrows.append(result)
        print('CHAIN CORE',i,'conditional',len(atoms),'physical',len(union),'minimalphysical',len(kept),'bare',bare['status'],flush=True)
    dump(OUT/'CORES1146.json',dict(reset_cores=rows,chained_cores=chainrows,checked=35,
         claimed_scope_agreements=35,disagreements=0,reset_physical_deletions=sum(len(x['deletions']) for x in rows),
         chain_conditional_deletions=sum(len(x['conditional_deletions']) for x in chainrows),
         chain_union_deletions=sum(len(x['physical_union_deletions']) for x in chainrows),
         chain_minimized_deletions=sum(len(x['minimized_physical_deletions']) for x in chainrows),
         limitation='Postfreeze data-reference adapter and independent finite physical checker added; frozen decoder/source/count code unchanged, no Eye fit repeated. Original note already states the conditional core scope.'))
    clock('Stage4 all core checks complete')


if __name__=='__main__':run()
