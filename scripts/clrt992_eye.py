"""Only the pushed, pre-priced independent frozen Eye replay."""
from clrt992_gate import *
from clrt992_nulls import null904,framed,LIB

def guard():
    now=datetime.datetime.now(datetime.timezone.utc)
    assert (now-START).total_seconds()+60<180*60,'STAGE3_TIME_LIMIT'
    calls=[json.loads(s) for s in (G/'CALLS992.jsonl').read_text().splitlines()]
    assert sum(x['wall_seconds'] for x in calls)+60<200*60,'MACHINE_TIME_LIMIT'

def mismatch(name,w,c,crib):
    """A legal key is a disagreement with984's exhaustive zero.

    Save first, then run the permitted original engine as a black box. The
    historical format comes from serialized packets, not production code.
    """
    text=decode(c,w['keyword'],w['q'])
    write(R/'DISAGREEMENT992.json',dict(verdict='REPLAY_DISAGREES',name=name,witness=w,verdict984='HELD',verdict991='HELD',independent_physical_replay=True))
    write(G/'candidate_text992.json',text)
    # Physical984 checker code is explicitly permitted for witness checking.
    import importlib.util
    p=ROOT/'scripts/lfnm984_physical.py'
    spec=importlib.util.spec_from_file_location('physical984',p)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    count=module.replay(w['keyword'],w['q'],text,c)
    checks=[]
    for fixed in [False,True]:
        data=[83,27,len(c),27,60,100000,0,0,-1]
        for k in range(4):
            domain=[w['keyword'][k]] if fixed else list(range(27))
            data += [len(domain),*domain]
        data += w['q'] if fixed else [-1]*83
        for body,known in zip(c,crib):data += [len(body),len(known),*body,*known]
        ip=G/f'{name}_original_fixed{int(fixed)}.in';op=ip.with_suffix('.jsonl')
        ip.write_text(' '.join(map(str,data))+'\n')
        with ip.open() as src,op.open('w') as dst:
            subprocess.run([str(S981/'engine')],stdin=src,stdout=dst,check=True,timeout=80)
        original=[json.loads(s) for s in op.read_text().splitlines()]
        matches=[z for z in original if z.get('q')==w['q'] and z.get('w')==w['keyword']]
        checks.append(dict(fixed_key=fixed,matched_witness=bool(matches),output_sha256=sha(op),summary=original[-1]))
    write(R/'WITNESS_RECHECK992.json',dict(name=name,physical984_characters=count,independent_encrypter=True,original_black_box=checks))
    # Return control to the executor for direct reading and Tier2 decision.
    # The exact candidate text stays repository-local until that decision.
    raise RuntimeError('REPLAY_DISAGREES: physical checks and original black-box replay saved; inspect candidate_text992.json immediately')

def main():
    checkpoint('stage3_before_eye_access')
    assert read(R/'GATE_RESULT992.json')['passed']
    f=read(R/'REPLAY_FREEZE992.json');assert sha(G/'engine')==f['engine_sha256']
    proof=read(R/'FREEZE_PUSHED992.json')
    subprocess.run(['git','merge-base','--is-ancestor',proof['commit'],'origin/main'],check=True)
    committed=subprocess.check_output(['git','show',proof['commit']+':results/cl_fn_redteam_992_20261104/REPLAY992.md'])
    assert committed==(R/'REPLAY992.md').read_bytes()
    packet=SOURCE/'c1k1_eye_run_20261102/generated/EYE_INPUT.json'
    assert sha(packet)=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
    write(R/'EYE_ACCESS992.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),packet_sha256=sha(packet),freeze_commit=proof['commit'],prior_all_nine_geometry_known=True))
    parent=read(packet)['ciphertext'];framed(parent)
    real=menu(REAL);decoy=menu(DECOY);certificates=[];all_calls=[]
    for i in range(4):
        guard();null,cert=null904(parent,992900000+i)
        np=G/f'eye_null{i}.json';write(np,dict(ciphertext=null));cert['packet_sha256']=sha(np);certificates.append(cert)
        write(R/'EYE_NULL_CERTIFICATES992.json',certificates)
        for j in f['null_indices']:
            guard();name=f's3_null{i}_m{j:04d}'
            w,s=solve(name,null,prefixes(real[j]),cap=60);all_calls.append(s)
            if w:mismatch(name,w[0],null,prefixes(real[j]))
        print('null completed',i,flush=True)
        checkpoint('stage3_null_complete',null=i,calls=len(all_calls))
    write(R/'EYE_NULL_OUTPUT_SEAL992.json',dict(calls=[{'name':x['name'],'sha256':x['output_sha256']} for x in all_calls]))
    for kind,entries,indices in [('real',real,f['real_indices']),('decoy',decoy,f['decoy_indices'])]:
        for j in indices:
            guard();name=f's3_{kind}_m{j:04d}'
            w,s=solve(name,parent,prefixes(entries[j]),cap=60);all_calls.append(s)
            if w:mismatch(name,w[0],parent,prefixes(entries[j]))
            if (j+1)%100==0: print('Eye progress',kind,j+1,flush=True)
    caps=sum(x['status']=='UNKNOWN' for x in all_calls)
    result=dict(verdict='REPLAY_UNRESOLVED' if caps else 'REPLAY_AGREES',choice=f['choice'],real_entries=len(f['real_indices']),decoy_entries=len(f['decoy_indices']),null_parents=4,null_entries_each=len(f['null_indices']),calls=len(all_calls),keys=0,caps=caps,readable=False,seconds=sum(x['wall_seconds'] for x in all_calls),scope='Independent frozen menu replay only, no full-family exclusion')
    write(R/'EYE_OUTPUT_SEAL992.json',dict(calls=[{'name':x['name'],'sha256':x['output_sha256']} for x in all_calls]))
    write(R/'EYE_RESULT992.json',result)
    checkpoint('stage3_complete',**result)

if __name__=='__main__':main()
