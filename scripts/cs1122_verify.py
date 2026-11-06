"""Independent literal card replay, crib checks, exact recount and seed replay."""
from cs1122_eye import *
def replay_record(f,m,ct,key,expected=None):
    f.write(' '.join(map(str,[m['n'],m['A'],m['m'],m['s'],len(m['edges']),len(ct)]))+'\n')
    for e in m['edges']:f.write(' '.join(map(str,e))+'\n')
    f.write(' '.join(map(str,key['inverse_naming']))+'\n'+' '.join(map(str,key['h']))+'\n')
    if expected is None:
        nn=key['inverse_naming'];expected=decode(m,ct,[nn.index(s) for s in range(m['n'])],key['h'])
    assert expected is not None and list(map(len,expected))==list(map(len,ct))
    for row,pt in zip(ct,expected):f.write(str(len(row))+' '+' '.join(map(str,row))+'\n'+str(len(pt))+' '+' '.join(map(str,pt))+'\n')
def verify():
    clock('stage5_verify_before');base=read(R/'PINS1122.json')
    assert read(R/'MEMBERS1122.json')==read(ROOT/'results/kshare2_1119_20261106/MEMBERS1119.json')
    for p in base['files']:assert sha(ROOT/p['path'])==p['sha256'],p['path']
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==base['owner_gate_sha256']
    for name in ['PILOT_FREEZE1122.json','GATE_FREEZE1122.json','FREEZE1122.json']:
        if not (R/name).exists():continue
        freeze=read(R/name)
        for dep in freeze.get('runtime_files',[]):assert sha(ROOT/dep['path'])==dep['sha256']
        for k in ['solver','binary','source_law','selector','scorer','models','selection_adapter','grading_adapter','controller']:
            if k in freeze:assert sha(ROOT/freeze[k]['path'])==freeze[k]['sha256']
    records=[];controls=read(R/'CONTROLS1122.json')
    for row in controls['reduced']:
        m=row['model'];ct=row['packet']
        for k in ['result','crib_off']:
            r=read(ROOT/row[k]['output']['path']);expected=row['keys'] if k=='result' else row['unconstrained_keys'];assert len(expand(m,r,ct))==expected
            for key in r['keys']:
                nn=key['inverse_naming'];pt=decode(m,ct,[nn.index(s) for s in range(m['n'])],key['h']);assert pt is not None
                if k=='result':assert all(p[:len(c)]==c for p,c in zip(pt,row['crib']))
                records.append((m,ct,key))
    for row in controls['supplied_key']:
        a=read(ROOT/row['fixture']['path']);r=read(ROOT/row['result']['output']['path']);records.extend((a['model'],a['ciphertext'],k) for k in r['keys'])
    members={r['uid']:r['model'] for r in read(R/'MEMBERS1122.json')};recounts=[];seeds=[]
    for phase,seedbase in [('pilot',1122250000),('gate',1122450000)]:
        sealname=f'{phase.upper()}_INPUT_SEAL1122.json'
        if not (R/sealname).exists():continue
        selection_seal=read(R/f'{phase.upper()}_SELECTION_SEAL1122.json')
        for selected in selection_seal['plants']+selection_seal['nulls']:assert sha(ROOT/selected['selection']['path'])==selected['selection']['sha256']
        seal=read(R/sealname)
        for category,packet_key in [('plants','cases'),('nulls','nulls')]:
            for chosen in selection_seal[category]:
                data=read(ROOT/chosen['selection']['path']);winner=data['selected']
                if winner:
                    ct=read(ROOT/seal[packet_key][chosen['case']]['packet']['path'])['ciphertext'];records.append((members[winner['uid']],ct,winner['key'],winner['plaintext']))
        outs=output_seal('COMPLETION_OUTPUT_SEAL1122.json' if phase=='pilot' and (R/'COMPLETION_OUTPUT_SEAL1122.json').exists() else f'{phase.upper()}_OUTPUT_SEAL1122.json')
        for row in outs['rows']:
            m=members[row['uid']];r=read(ROOT/row['result']['output']['path']);ct=read(ROOT/seal['nulls' if row['kind']=='null' else 'cases'][row['case']]['packet']['path'])['ciphertext']
            for k in ['input','output']:assert sha(ROOT/row['result'][k]['path'])==row['result'][k]['sha256']
            count=exact_keys(m,ct,r);prof=r['profile'];assert sum(p['visited'] for p in prof)==r['nodes'];assert sum(p['legal']-p['naming_branches']-p['map_branches'] for p in prof)==r['canonical_leaves']
            if r['status'] in ['COMPLETE','EMPTY']:assert sum(p['children'] for p in prof)==r['nodes']-1
            if phase=='pilot':
                inp=read(ROOT/seal['cases'][row['case']]['crib_inputs'][str(row['rung'])]['path']);crib=inp['true_crib'] if row['kind']=='true' else inp[row['kind']][row['crib_index']]['crib']
            else:crib=read(ROOT/seal['nulls' if row['kind']=='null' else 'cases'][row['case']]['packet']['path'])['crib']
            for key in r['keys']:
                nn=key['inverse_naming'];pt=decode(m,ct,[nn.index(s) for s in range(m['n'])],key['h']);assert pt is not None and all(p[:len(c)]==c for p,c in zip(pt,crib));records.append((m,ct,key))
            recounts.append(dict(phase=phase,rung=row['rung'],kind=row['kind'],case=row['case'],crib_index=row['crib_index'],uid=row['uid'],status=r['status'],complete_key_count=count if r['status'] in ['COMPLETE','EMPTY'] else None,found_key_lower_bound=count))
        for i,packet in enumerate(seal['cases']):
            clock('stage5_seed_before',phase=phase,case=i);a=read(ROOT/packet['answer']['path']);book=a['books'][0];source=(G/f'books/A27_{book}.txt').read_text()
            for b in range(9):
                pos=0;chars=''
                for w in sorted((w for w in a['source']['windows'] if w['body']==b),key=lambda w:w['body_start']):
                    assert w['body_start']==pos and w['book']==book;chars+=source[w['offset']:w['offset']+w['length']];pos+=w['length']
                assert pos==L[b] and chars==''.join(ABC[x] for x in a['plaintext'][b])
            rebuild=fragmented(a['model'],a['seed'],[book]);rebuild['member_uid']=random.Random(a['seed']).choice(IDS if phase=='pilot' else read(R/'GATE_FREEZE1122.json')['members']);assert (json.dumps(rebuild,indent=2,sort_keys=True)+'\n').encode()==(ROOT/packet['answer']['path']).read_bytes()
            ct,cert=strict_null(rebuild['ciphertext'],seedbase+i);null=read(ROOT/seal['nulls'][i]['packet']['path']);assert ct==null['ciphertext'] and json.dumps(cert,sort_keys=True)==json.dumps(null['certificate'],sort_keys=True)
            records.append((a['model'],a['ciphertext'],dict(inverse_naming=inverse(a['naming']),h=a['h']),a['plaintext']));seeds.append(dict(phase=phase,case=i,plant_exact=True,null_exact=True,history_exact=True,characters=sum(L)))
    if (R/'EYE_OUTPUT_SEAL1122.json').exists():
        f=read(R/'FREEZE1122.json');assert read(R/'GATE1122.json')['passed'];outs=output_seal('EYE_OUTPUT_SEAL1122.json');menus=read(ROOT/f['menu']['path']);seal=read(R/'EYE_INPUT_SEAL1122.json');parent=read(ROOT/seal['parent']['path'])['ciphertext'];parents=[parent]+[read(ROOT/p['packet']['path'])['ciphertext'] for p in seal['nulls']]
        for row in outs['rows']:
            m=members[row['uid']];ct=parents[row['parent']];r=read(ROOT/row['output']['path']);count=exact_keys(m,ct,r);assert count==row['found_key_lower_bound'];crib=menus[row['kind']][row['crib_index']]['crib']
            for k in ['input','output']:assert sha(ROOT/row[k]['path'])==row[k]['sha256']
            for key in r['keys']:
                nn=key['inverse_naming'];pt=decode(m,ct,[nn.index(s) for s in range(m['n'])],key['h']);assert pt is not None and all(p[:len(c)]==c for p,c in zip(pt,crib));records.append((m,ct,key))
            for review in row['review']:
                reported=read(ROOT/review['result']['path']);records.append((m,ct,reported['key'],reported['plaintext']))
        for i,null in enumerate(seal['nulls']):
            ct,cert=strict_null(parent,1122300000+i);old=read(ROOT/null['packet']['path']);assert ct==old['ciphertext'] and json.dumps(cert,sort_keys=True)==json.dumps(old['certificate'],sort_keys=True);seeds.append(dict(phase='Eye_null',case=i,null_exact=True,history_exact=True,characters=sum(L)))
    inp=G/'literal_replay.txt'
    with inp.open('w') as f:
        f.write(str(len(records))+'\n')
        for record in records:replay_record(f,*record)
    subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/cs1122_literal.cpp'),'-o',str(G/'literal')],check=True);replay=json.loads(subprocess.check_output([str(G/'literal'),str(inp)],text=True))
    write(R/'INDEPENDENT_REPLAY1122.json',dict(**replay,input=pin(inp),source=pin(ROOT/'scripts/cs1122_literal.cpp'),binary=pin(G/'literal'),scope='Every reported reduced, supplied-key, pilot, gate and Eye key representative, plus all true planted keys. Independent literal swap-then-rotate arrays; no circuit code. Independent plaintext equality is checked against every reported selected text and planted source. Python also checks every supplied crib.'))
    p=G/'final_recounts.json';write(p,dict(rows=recounts));write(R/'FINAL_RECOUNT1122.json',dict(status='PASS',calls=len(recounts),output=pin(p),method='Exact integer unused-name factorial and unused-letter map product; all complete sets and capped lower bounds.'))
    write(R/'SEED_REPLAY1122.json',dict(status='PASS',rows=seeds,source_provenance_exact=True,new_draws=0))
    clock('stage5_verify_complete',keys=replay['keys'],characters=replay['characters'],seed_histories=len(seeds))
if __name__=='__main__':verify()
