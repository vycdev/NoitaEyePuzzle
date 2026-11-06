"""Independent literal wheel and operational sparse-core certificate checks."""
import hashlib
import json
import math
from datetime import datetime,timezone
from rg1146_admin import ROOT,OUT,BULK,dump,clock
from rg1146_model import NAMES,CHAIN,LENGTHS,spec,slot,bank,chart,literal_encode
from rg1146_sparse import sparse
from rg1146_nulls import strict_null


def wheel_cell(d,k,atom):
    wheel=list(range(d['n']));wheel=wheel[k:]+wheel[:k]
    result=[]
    for rank,site in enumerate(bank(d['recipe'],d['n'],d['A'])):
        value=wheel[site]
        if atom['clock']>=d['switch']:value=chart(atom['body'],d['n'])[value]
        if value==atom['glyph']:result.append(rank)
    return result


def reset_sparse(d,atoms):
    by={}
    for atom in atoms:by.setdefault(slot(d,atom['body'],atom['clock']),[]).append(atom)
    key=[0]*d['P'];pt=[[0]*n for n in LENGTHS];counts={}
    for phase,cells in by.items():
        values=[k for k in range(d['n']) if all(wheel_cell(d,k,atom) for atom in cells)]
        counts[phase]=len(values)
        if not values:return dict(status='UNSAT',exhausted_offsets=d['n'],empty_phase=phase)
        key[phase]=values[0]
        for atom in cells:pt[atom['body']][atom['clock']]=wheel_cell(d,values[0],atom)[0]
    ct=literal_encode(d,key,pt)
    assert all(ct[x['body']][x['clock']]==x['glyph'] for x in atoms)
    return dict(status='SAT',key=key,plaintext=pt,observed_cells_match=True,
                key_count=math.prod(counts.values())*d['n']**(d['P']-len(by)))


def extract(obj,default=None,path='',context=None):
    context=dict(context or {})
    if isinstance(obj,dict):
        for key in ('design','host','model','variant','parent','seed','case','kind','label'):
            if key in obj and isinstance(obj[key],(str,int,type(None))):context[key]=obj[key]
        design=default
        for value in context.values():
            if isinstance(value,str):
                if value in NAMES:design=value
                if value==CHAIN or 'DELAY49_CT_LAST' in value:design=CHAIN
        atoms=obj.get('atoms')
        if isinstance(atoms,list) and atoms and all(isinstance(a,dict) and all(k in a for k in ('body','clock','glyph')) for a in atoms):
            yield dict(path=path,design=CHAIN if default==CHAIN else design,atoms=atoms,context=context)
            return
        for key,value in obj.items():
            if key not in ('deletions','witnesses','witness_atoms','domains'):
                child_context=context|({'design':key} if key in NAMES else {})
                yield from extract(value,default,path+'/'+str(key),child_context)
    elif isinstance(obj,list):
        for i,value in enumerate(obj):yield from extract(value,default,path+'/'+str(i),context)


def check():
    clock('Stage4 committed sparse cores')
    marker=json.loads((OUT/'EYE_IMPORT_STARTED1146.json').read_text())
    started=datetime.fromisoformat(marker['utc'])
    sources=[('results/marathon96_1141_20261106/MINIMAL_CORES1141.json',None),
             ('results/chainkey_1144_20261106/EYE_VERDICTS1144.json',CHAIN)]
    records=[];disagreements=[]
    parent=json.loads((BULK/'eye/packet.json').read_text())
    candidates={'Eye':parent}
    origins=[]
    for seed in list(range(1141300000,1141300004))+list(range(1144300000,1144300004)):
        packet,meta=strict_null(parent,seed);candidates[str(seed)]=packet
        origins.append(dict(seed=seed,changes=meta['changes'],all_checks=True,
                            packet_sha256=hashlib.sha256(json.dumps(packet,separators=(',',':')).encode()).hexdigest()))
    dump(OUT/'HISTORICAL_NULL_REPLAY1146.json',dict(rows=origins,raw_imports=0,
         purpose='Independently regenerate all8 old Eye-parent nulls solely to validate the origins of committed sparse certificates.'))
    for path,default in sources:
        obj=json.loads((ROOT/path).read_text())
        items=list(extract(obj,default))
        assert items,'NO_CORE_RECORDS '+path
        for index,item in enumerate(items):
            if (datetime.now(timezone.utc)-started).total_seconds()>=1800:raise RuntimeError('STAGE4_30_MINUTE_CAP')
            assert item['design'] in NAMES+[CHAIN],item
            d=spec(item['design']);atoms=item['atoms'];method=sparse if d['chained'] else reset_sparse
            parent=method(d,atoms);deletions=[]
            for removed in range(len(atoms)):
                trial=atoms[:removed]+atoms[removed+1:]
                witness=method(d,trial)
                if witness['status']=='SAT':
                    encoded=literal_encode(d,witness['key'],witness['plaintext'])
                    assert all(encoded[a['body']][a['clock']]==a['glyph'] for a in trial)
                wp=BULK/f'cores/{item["design"]}_{index}_delete{removed}.json';dump(wp,witness)
                deletions.append(dict(deleted=removed,status=witness['status'],witness_sha256=hashlib.sha256(wp.read_bytes()).hexdigest(),
                                      literal_match=witness['status']=='SAT'))
            source_matches=[name for name,packet in candidates.items() if all(packet[a['body']][a['clock']]==a['glyph'] for a in atoms)]
            minimal=parent['status']=='UNSAT' and all(x['status']=='SAT' for x in deletions) and bool(source_matches)
            row=dict(source=path,path=item['path'],design=item['design'],context=item['context'],size=len(atoms),
                     parent_status=parent['status'],deletions=deletions,deletion_minimal=minimal,source_packet_matches=source_matches,
                     method='Operational Z3 with endogenous unknown primers' if d['chained'] else 'All83 literal wheel offsets; independent source choices')
            if not minimal:
                dp=BULK/f'cores/{item["design"]}_{index}_parent.json';dump(dp,parent)
                row['parent_witness_sha256']=hashlib.sha256(dp.read_bytes()).hexdigest()
                disagreements.append(row)
            records.append(row);print('CORE',item['design'],item['path'],len(atoms),parent['status'],'minimal',minimal,flush=True)
    dump(OUT/'CORES1146.json',dict(rows=records,checked=len(records),deletion_checks=sum(len(x['deletions']) for x in records),
         minimal=sum(x['deletion_minimal'] for x in records),disagreements=len(disagreements),
         hidden_context_policy='Deleting a chained previous-last observation frees its source rank; the carry is recomputed by the encoder. No fixed omitted primer glyph is retained.'))
    if disagreements:
        path=OUT/'DISAGREE1146.json';x=json.loads(path.read_text());x['rows']+=disagreements;x['unsettled']=sum(r['parent_status']=='UNKNOWN' or any(d['status']=='UNKNOWN' for d in r['deletions']) for r in disagreements);dump(path,x)
    clock('Stage4 cores complete')


if __name__=='__main__':check()
