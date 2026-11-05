"""Independent scalar Python probabilities from serialized count assets."""
from gp1040_common import *
import mmap,struct,numpy as np
def verify():
    clock('independent_prior_verification_start');receipt=read(R/'PRIORS1040.json');checks=[]
    for desc in receipt['heldout']:
        a=desc['A'];path=Path(next(z['model']['path']for z in receipt['models']if z['A']==a));handle=path.open('rb');m=mmap.mmap(handle.fileno(),0,access=mmap.ACCESS_READ)
        actual_a,n=struct.unpack_from('<iQ',m,0);assert actual_a==a;chars={};pos=12
        for _ in range(n):
            key=struct.unpack_from('<Q',m,pos)[0];chars[key]=pos+8;pos+=136
        nw=struct.unpack_from('<Q',m,pos)[0];pos+=8;words={}
        for _ in range(nw):
            ln=struct.unpack_from('<I',m,pos)[0];pos+=4;key=m[pos:pos+ln].decode();pos+=ln;words[key]=pos;pos+=128
        assert pos==len(m);stats={}
        def count(offset,c):
            if offset not in stats:
                vals=struct.unpack_from('<32I',m,offset)[:a];stats[offset]=(sum(vals),sum(v>0 for v in vals))
            total,types=stats[offset];return struct.unpack_from('<I',m,offset+4*c)[0],total,types
        def probability(prefix,c):
            cc,total,_=count(chars[1],c);p=(cc+.1)/(total+.1*a)
            hist=([a]if len(prefix)<8 else[])+[ord(z)-97 for z in prefix];hist=hist[-8:]
            for length in range(1,len(hist)+1):
                key=1
                for z in hist[-length:]:key=32*key+z
                if key not in chars:continue
                cc,total,types=count(chars[key],c)
                if total:p=(max(cc-.75,0)+.75*types*p)/total
            sep=prefix.rfind(chr(97+a-1));part=prefix[sep+1:];prev='^'if sep<0 else prefix[:sep].split(chr(97+a-1))[-1]
            wp=p
            for key in ['*|'+part,prev+'|'+part]:
                if key not in words:continue
                cc,total,_=count(words[key],c)
                if total:wp=(cc+10*wp)/(total+10)
            return -math.log2(p),-math.log2(.7*p+.3*wp)
        text=Path(desc['heldout']['path']).read_text().splitlines();native=[json.loads(s)for s in Path(desc['scores']['path']).read_text().splitlines()];assert len(text)==len(native)==desc['starts']
        longloss=[];wordloss=[];maxerr=0
        baseline=np.memmap(H13/f'generated/models/A{a}_order5.bin',dtype='<f4',mode='r');base=[]
        for line,expected in zip(text,native):
            ll=[];wl=[];bl=[]
            for i,ch in enumerate(line):
                c=ord(ch)-97;p,q=probability(line[:i],c);maxerr=max(maxerr,abs(p-expected[i][0]),abs(q-expected[i][1]));ll.append(p);wl.append(q)
                n=min(5,i+1);index=0
                for z in line[i-n+1:i+1]:index=a*index+ord(z)-97
                bl.append(-float(baseline[sum(a**k for k in range(1,n))+index])/math.log(2))
            longloss.append(ll);wordloss.append(wl);base.append(bl)
        arrays=[np.asarray(base),np.asarray(longloss),np.asarray(wordloss)]
        for row in desc['per_first_n']:
            n=row['first_characters']
            for arr,key in zip(arrays,['order5_bits','P_LONG_bits','P_WORD_bits']):assert abs(float(arr[:,:n].mean())-row[key])<1e-12
        assert maxerr<1e-12
        checks.append(dict(A=a,starts=len(text),characters=sum(map(len,text)),max_per_character_error_bits=maxerr,all_32_cumulative_loss_rows_agree=True,gain_first12_bits=desc['gain_first12_bits'],passes=desc['passes'],model=pin(path)))
        m.close();handle.close()
    assert receipt['stage3_admitted']==all(r['passes']for r in checks)
    res=read(R/'RESERVATIONS1040.json');train=set(res['training_ids']);held=set(res['heldout_ids']);plants=set(res['plant_ids']);pilot=set(res['pilot_ids'])
    assert not train&(held|plants|pilot)and not held&(plants|pilot)
    assert not(train|held)&set(read(G/'freshness_INITIAL.json')['ids'])
    write(R/'PRIOR_VERIFICATION1040.json',dict(status='PASS',checks=checks,training_heldout_plants_disjoint=True,all_new_training_and_heldout_ids_absent_from_initial_inventory=True,gate_verdict=receipt['status'],growth_calls=0,scope='Independent scalar Python likelihoods from count assets, including all heldout first1..32loss tables and exact order5 baseline; no prior refit or parameter selection.'))
    clock('independent_prior_verification_complete')
if __name__=='__main__':verify()
