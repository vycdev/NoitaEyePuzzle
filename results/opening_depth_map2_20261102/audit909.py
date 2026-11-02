"""Finish per-block diagnostic comparisons and immutable input receipts."""
import collections,copy,hashlib,itertools,json,pathlib
import study909 as s
P=s.P;G=s.G;r=s.r
def run():
    s.clock('diagnosis_per_block_audit_before');d=json.loads((P/'DIAGNOSIS.json').read_text());checks={}
    for cohort in ['893','906']:
        rows={path:[json.loads(line) for line in (G/'diagnosis'/('cross_'+cohort+'_'+path+'.jsonl')).open()] for path in ['893','906','892']}
        counts=collections.Counter();clause_differences=[]
        for i in range(256):
            a,b=rows['893'][i],rows['906'][i]
            counts['metrics_identical']+=a['metrics']==b['metrics'];counts['windows_identical']+=a['windows']==b['windows'];counts['MAPW_identical']+=a['MAPW']==b['MAPW']
            for name,value in s.s.clauses(a['metrics']).items():counts['clause_'+name+'_identical']+=value==s.s.clauses(b['metrics'])[name]
            different=[k for k,v in s.s.clauses(a['metrics']).items() if v!=s.s.clauses(rows['892'][i]['metrics'])[k]]
            if different:clause_differences.append(dict(index=i,clauses=different))
            # Original null bodies are identical. Give every implementation the
            # SAME parent and RNG stream, checking the packing separately from
            # the historical traversal's different parent contents.
            parent=b['source'];seed=r.seed(909,'null_code_equivalence',cohort,i);nn=[]
            for path,mod in [('893',s.r893),('906',r),('892',s.r892)]:
                if path=='893':s.g893.bind(parent['tree'])
                elif path=='906':s.g.bind(parent['tree'])
                n=mod.null(parent,'909|null_code_equivalence',forced_seed=seed);nn.append(n)
            counts['three_way_common_parent_null_packing_identical']+=nn[0]==nn[1]==nn[2]
        assert all(n==256 for n in counts.values())
        checks[cohort]=dict(n=256,paired_893_906=dict(counts),original892_different_clause_rows=clause_differences,tree_supplied=True,topology_supplied=True,depths_supplied=True)
    d['per_block_comparison_audit']=checks
    books=r.Books();seeds=[]
    for source in s.s.SOURCES:
        a=s.native('893',source,0,'r1|supplied-control',books);b=s.native('906',source,0,'factorial_pilot_r1',books)
        seeds.append(dict(source=source,index=0,language=a['language'],book=a['book'],seed893=a['seed'],seed906=b['seed'],first_differing_artifact='text RNG seed before the first phrase draw',first_suffix_pool_atom893=a['atoms'][0][1]['text'],first_suffix_pool_atom906=b['atoms'][0][1]['text'],tree_supplied=True,topology_supplied=True,depths_supplied=True))
    d['minimal_native_seed_witnesses']=seeds
    # Keep full public-text packets as ignored bulk, compact hashes in receipt.
    (G/'diagnosis_expanded_before_compact.json').write_text(json.dumps(d,indent=2)+'\n')
    for w in d['witnesses']:
        for path,p in w['packets'].items():
            w['packets'][path]=dict(tree=p['tree'],language=p['language'],book=p['book'],seed=p['seed'],packet_sha256=s.digest(p),lead_in_sha256=s.digest(p['lead_ins']),suffix_draws_sha256=s.digest(p['suffix_draws']),texts_sha256=s.digest(p['texts']),first_body_preview=p['texts'][0][:48],proposals=p['proposals'],framing_by_fork=p['framing_by_fork'])
    s.write('DIAGNOSIS.json',d)
    pins=json.loads((P/'PINS.json').read_text());inputs=[]
    for path in [r.BOOK_PATH,pathlib.Path('data/reference_texts/newton_ms28_english_tablet.txt'),pathlib.Path('results/grammar_map_20261102/PROTOCOL.json'),pathlib.Path('results/genealogy_map_20261102/CONTROLS.json'),pathlib.Path('results/opening_depth_map_20261102/PILOT.json')]:
        raw=path.read_bytes();inputs.append(dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    pins['allowlisted_inputs']=inputs;pins['immutable_copies_rechecked']=True
    for row in pins['copies']:
        assert hashlib.sha256(pathlib.Path(row['original']).read_bytes()).hexdigest()==row['sha256']==hashlib.sha256(pathlib.Path(row['copy']).read_bytes()).hexdigest()
    s.write('PINS.json',pins);s.clock('diagnosis_per_block_audit_complete',n=512,all_893_906_clause_and_packing_equal=True)
if __name__=='__main__':run()
