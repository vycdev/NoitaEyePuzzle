"""Frozen literal family adapters, opening filters and source re-encryption.

Only new output paths are writable. No historical main, dictionary, saved-game,
private fixture or unknown-key recovery entry point executes.
"""
from __future__ import annotations
import argparse, collections, itertools, json, os, sys, time
from pathlib import Path
import environmental_keys_20261025 as env
import numpy as np
import numba
import dictionary_key_sweep as base
import dictionary_fast_paths as fast
import dictionary_followup_20261024 as xfast
import dictionary_extra_families as ex
import dictionary_legacy_families as leg
import dictionary_purho_families as pur
import dictionary_crc_recipes as crc
import dictionary_spritz as spr
import dictionary_noita_sweep as noita

NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
ALP={'EN27':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ','FI30':'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '}
OLD=env.ROOT/'results/dictionary_key_sweep_20261023'
def setup():
    base.old.GEN=env.GEN/'source_snapshots/card_trick';base.old.cores();base.old.ALPHABETS=ALP;base.old.CANDIDATES={'dictionary':'AMBIDEXTROUSLY'}
base.setup=setup
base.guard=lambda:env.clock('nested literal-engine stage guard')
setup()
MODELS=np.load(OLD/'generated/ngrams.npy')
STATIC=pur.getstatic()
END=0
def guard():
    assert time.time()<env.DEADLINE.timestamp() and (not END or time.monotonic()<END),'stage/wall deadline'
def keys():return env.load('generated/KEYS.json')['keys']
def eye():
    p=env.ROOT/'data/derived/messages.json';raw=p.read_bytes();assert env.sha(raw)==base.old.EYE_SHA
    return {n:json.loads(raw)['messages'][n]['values'] for n in NAMES}
def packet(messages,frame,full=False):
    start={'full':0,'c0_metadata':1,'body16':16,'header16_IV':16,'common_zero':1}[frame]
    limits=[24,24,24,30,30,30,20,20,20]
    rows=[messages[n][start:] if full else messages[n][start:start+lim] for n,lim in zip(NAMES,limits)]
    lens=np.array(list(map(len,rows)),np.int64);wire=np.zeros((9,max(lens)),np.int64)
    for j,row in enumerate(rows):wire[j,:len(row)]=row
    prev=np.array([messages[n][start-1] if start and frame!='common_zero' else 0 for n in NAMES],np.int64)
    headers=np.array([messages[n][:16] for n in NAMES],np.int64)
    return wire,lens,prev,headers
def jobs():
    rows=[]
    cfgs=base.load('generated/CONFIGS.json');assert len(cfgs)==1104
    cfgs += [dict(c,frame='full',id=c['id']+'F') for c in cfgs if c['frame']=='c0_metadata']
    for c in cfgs:rows.append(dict(kind='main',family=c['family'],frame=c['frame'],cfg=c,id=c['id']))
    for r in base.load('EXTRA_PROTOCOL.json')['records']:
        for f in r['frames']:rows.append(dict(kind='extra',family=r['family'],op=r['op'],m=r['m'],variant=r['variant'],frame=f))
    for r in base.load('LEGACY_PROTOCOL.json')['records']:
        for f in r['frames']:rows.append(dict(kind='legacy',family=r['family'],op=r['op'],variant=r['variant'],frame=f))
    for op in range(10):
        for m,pal,f in itertools.product((27,30),(0,1),('c0_metadata','body16')):rows.append(dict(kind='purho',family='purho_'+pur.FAMILIES[op],op=op,m=m,pal=pal,frame=f))
    for op,var,f in itertools.product((8,9),(1,2,3),('c0_metadata','body16')):rows.append(dict(kind='legacy',family=leg.NAMES[op]+'_recipe'+str(var),op=op,variant=var,frame=f))
    for m,f in itertools.product((27,30),('c0_metadata','body16','common_zero')):rows.append(dict(kind='spritz',family='spritz',m=m,frame=f))
    for i,r in enumerate(rows):r['job_id']=f'J{i+1:04d}'
    return rows
def eligible(job,ks):
    if job['kind']=='purho' and job['op'] in (8,9):return [k for k in ks if all(c in pur.old.KEY_ALPHABET for c in k['key'])]
    if job['kind']=='legacy' and job['op'] in (2,4,6):return [k for k in ks if set(k['key'])<=set(ex.P82)]
    return ks
def screen(job,ks,messages,target=-1e101):
    wire,lens,prev,headers=packet(messages,job['frame']);flat,offs=base.pack([k['key'] for k in ks]);kind=job['kind']
    if kind=='main':
        cfg=np.array(job['cfg']['vector'],np.int64)
        if cfg[0]==2:
            top,above,equal,passing=xfast.screen(flat,offs,cfg,wire,lens,prev,MODELS,target)
            return top,above,equal,len(ks),passing
        return fast.screen(flat,offs,cfg,wire,lens,prev,MODELS,target)
    if kind=='extra':return ex.extscreen(flat,offs,job['op'],job['m'],job['variant'],wire,lens,prev,MODELS,target)
    if kind=='legacy':return leg.lscreen(flat,offs,job['op'],job['variant'],wire,lens,prev,headers,MODELS,target)
    if kind=='purho':
        if job['op'] in (8,9):return noita.solscreen(flat,offs,job['op'],job['m'],job['pal'],wire,lens,prev,MODELS,STATIC,target)
        return pur.screen(flat,offs,job['op'],job['m'],job['pal'],wire,lens,prev,MODELS,STATIC,target)
    return spr.screen(flat,offs,job['m'],wire,lens,prev,MODELS,target)
def literal_spritz(word):
    h=spr.helpers();state=h['Spritz'](83);state.absorb(ord(c)%83 for c in word);state.stop();return h,state
def encrypt(job,key,text,previous=0,header=None):
    kind=job['kind'];op=job.get('op')
    if kind=='main':
        e=base.old.Engine(base.cfgkey(job['cfg'],key));return e.crypt([e.A.index(c) for c in text],False,previous)
    if kind=='extra':return ex.reference(op,key,job['m'],text,previous)
    if kind=='legacy':return crc.reference(op,key,job['variant'],text,previous) if op in (8,9) else leg.reference(op,key,text,previous,False,header)
    if kind=='purho':
        Sol,xc,decks=pur.setup();e=pur.old.Engine(pur.config(op,job['m'],job['pal'],'c0_metadata',key),decks,Sol,xc);return e.crypt([e.A.index(c) for c in text],False,previous)
    A=ALP['EN27' if job['m']==27 else 'FI30'];h,state=literal_spritz(key);return h['encode_ids']([A.index(c) for c in text],state,previous)[0]
def calibration_packet(job,key):
    c=next(c for c in base.load('generated/CONFIGS.json') if c['family']=='cyclic_gak' and c['usage']=='passphrase' and c['alphabet_name']=='EN27' and c['frame']=='c0_metadata')
    _,texts=base.synthetic(c,'AMBIDEXTROUSLY');messages={}
    for n,text in zip(NAMES,texts):
        header=list(range(16));prev=15 if job['frame']=='header16_IV' else 0;skip=0 if job['frame']=='full' else 16 if job['frame'] in ('body16','header16_IV') else 1
        body=text[:len(text)-(15 if job.get('op')==10 and job['kind']=='legacy' else 0)]
        prefix=[] if skip==0 else header if skip==16 else [0]
        # The observed predecessor is part of the declared reset convention.
        if skip==16:prev=header[-1]
        messages[n]=prefix+list(encrypt(job,key,body,prev,header))
    return messages

def calibrate():
    env.clock('literal source controls and artwork-menu ranking calibration before Eye access')
    js=jobs();ks=keys();plant={'id':'CONTROL','key':'AMBIDEXTROUSLY'};reps={}
    for job in js:
        if job['family'] not in reps:
            if job['kind']=='main' and not(job['cfg']['usage']=='passphrase' and job['cfg']['alphabet_name']=='EN27' and job['frame']=='c0_metadata'):continue
            reps[job['family']]=job
    env.save('LITERAL_PROTOCOL.json',dict(created_utc=env.utc(),jobs=js,source_script_pins=[env.pin(env.ROOT/'scripts'/n) for n in ['dictionary_key_sweep.py','dictionary_cipher_core.py','card_trick_key_sweep.py','dictionary_fast_paths.py','dictionary_followup_20261024.py','dictionary_extra_families.py','dictionary_legacy_families.py','dictionary_purho_families.py','dictionary_spritz.py','dictionary_crc_recipes.py']],candidate_file=env.pin(env.GEN/'KEYS.json'),model_file=env.pin(OLD/'generated/ngrams.npy'),opening_lengths=[24,24,24,30,30,30,20,20,20],frames='All1104 historical main variants plus552 full-frame variants; unchanged extra/legacy/physical-card/CRC/Spritz menus.',calibration='Prospective natural-text planted literal ranks first against every artwork key in the eligible source domain, separately by family; ties reported. Existing independent source port controls retained. New binary/ABC/count keys compared to the reference over every supported job before target.',H6='Failed historical language scorer remains ineligible; no uncalibrated target release or gate change.',success='Readable Finnish/English across several complete messages, exact ordinary source re-encryption. Invalid positions retained; scores and isolated words are not success.',unknown_key_fits=0,gate_credit=0))
    records=[]
    for family,job in reps.items():
        guard();historical='spritz_feedback' if family=='spritz' else family
        if '_recipe' in family:historical=leg.NAMES[job['op']]
        oldcal=OLD/('CALIBRATION_'+historical+'.json')
        assert oldcal.exists(),str(oldcal)
        oldrec=json.loads(oldcal.read_bytes());assert oldrec.get('passed'),family
        messages=calibration_packet(job,plant['key']);target=screen(job,[plant],messages)[0][0][0];selected=eligible(job,ks)+[plant]
        top,above,equal,supported,passing=screen(job,selected,messages,target)
        passed=above==0 and equal>0
        rec=dict(family=family,job=job['job_id'],candidate_keys=len(selected)-1,supported=int(supported),planted_key=plant['key'],rank=int(above)+1,tied_top_score_keys=int(equal),complete_opening_keys=int(passing),passed=passed,historical=env.pin(oldcal),gate_credit=0)
        records.append(rec);env.save('CALIBRATION.json',dict(status='IN_PROGRESS',families=records));print('CALIBRATION',family,'rank',int(above)+1,'ties',int(equal),'pass',passed,flush=True)
    # Compare exact encryption and decryption for representative new source domains
    # in every inherited job. Unsupported constructors must remain unsupported.
    controls=collections.Counter();unsupported=collections.Counter();testkeys=['010110100111001011010110','ABACABABACABBA','12 4 19 0 3 7']
    for job in js:
        guard()
        for key in testkeys:
            if not eligible(job,[dict(key=key)]):unsupported[job['family']]+=1;continue
            try:
                header=list(range(16));text='THE EYES RETURN TO THE WORLD';wire=encrypt(job,key,text,37,header)
            except (ValueError,AssertionError,IndexError):
                unsupported[job['family']]+=1;continue
            kind=job['kind'];ko=np.array(list(map(ord,key)),np.int64);data=np.array(wire,np.int64)
            if kind=='main':
                cfg=np.array(job['cfg']['vector'],np.int64);ref=base.old.Engine(base.cfgkey(job['cfg'],key));got,ok=base.core.crypt(data,37,ko,cfg,True);assert ok and ''.join(ref.A[i] for i in got)==text,(job,key)
            elif kind=='extra':got,ok=ex.extcrypt(data,37,ko,job['op'],job['m'],job['variant'],True,False);assert ok and ''.join(map(chr,got))==text,(job,key)
            elif kind=='legacy':got,ok=leg.lcrypt(data,37,ko,job['op'],job['variant'],True,False,header=np.array(header,np.int64));assert ok and ''.join(map(chr,got))==text,(job,key)
            elif kind=='purho':
                A=ALP['EN27' if job['m']==27 else 'FI30']
                if job['op'] in (8,9):
                    w=np.tile(data,(9,1));ln=np.array([len(data)]*9,np.int64);pp=np.array([37]*9,np.int64)
                    score,valid,ok=noita.solscore(ko,job['op'],job['m'],w,ln,pp,MODELS,STATIC);assert ok and valid==9*len(text),(job,key)
                else:
                    got,ok=pur.crypt(data,37,ko,job['op'],job['m'],job['pal'],True,False,STATIC);assert ok and ''.join(A[i] for i in got)==text,(job,key)
            else:
                A=ALP['EN27' if job['m']==27 else 'FI30'];got=spr.crypt(data,37,ko,job['m']);assert ''.join(A[i] for i in got)==text,(job,key)
            controls[job['family']]+=1
    env.save('CALIBRATION.json',dict(status='COMPLETE',families=records,passed_families=sum(r['passed'] for r in records),failed_families=[r['family'] for r in records if not r['passed']],source_comparisons=dict(controls),unsupported_source_constructors=dict(unsupported),gate_credit=0,Eye_reads=0))
    print('SOURCE CONTROLS',sum(controls.values()),'unsupported',sum(unsupported.values()),flush=True)

def run(group):
    env.clock('literal opening screen '+group)
    cal=env.load('CALIBRATION.json');assert cal['status']=='COMPLETE';allowed={r['family'] for r in cal['families'] if r['passed']};ks=keys();messages=eye();recs=[];tops=collections.defaultdict(list)
    # Exact spelling overlap is a disclosure, not silently called new coverage.
    prior=set((OLD/'generated/keys.txt').read_text('utf8').splitlines())|set((OLD/'generated/noita_keys.txt').read_text('utf8').splitlines())
    selected_jobs=[j for j in jobs() if (j['kind']=='main')==(group=='main')];start=time.monotonic()
    oldmenu=set(base.load('RUN_MENU.json')['ids'])|set(base.load('SWEEP_TOTALS.json')['primary_menu_unvisited'])
    previous_passphrases={k['key'] for k in json.loads((env.ROOT/'results/developer_passphrases_20261024/KEYS.json').read_bytes())['keys']}
    for i,job in enumerate(selected_jobs):
        guard()
        if job['family'] not in allowed:
            recs.append(dict(job=job['job_id'],family=job['family'],status='NOT_RELEASED_FAILED_CALIBRATION',nominal=len(ks),supported=0,passing=0));continue
        domain=eligible(job,ks)
        selected=[k for k in domain if not(k['key'] in previous_passphrases or k['key'] in prior and (group!='main' or job['cfg']['id'] in oldmenu))]
        beg=time.monotonic();top,_,_,supported,passing=screen(job,selected,messages)
        rec=dict(job=job['job_id'],family=job['family'],kind=job['kind'],frame=job['frame'],status='COMPLETE',nominal=len(ks),source_domain_rejections=len(ks)-len(domain),historical_exact_skips=len(domain)-len(selected),executed=len(selected),supported=int(supported),unsupported_port=len(selected)-int(supported),passing=int(passing),seconds=time.monotonic()-beg,prior_exact_key_spellings=sum(k['key'] in prior for k in selected))
        recs.append(rec)
        with (env.GEN/('LITERAL_RECEIPTS_'+group+'.jsonl')).open('a',encoding='utf8') as receipt:receipt.write(json.dumps(rec)+'\n')
        for s,k,v in sorted(top,reverse=True)[:4]:tops[job['family']].append(dict(job=job,key_id=selected[k]['id'],key=selected[k]['key'],score=float(s),valid_opening_symbols=int(v)))
        if i%20==0 or passing:print(group,i,len(selected_jobs),job['family'],'seconds',round(time.monotonic()-start,1),'passing',passing,flush=True)
        if passing:env.save('generated/OPENING_SURVIVORS_'+job['job_id']+'.json',dict(job=job,top=sorted(top,reverse=True),keys=selected))
    env.save('generated/LITERAL_TOP_'+group+'.json',{f:sorted(v,key=lambda x:-x['score'])[:12] for f,v in tops.items()})
    env.save('LITERAL_'+group+'.json',dict(status='COMPLETE',utc=env.utc(),seconds=time.monotonic()-start,keys=len(ks),jobs=len(recs),receipts=recs,nominal=sum(r['nominal'] for r in recs),supported=sum(r['supported'] for r in recs),all_openings_valid=sum(r['passing'] for r in recs),gate_credit=0))
    print('COMPLETE',group,'supported',sum(r['supported'] for r in recs),'passing',sum(r['passing'] for r in recs),flush=True)

def inspect():
    env.clock('complete literal diagnostics and ordinary re-encryption')
    messages=eye();records=[];control=collections.Counter()
    for group in ['main','extra']:
        byfam=env.load('generated/LITERAL_TOP_'+group+'.json')
        for family,rs in byfam.items():
            for row in rs[:2]:
                guard();job=row['job'];key=row['key'];ko=np.array(list(map(ord,key)),np.int64);wire,lens,prev,headers=packet(messages,job['frame'],True);kind=job['kind'];out=[]
                if kind=='main':
                    cfg=np.array(job['cfg']['vector'],np.int64);prepared=base.core.initialize(ko,cfg,max(lens));A=''.join(base.CHARS[i] for i in prepared[1])
                else:A=ALP['EN27' if job.get('m',30)==27 else 'FI30']
                for j,n in enumerate(NAMES):
                    data=wire[j,:lens[j]];p=int(prev[j]);header=headers[j]
                    if kind=='main':tok,ok=base.core.crypt_state(data,p,cfg,prepared,True,False);chars=[A[i] if 0<=i<len(A) else None for i in tok]
                    elif kind=='extra':tok,ok=ex.extcrypt(data,p,ko,job['op'],job['m'],job['variant'],True,False);chars=[chr(i) if i>=0 else None for i in tok]
                    elif kind=='legacy':tok,ok=leg.lcrypt(data,p,ko,job['op'],job['variant'],True,False,header=header);chars=[chr(i) if i>=0 else None for i in tok]
                    elif kind=='purho':
                        if job['op'] in (8,9):
                            Sol,xc,decks=pur.setup();ref=pur.old.Engine(pur.config(job['op'],job['m'],job['pal'],'c0_metadata',key),decks,Sol,xc);tok=ref.crypt(data.tolist(),True,p);ok=True;chars=[A[i] if i is not None and 0<=i<len(A) else None for i in tok]
                        else:tok,ok=pur.crypt(data,p,ko,job['op'],job['m'],job['pal'],True,False,STATIC);chars=[A[i] if 0<=i<len(A) else None for i in tok]
                    else:tok=spr.crypt(data,p,ko,job['m']);chars=[A[i] if 0<=i<len(A) else None for i in tok];ok=True
                    assert ok
                    pref=''
                    for ch in chars:
                        if ch not in A:break
                        pref+=ch
                    check=pref
                    if kind=='legacy' and job['op'] in (2,3,4,5):check=check[:len(check)//2*2]
                    encoded=list(encrypt(job,key,check,p,header.tolist()))
                    assert encoded==data[:len(check)].tolist(),(family,job,key,n,check)
                    control['prefix_reencryptions']+=1;control['prefix_characters']+=len(check)
                    out.append(dict(message=n,text=''.join(c if c in A else '�' for c in chars),prefix=pref,matched=len(pref),complete=len(pref)==len(data),reencrypted=len(check)))
                records.append(dict(family=family,key_id=row['key_id'],job=job,score=row['score'],messages=out))
    env.save('generated/LITERAL_DISPLAYS.json',records)
    lines=[]
    for r in records:
        lines.append(r['family']+' '+r['key_id']+' '+r['job']['job_id']+' '+r['job']['frame'])
        for m in r['messages']:lines.append(m['message']+': '+m['text'])
    (env.GEN/'LITERAL_READING.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
    env.save('LITERAL_INSPECTION.json',dict(status='VERIFIED_READING_PENDING',settings=len(records),messages=len(records)*9,source_checks=dict(control),complete_messages=sum(m['complete'] for r in records for m in r['messages']),longest_prefix=max(m['matched'] for r in records for m in r['messages']),selection='Top two opening-score settings in every released family; every complete opening survivor separately retained.',reading_pending=True,gate_credit=0))
    print('INSPECT',len(records),dict(control),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['calibrate','run','inspect']);p.add_argument('--group',choices=['main','extra'],default='main');p.add_argument('--seconds',type=int,default=3300);a=p.parse_args();END=time.monotonic()+a.seconds
    if a.stage=='run':run(a.group)
    else:globals()[a.stage]()
