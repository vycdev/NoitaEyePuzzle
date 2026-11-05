from rt1065_decode_v3 import *
def getbooks(ids):
    records=[]
    for bid in ids:
        rawp=G/f'books/pg{bid}.txt';rawp.parent.mkdir(parents=True,exist_ok=True)
        if not rawp.exists():
            with urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=40) as f:rawp.write_bytes(f.read())
        raw=rawp.read_bytes();s=raw.decode('utf-8-sig');s=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',s,flags=re.I|re.S)[-1];s=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',s,flags=re.I)[0]
        s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower();s=' '.join(re.sub('[^a-z]+',' ',s).split());assert len(s)>10000
        p=G/f'books/A27_{bid}.txt';p.write_text(s+'\n');records.append(dict(book=bid,url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',raw=pin(rawp),normalized=pin(p),characters=len(s)))
    return records

def prepare(stage):
    clock(f'stage3_{stage}_prepare_start')
    if stage=='gate':assert read(R/'PILOT1065.json')['passed']
    ids=[63010,63011] if stage=='pilot' else [63004,63005,63006,63007];sources=getbooks(ids)
    prior=set(read(G.parent/'reservation_inventory.json')['hashes'])
    current={str((ROOT/s[k]['path']).resolve()) for s in sources for k in ['raw','normalized']}
    own_prior=[]
    for p in G.parent.rglob('*.txt'):
        if p.parent.name=='books' and str(p.resolve()) not in current:
            h=sha(p);prior.add(h);own_prior.append(dict(path=str(p.relative_to(ROOT)),sha256=h))
    assert all(s['normalized']['sha256'] not in prior and s['raw']['sha256'] not in prior for s in sources)
    write(R/f'{stage.upper()}_SOURCE_DELTA1065.json',dict(before_plants=True,own_prior_sources=own_prior,all_current_hashes_disjoint=True,prior_committed_inventory=pin(G.parent/'reservation_inventory.json')))
    write(R/f'{stage.upper()}_SOURCE_FREEZE1065.json',dict(before_plants=True,books=sources,law='Same independently generated joined-natural-window opening/copy geometry as detector calibration. No source/key redraw or conditioning on zero doubles. SD_TRIPLE has no universal no-double guarantee; counts are reported, not silently filtered. No Eye text or score supplied to the solver.',seed_base=1065380000 if stage=='pilot' else 1065480000,engine=pin(G/'decode_engine'),decoder_freeze=pin(R/'DECODE_FREEZE1065.json')))
    cases=[]
    for i in range(4):
        seed=(1065380000 if stage=='pilot' else 1065480000)+i;rng=random.Random(seed);key=rng.randrange(DOMAIN);book=ids[i%len(ids)];text,windows=plaintext(seed,(G/f'books/A27_{book}.txt').read_text().strip());cipher=physical(key,text)
        pi=list(range(83));random.Random(seed+10000).shuffle(pi);null=[[pi[y] for y in b] for b in cipher]
        # A common bijection transports every complete ciphertext equality
        # pattern and every detector map, including accidental windows.
        ph=independent_detect(cipher);nh=independent_detect(null);assert len(ph)==len(nh)
        for h,z in zip(ph,nh):
            assert all(h[k]==z[k] for k in ['i','j','s','t','u','v','n']);assert sorted(z['arrows'])==sorted([[pi[a],pi[b]] for a,b in h['arrows']])
        inp=G/f'{stage}/plant_{i}.json';ans=G/f'{stage}/answer_{i}.json';nul=G/f'{stage}/null_{i}.json';write(inp,dict(ciphertext=cipher));write(ans,dict(key=key,plaintext=text,book=book,windows=windows));write(nul,dict(ciphertext=null))
        cases.append(dict(i=i,seed=seed,plant=pin(inp),answer=pin(ans),null=pin(nul),doubles=sum(a==b for b in cipher for a,b in zip(b,b[1:])),detected=len(ph)))
    write(R/f'{stage.upper()}_INPUT_SEAL1065.json',dict(cases=cases,answers_separate_from_solver=True,blinding='Same-executor procedural separation, not OS-enforced or independent-human blindness. All8 solver outputs sealed before evaluation opens answer files.'))
    clock(f'stage3_{stage}_prepared',cases=4)

def run(stage):
    clock(f'stage3_{stage}_solve_start');seal=read(R/f'{stage.upper()}_INPUT_SEAL1065.json');calls=[]
    for row in seal['cases']:
        for kind in ['plant','null']:
            cipher=read(ROOT/row[kind]['path'])['ciphertext'];label=f'{stage}_{kind}_{row["i"]}';tick=time.monotonic()
            try:obj,r=solve(cipher,label,cap=90)
            except subprocess.TimeoutExpired:
                obj=dict(status='UNKNOWN_TIME_CAP',legal_keys=None,visits=None,text=[],unique_plaintext=False,first_key=None)
                output=G/f'decode/{label}.json';write(output,obj)
                r=dict(label=label,seconds=time.monotonic()-tick,input=row[kind],output=pin(output),domain=DOMAIN,legal_keys=None,status='UNKNOWN_TIME_CAP',visits=None,K=27,A=27,fault=0,supplied_key=None)
                with (G/'decode_calls.jsonl').open('a') as f:f.write(json.dumps(r,sort_keys=True)+'\n')
            calls.append(dict(i=row['i'],kind=kind,call=r));print(stage,kind,row['i'],obj['legal_keys'],round(r['seconds'],3),flush=True)
    write(R/f'{stage.upper()}_OUTPUT_SEAL1065.json',dict(calls=calls,all_outputs_sealed_before_answers=True,utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    clock(f'stage3_{stage}_sealed',calls=8)

def evaluate(stage):
    clock(f'stage3_{stage}_evaluate_start');inputs=read(R/f'{stage.upper()}_INPUT_SEAL1065.json');outputs=read(R/f'{stage.upper()}_OUTPUT_SEAL1065.json');rows=[]
    for row in inputs['cases']:
        plant=read(ROOT/row['plant']['path'])['ciphertext'];answer=read(ROOT/row['answer']['path']);calls={c['kind']:c['call'] for c in outputs['calls'] if c['i']==row['i']};obj=read(ROOT/calls['plant']['output']['path']);nul=read(ROOT/calls['null']['output']['path']);total=sum(L);correct=sum(a==b for x,y in zip(obj['text'],answer['plaintext']) for a,b in zip(x,y)) if obj['legal_keys'] else 0
        exact=obj['text']==answer['plaintext'];replay=bool(obj['legal_keys']) and 0<=obj['first_key']<DOMAIN and physical(obj['first_key'],obj['text'])==plant
        planted_replay=physical(answer['key'],answer['plaintext'])==plant;assert planted_replay
        # Both legal complete keys re-encrypt the entire same packet exactly.
        # This is a global model equivalence certificate for every residual,
        # not a claim that isolated substitutions preserve arbitrary keys.
        equivalence=replay and planted_replay
        owner=correct>=.98*total and equivalence and (exact or not obj['unique_plaintext'])
        rows.append(dict(i=row['i'],correct=correct,total=total,exact=exact,accuracy=correct/total,unique_plaintext=obj['unique_plaintext'],legal_keys=obj['legal_keys'],selected_key=obj['first_key'],planted_key=answer['key'],reencrypts_all_bodies=replay,residuals_certified_equivalent=equivalence,owner_pass=owner,null_legal_keys=nul['legal_keys'],doubles=row['doubles'],calls=calls))
    needed=4 if stage=='pilot' else 3;passed=sum(r['owner_pass'] for r in rows)>=needed and all(r['null_legal_keys']==0 for r in rows)
    write(R/f'{stage.upper()}1065.json',dict(machine='SD_TRIPLE',rows=rows,owner_successes=sum(r['owner_pass'] for r in rows),exact_successes=sum(r['exact'] for r in rows),null_emissions=sum(r['null_legal_keys'] for r in rows),passed=passed,required=needed,gate_credit=stage=='gate' and passed,readable='Recovered synthetic public-prose plants only; not Eye plaintext.',model_limitation='The frozen unkept SD_TRIPLE recipe does not guarantee no adjacent doubles. Synthetic plants are not conditioned to the Eye zero-double statistic; this gate evaluates exactly the stated finite decoder, not source-law adequacy.'))
    clock(f'stage3_{stage}_checkpoint',passed=passed,owner_successes=sum(r['owner_pass'] for r in rows),null_emissions=sum(r['null_legal_keys'] for r in rows))
if __name__=='__main__':globals()[sys.argv[1]](sys.argv[2])
