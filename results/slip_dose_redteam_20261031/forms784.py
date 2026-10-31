print('784_FORMS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from cohort784 import *
def runforms(slot):
    a=read(D/'MAIN_ALLOCATION.json');n=a['reportn'];nn=a['forms_nulln'];folder=G/'forms'/f'part{slot}';folder.mkdir(parents=True,exist_ok=True)
    jobs=[]
    for j in range(n//2):
        i=2*j+slot;res=(i//2)%3 if slot==0 else 3+(i//2)%6;t=784300000+i*9000;t+=(res-t%9)%9;jobs.append(dict(trial=t,index=i))
    write(folder/'jobs.json',jobs);out=folder/'sources_node.jsonl';tag=f'forms{slot}_node'
    if not out.exists():
        with (folder/'node.log').open('wb') as log:
            rc=subprocess.run([str(G/'watch784'),tag,'600',str(D/'nodeexec784.py'),str(D/'forms784.cjs'),str(folder/'jobs.json'),str(out)],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT).returncode
        assert rc==0,('forms_node',rc,(folder/'node.log').read_text()[-1200:])
    ss=[json.loads(l) for l in out.open()];kk=keys([dict(trial=s['trial'],index=s['index'],A=s['A']) for s in ss],folder/'keys')
    counts=Counter();drops=[];start=time.monotonic()
    with (folder/'sources.jsonl').open('x') as sf,(folder/'packets.jsonl').open('x') as pf,(folder/'rows.jsonl').open('x') as rf:
        for j,s in enumerate(ss):
            assert T.no24(s['pt']) is None;assert s['language']==('en' if slot==0 else 'fi')
            # A forms source sees no map, site or detector; these fields are metadata only.
            s.update(w=0,text_kind='FORMS',settling=0,mode='unfenced',source_hash=digest(s['pt']),plan_hash=digest(['781_RECORD_LEMMA_FIELDS','unedited']))
            sf.write(canonical(s)+'\n');drops+=s['dropped']
            for arm in ['Q6_FORMS','K0_FORMS']:
                k=makekey(6,kk[s['trial']]['keys'],s['trial']) if arm=='Q6_FORMS' else kk[s['trial']]['keys']['K0']
                q=packet(s,k,arm,'forms');r=measure(q);r['slip_q']=q['slip_q'];assert not r['doubles'];pf.write(canonical(q)+'\n');rf.write(canonical(r)+'\n');counts[arm]+=1
                if arm=='Q6_FORMS' and j<nn//2:
                    z=T.null780(q);z['slip_q']=6;rz=measure(z);rz['slip_q']=6;pf.write(canonical(z)+'\n');rf.write(canonical(rz)+'\n');counts[z['id']]+=1
            if (j+1)%32==0:pf.flush();rf.flush();sf.flush();heartbeat();write(D/f'FORMS_PROGRESS_PART{slot}.json',{'accepted':j+1,'utc':utc(),'seconds':time.monotonic()-start})
    write(D/f'FORMS_COUNTS_PART{slot}.json',{'n':len(ss),'expected':dict(counts),'actual':dict(counts),'source_drops':drops,'source_failure_fraction':len(drops)/(len(drops)+len(ss)),'no_source_failure_gate':True,'seconds':time.monotonic()-start,'zero_weight':True})
    checkpoint(f'forms_part{slot}',counts=dict(counts),source_drops=len(drops))
if __name__=='__main__':runforms(int(sys.argv[1]))
