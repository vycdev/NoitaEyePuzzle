"""One numerical child at a time; no pilot-stop branch."""
from m100_1169_common import *
from m100_1169_proposals import audit

def run_control(script,args,tag):
    result=child(script,args,120,tag)
    if result['final']['reason'] in ('TIME','MEMORY'):result=child(script,args,600,tag+'_rerun')
    return result

def main():
    clock('stage1_start');proposals=audit()
    build=run_control('scripts/m100_1169_admission.py',['build'],'build_detectors');assert build['final']['reason']=='EXIT'
    books=[b['book'] for b in read(R/'SOURCES1169.json')['books']];pilot=[]
    for i,name in enumerate(['REF_AFFINE17','REF_PROJECTIVE13','REF_COSET17','REF_DICKSON19']):
        p=G/f'copy_pilot/{name}_result.json';x=run_control('scripts/m100_1169_reference.py',[name,books[i],1169190000+i,p],'copy_pilot_'+name)
        row=read(p) if p.exists() and x['final']['reason']=='EXIT' else dict(name=name,status='CAPPED',monitor=x)
        pilot.append(row)
    correct=sum(int(r.get('positive_classified',False))+int(r.get('negative_classified',False)) for r in pilot)
    write(R/'COPYCORE_PILOT1169.json',dict(rows=pilot,classified_correct=correct,n=8,kill_qualified=correct>=6,status='QUALIFIED' if correct>=6 else 'REPORT_ONLY',no_early_stop=True))
    rows=[]
    for proposal in proposals:
        name=proposal['id']
        if proposal['support_upper']<83:
            rows.append(dict(id=name,status='EXACT_SUPPORT_DEATH',first_death='PRINTED_SUPPORT83',maximum_labels=proposal['support_upper'],proof='Every printed rank stays in the declared fixed alphabet for every key, source and reset. One fixed injective embedding cannot enlarge it. Later screens not reached; no bound transferred to repacked or clock-changing variants.'))
        else:
            p=G/f'admission/{name}_result.json';x=run_control('scripts/m100_1169_admission.py',[name,p],'admission_'+name)
            rows.append(read(p) if p.exists() and x['final']['reason']=='EXIT' else dict(id=name,status='CAP',first_death=None,monitor=x))
        write(R/'KILL_TABLE1169.json',dict(rows=rows,proposals=14,new_axes=sum(p['novelty']=='NEW_AXIS' for p in proposals),deaths=dict(collections.Counter(r['first_death'] for r in rows if r.get('first_death'))),admitted=[r['id'] for r in rows if r['status']=='ADMITTED']))
    with (ROOT/'notes/MARATHON100_20261107.md').open('a') as f:f.write('\nStage 1: '+str(len(proposals))+' proposals, '+str(sum(p['novelty']=='NEW_AXIS' for p in proposals))+' scoped new axes. COPYCORE pilot correct '+str(correct)+'/8; '+('binding' if correct>=6 else 'report-only')+'. Full ordered results are in KILL_TABLE1169.\n')
    clock('stage1_complete',admitted=[r['id'] for r in rows if r['status']=='ADMITTED']);checkpoint('stage1 personas fourteen exact proposals and core-qualified admission')
if __name__=='__main__':main()
