"""Same-seed verification only; no solver call, redraw or new power cases."""
from m78_1038_models import *
from m78_1038_physical import physical,geometry
from m78_1038_sources import plant_text
from m78_1038_nulls import null
from m78_1038_recount import parse_packets
import argparse
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);args=parser.parse_args()
    dest=(ROOT/args.output).resolve();assert dest.is_relative_to(G)and not dest.exists();dest.mkdir(parents=True)
    clock('close_regeneration_before');table_receipts=[]
    for p in sorted((G/'tables').glob('*.actions')):
        if p.name.startswith('PHYSICAL_'):continue
        model,ns,as_,variant=p.stem.split('_',3);n=int(ns[1:]);a=int(as_[1:]);data=bytearray()
        for x,k,z in itertools.product(range(a),repeat=3):
            row=list(pull(model,n,a,x,k,(z+1)%a if variant=='swapped_letters'else z,variant))
            if variant=='inverse_pull':row=[row.index(i)for i in range(n)]
            if variant=='identity_zero'and(z+k)%a==0:row=list(range(n))
            data.extend(row)
        assert bytes(data)==p.read_bytes();out=dest/p.name;out.write_bytes(data);table_receipts.append(pin(out))
    answers={};nulljobs={};source_cases=0
    for mi,m in enumerate(KEPT):
        for kind,sourcebase,keybase in [('truth',1038110000,1038120000),('pilot',1038200000,1038210000)]:
            for j,bid in enumerate([56600,56601,56600,56601]):
                text,meta=plant_text(bid,27,sourcebase+100*mi+j);rng=random.Random(keybase+100*mi+j);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q)
                ct=physical(m,83,27,w,q,text=text)[1];ans=dict(w=w,q=q,text=text,ct=ct,source=meta)
                if kind=='pilot':ans['model']=m
                old=G/f'answers/{kind}_{m}_{j}.json';assert ans==read(old);write(dest/old.name,ans);answers[kind,m,j]=ans;source_cases+=1
                if kind=='pilot':
                    for i in range(4):
                        child,cert=null(ct,1038220000+100*mi+4*j+i);old=read(G/f'inputs/pilot_{m}_{j}_null{i}.json')
                        assert child==old['ciphertext']and cert==old['certificate'];nulljobs[m,j,i]=child
    calls=[json.loads(s)for s in(G/'CALLS1038.jsonl').read_text().splitlines()];verified=[]
    # Recreate normal and fault tiny input packets, including recoding faults,
    # from the declared random seeds rather than the saved input payload.
    tiny={}
    for mi,m in enumerate(KEPT):
        packets=[];texts=[]
        for j in range(12):
            rng=random.Random(1038100000+100*mi+j);w=[rng.randrange(3),rng.randrange(3),0,0];q=list(range(7));rng.shuffle(q);text=[[rng.randrange(3)for _ in range(6+b)]for b in range(3)]
            ct=physical(m,7,3,w,q,text=text)[1]
            if j%4==3:ct[-1][-1]=(ct[-1][-1]+1)%7
            packets.append(packet(ct,recode(m,text,3),3,7));texts.append(text)
        tiny[m]=(packets,texts)
    parent=read(G/'EYE_INPUT1038.json')['ciphertext'];eye_nulls=[]
    with (dest/'EYE_NULLS1038.jsonl').open('w')as f:
        saved=iter((G/'EYE_NULLS1038.jsonl').read_text().splitlines())
        for j in range(1534):
            child,cert=null(parent,1038900000+4*j);old=json.loads(next(saved));assert child==old['ciphertext']and cert==old['certificate']
            f.write(json.dumps(dict(entry=j,ciphertext=child,certificate=cert),separators=(',',':'))+'\n');eye_nulls.append(child)
    assert sha(dest/'EYE_NULLS1038.jsonl')==sha(G/'EYE_NULLS1038.jsonl')
    control=read(R/'CONTROLS1038.json');census=read(R/'CENSUS1038.json')
    for c in calls:
        name,m=c['name'],c['model'];packets=None
        if name.startswith('truth_'):
            packets=[packet(answers['truth',m,j]['ct'],crib(m,answers['truth',m,j]['text']))for j in range(4)]
        elif name.startswith('pilot_'):
            if name.startswith('pilot_independent_'):parentmodel=name.removeprefix('pilot_independent_');config=parentmodel
            else:parentmodel,config=name.removeprefix('pilot_').split('_as_')
            order=[(j,'null',i)for j in range(4)for i in range(4)]+[(j,'plant',None)for j in range(4)]
            packets=[packet(nulljobs[parentmodel,j,i]if kind=='null'else answers['pilot',parentmodel,j]['ct'],crib(config,answers['pilot',parentmodel,j]['text']))for j,kind,i in order]
        elif name.startswith('census_'):
            kind=name.rsplit('_',1)[1];menu=read(G/f'MENU_{m}1038.json');packets=[packet(eye_nulls[e['entry']]if kind=='null'else parent,e['crib'])for e in menu]
        elif name.startswith('physical_census_'):
            rc=next(v for v in census['rechecks']if v['candidate']==m);menu=read(G/f'MENU_{m}1038.json');packets=[packet(parent if s['kind']=='eye'else eye_nulls[s['entry']],menu[s['entry']]['crib'])for s in rc['selection']]
        elif name.startswith(('brute_','tiny_','fault_brute_')):packets=tiny[m][0]
        elif name.startswith('fault_'):
            fault=next(f for f in control['faults']if f['model']==m and f['census']['name']==name);packets=[tiny[m][0][fault['case']]]
        elif name.startswith('recode_'):
            brute=name.startswith('recode_brute_');prefix='recode_brute_'if brute else'recode_';faultname=name.removeprefix(prefix).removeprefix(m+'_');ps,ts=tiny[m];bad=[]
            for p,text in zip(ps,ts):
                if faultname=='other_recurrence':cr=recode('RUNSUM'if m=='PAIRDIFF'else'PAIRDIFF',text,3)
                elif faultname=='primer_one':
                    cr=recode(m,text,3)
                    for row in cr:
                        if m=='PAIRDIFF':row[0]=(row[0]-1)%3
                        else:row[:]=[(v+1)%3 for v in row]
                else:
                    flat=recode(m,[sum(text,[])],3)[0];at=0;cr=[]
                    for row in text:cr.append(flat[at:at+len(row)]);at+=len(row)
                bad.append(dict(p,cr=cr))
            if brute:packets=bad
            else:
                fault=next(f for f in control['recoding_faults']if f['model']==m and f['census']['name']==name);packets=[bad[fault['case']]]
        assert packets is not None,name
        encoded=''.join(encode(p)for p in packets);assert encoded==Path(c['input']['path']).read_text(),name
        out=dest/Path(c['input']['path']).name;out.write_text(encoded);verified.append(dict(name=name,input=pin(out)))
    write(R/'REGENERATION1038.json',dict(status='PASS',output=str(dest),normal_and_fault_tables=len(table_receipts),source_key_cases=source_cases,synthetic_null_replays=64,Eye_null_replays=1534,input_files=len(verified),input_packets=sum(c['packets']for c in calls),solver_calls=0,new_power_cases=0,tables=table_receipts,inputs=verified,Eye_null_bulk=pin(dest/'EYE_NULLS1038.jsonl'),scope='Same frozen seeds and protocols. Reproduces all92native input files,all32synthetic supplied-key packets,all normal/fault pull tables and1598nulls. Physical tables were independently rebuilt and compared in controls. No new Eye test, fitted key or source draw.'))
    clock('close_regeneration_complete',input_files=len(verified),sources=source_cases,nulls=1598)
if __name__=='__main__':main()
