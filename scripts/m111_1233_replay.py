"""Seed replay of the completed synthetic admissions, without new fitting."""
from m111_1233_late_models import *

def freeze():
    setup();clock('seed_replay_freeze')
    dump('SEED_REPLAY_FREEZE1233',dict(utc=utc(),code=pin(Path(__file__)),scope='Regenerate every one of the12400completed admission plants from its recorded seed. Compare full source answer packet and exact ciphertext to preserved files. Independent scalar encoder checks first and last case of every200casecohort. No new plants, no null grading, no model selection or actual-input access.',banks=['initial12','identity12','fullorbit12','correctbridge12','late14'],wait='After other native children are reaped; one serial numerical worker.'))
    checkpoint('closeout freeze complete synthetic admission seed replay')

def main():
    setup();pushed('SEED_REPLAY_FREEZE1233');clock('seed_replay_start');active={}
    for line in(R/'CHILDREN1233.jsonl').read_text().splitlines():
        r=json.loads(line)
        if r['action']=='launch':active[r['pid']]=r
        else:active.pop(r['pid'],None)
    assert not active
    banks=[('initial',designs(),1233001000000,lambda d,s:source(d,'EN',s),lambda d,p:encode_latent(d,p['key'],p['sigma'],p['latent']),lambda d,p:replay(d,p['key'],p['sigma'],p['plaintext'])),('identity',designs2(),1233007000000,lambda d,s:source2(d,'EN',s),lambda d,p:encode2(d,p['key'],p['sigma'],p['latent']),lambda d,p:replay2(d,p['key'],p['sigma'],p['plaintext'])),('fullorbit',designs3(),1233007800000,lambda d,s:source3(d,'EN',s),lambda d,p:encode3(d,p['key'],p['sigma'],p['latent']),lambda d,p:replay3(d,p['key'],p['sigma'],p['plaintext'])),('bridge',bridge_designs(),1233009800000,bridge_source,lambda d,p:bridge_encode(d,p['sigma'],p['latent']),lambda d,p:bridge_replay(d,0,p['sigma'],p['plaintext'])),('late',late_designs(),1233005100000,late_source,lambda d,p:bridge_encode(d,p['sigma'],p['latent']),lambda d,p:late_replay(d,0,p['sigma'],p['plaintext']))]
    rows=[];total=0;scalar=0
    for bank,ds,base,factory,emit,independent in banks:
        for d in ds:
            for j in range(200):
                if j%50==0:clock('seed_replay_'+bank);disk('seed_replay',False)
                seed=base+d['index']*1000+j;p=factory(d,seed);tag=d['name']+'_'+str(j);old=read(G/'answers'/(tag+'.json'));inp=read(G/'inputs'/(tag+'.json'));ct=emit(d,p)
                assert p==old,(bank,tag,'ANSWER_SEED_REPLAY');assert ct==inp.get('ct',inp.get('ciphertext')),(bank,tag,'CIPHER_SEED_REPLAY')
                if j in(0,199):assert independent(d,p)==ct;scalar+=1
                total+=1
            rows.append(dict(bank=bank,design=d['name'],cases=200,answer_seed_replay=True,ciphertext_seed_replay=True));print('SEED_REPLAY',bank,d['name'],total,flush=True)
    dump('SEED_REPLAY1233',dict(utc=utc(),rows=rows,cases=total,characters=total*1027,independent_scalar_cases=scalar,independent_scalar_characters=scalar*1027,actual_input_reads=0,owner_gate_credit=0));checkpoint('closeout all12400synthetic admission seeds replay exactly')

if __name__=='__main__':globals()[sys.argv[1]]()
