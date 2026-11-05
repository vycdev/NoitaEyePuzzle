from rt1065_controls import *
def powered():
    clock('stage1_powered_negative_start')
    write(R/'POWERED_CONTROL_FREEZE1065.json',dict(before_outputs=True,seeds=[1065030000+i for i in range(3)],law='Additive deterministic known-obstruction fixtures after original three random S83 plants were insensitive. Preserve original0/3 result. Each system contains C83 and a transposition and hence generates S83. Controlled copied source uses identity actions and relative state P that fixes81,82 and moves the other81 sites; frozen detector must see both fixed labels and a moved label. These artificial positive-power fixtures do not estimate detector false-window rates.'))
    rows=[]
    for k in range(3):
        rng=random.Random(1065030000+k);p=list(range(83));order=list(range(81));rng.shuffle(order)
        for a,b in zip(order,order[1:]+order[:1]):p[a]=b
        t=list(range(83));t[0],t[82]=t[82],t[0];actions=[[(x+1)%83 for x in range(83)],p,t]+[list(range(83)) for _ in range(24)]
        bank=list(range(27));bank[3],bank[4]=81,82;reset=list(range(83))
        text=[[3 for _ in range(n)] for n in L]
        span=list(range(3,27))+list(range(3,13))
        # Distinct one-command prefixes enter identity versus P. Other cells
        # are deterministic source tokens; no fixture is a recovered Eye text.
        for j,row in enumerate(text):
            row[:]=[rng.randrange(3,27) for _ in row]
            if j==1:row[0]=1
        text[0][32:66]=span;text[1][33:67]=span
        cipher,states=encode(actions,bank,reset,text);hits=independent_detect(cipher);assert hits==frozen_detect(cipher)
        cert=word(getmaps(hits),1);assert cert
        true=true_hits(hits,text);assert any(word(getmaps([h]),1) for h in true)
        rows.append(dict(seed=1065030000+k,detected=len(hits),true_windows=len(true),wrong_affine_refuted=True,wrong_dihedral_refuted=True,certificate=cert,packet=pin_save(f'powered/plant{k}.json',dict(ciphertext=cipher,plaintext=text,actions=actions,bank=bank,detected=hits))))
        print('powered',k,'PASS',flush=True)
    write(R/'POWERED_CONTROLS1065.json',dict(rows=rows,passed=3,total=3,original_random_s83_power='0/3; retained, not regraded'))
    clock('stage1_powered_negative_checkpoint')
def matched():
    clock('stage2_matched_null_start');old=read(R/'DETECTOR_RATE1065.json');rows=[]
    write(R/'MATCHED_NULL_FREEZE1065.json',dict(before_outputs=True,seeds=[1065220000+i for i in range(8)],law='Additive stronger matched null: each prose plant retains its exact per-body plaintext histogram, full opening tree and fork values, same machine/key, same lengths and universal no-double rule. Shuffle each body after its largest opening fork+1; no body/key redraw; common random ciphertext label permutation. This preserves source unigram counts but destroys post-opening copies. Initial uniform-source null receipts remain preserved.'))
    from m82_1061_models import action as old_action
    for k,row in enumerate(old['rows']):
        plant=read(ROOT/row['input']['path']);text=plant['plaintext'];rng=random.Random(1065220000+k);null=[]
        for j,body in enumerate(text):
            cut=max(opening(min(i,j),max(i,j)) for i in range(9) if i!=j)+1
            tail=body[cut:];rng.shuffle(tail);null.append(body[:cut]+tail)
        assert all(collections.Counter(a)==collections.Counter(b) for a,b in zip(text,null))
        assert all(lcp(null[i],null[j])==opening(i,j) for i,j in itertools.combinations(range(9),2))
        actions=[old_action(row['model'],row['key'],a) for a in range(27)];reset=[(i+row['key'][2])%83 for i in range(83)]
        cipher,_=encode(actions,[3*a for a in range(27)],reset,null);pi=list(range(83));rng.shuffle(pi);cipher=[[pi[x] for x in b] for b in cipher]
        hits=independent_detect(cipher);assert hits==frozen_detect(cipher);true=true_hits(hits,null)
        assert not any(a==b for b in cipher for a,b in zip(b,b[1:]))
        rows.append(dict(model=row['model'],seed=1065220000+k,detected=len(hits),false=len(hits)-len(true),true=len(true),packet=pin_save(f'rate/matched_null{k}.json',dict(ciphertext=cipher,plaintext=null,detected=hits))))
    # Recount whole-window mismatches and longest true runs, no detector retuning.
    detail=[]
    for k,row in enumerate(old['rows']):
        plant=read(ROOT/row['input']['path']);text=plant['plaintext']
        for h in plant['detected']:
            same=[a==b for a,b in zip(text[h['i']][h['s']:h['t']],text[h['j']][h['u']:h['v']])];run=best=0
            for equal in same:run=run+1 if equal else 0;best=max(best,run)
            if not all(same):detail.append(dict(plant=k,model=row['model'],coordinates={q:h[q] for q in ['i','j','s','t','u','v']},mismatches=[i for i,v in enumerate(same) if not v],longest_equal_run=best,boundary_extension=best>=24))
    den=sum(r['detected'] for r in rows);num=sum(r['false'] for r in rows)
    write(R/'MATCHED_NULL_RATE1065.json',dict(rows=rows,detected=den,false=num,false_window_rate=num/den if den else None,packets_with_false=sum(r['false']>0 for r in rows),plants_whole_window_false=len(detail),plants_false_with_true_run_at_least24=sum(r['boundary_extension'] for r in detail),plant_false_details=detail,limitations='Not a posterior for Eye truth; same eight source packets used for paired histogram conditioning. No exchangeability or null mixing claim.'))
    clock('stage2_matched_null_checkpoint',detected=den,false=num)
if __name__=='__main__':
    if sys.argv[1]=='powered':powered()
    else:matched()
