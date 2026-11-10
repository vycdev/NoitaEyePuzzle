"""Compact machine-readable repeat contract and task-local artifact manifest."""
from oc1251_census import *

def trim_around(w,lo,hi):
    out=[]
    if lo:out.append(dict(w,n=lo))
    if hi<w['n']:out.append(dict(w,s=w['s']+hi,t=w['t']+hi,n=w['n']-hi))
    return out

def near_contract(ct,ws,base,keep,released):
    literal=[w for w in ws if w['id']in keep];native=Native(ct,base);out=[]
    for flag in released:
        w=next(w for w in ws if w['id']==flag);single=[];shortest=[]
        for k in range(w['n']):
            if native(literal+trim_around(w,k,k+1)):single.append(k)
        for width in range(1,w['n']+1):
            for lo in range(w['n']-width+1):
                if native(literal+trim_around(w,lo,lo+width)):shortest.append([lo,lo+width])
            if shortest:break
        assert shortest
        out.append(dict(flag=flag,window=w,one_mismatched_offset_candidates=single,
            single_offset_envelope=[min(single),max(single)+1]if single else None,
            shortest_released_offset_intervals=shortest,shortest_interval_width=width,
            one_offset_physical_intervals=[dict(body=w[b],start=w[t]+min(single),end=w[t]+max(single)+1)for b,t in [('i','s'),('j','t')]]if single else [],
            scope='Conditional on the selected literal backbone only. Remove these source-equality offsets from this flag alone, preserving all backbone and background ties; rebuild implied runs. A feasible offset is necessary-only, not a certified real edit or key. Different released windows are tested separately, so these are not jointly sufficient repairs.'))
    return out

def compact():
    clock('stage4_before');ct=eye();ws,selections=windows();bb=bases();contract={};summaries={};bulk=[]
    for tag in ('S3','D','U'):
        x=read(R/f'CENSUS_{tag}.json')
        if 'flags'not in x:x=read(G/f'CENSUS_{tag}_full.json')
        ids=x['flags'];release=x['minimum_releases'][0];keep=sorted(set(ids)-set(release))
        # Independently recheck every optimal native survivor using Python.
        for r in x['minimum_releases']:
            assert closure(ct,[w for w in ws if w['id']in ids and w['id']not in r],bb[tag])['survives']
        near=near_contract(ct,ws,bb[tag],keep,release)
        summaries[tag]={k:x[k]for k in ['flags','minimum_releases','minimum_release_count','pairwise_conflicts','direct_contradiction_records','colliding_rows','oracle_calls','enumeration_complete','exact_method']}
        summaries[tag].update(minimal_conflict_count=len(x['minimal_conflicts']),maximal_survivor_count=len(x['maximal_surviving_sets']),
            core_size_histogram=dict(collections.Counter(map(len,x['minimal_conflicts']))))
        # Keep every minimal obstruction and its exact coordinates in compact
        # shards, retaining detailed shortest paths in authenticated bulk.
        records=[]
        for z in x['localisation']:
            records.append(dict(flags=z['core'],one_cell_candidates=z['one_physical_cell_relaxations'],
                envelopes=[[v['body'],v['start'],v['end']]for v in z['intervals']],
                row=z['first_witness']['row'],glyphs=z['first_witness']['glyphs'],
                path=[e['left']+e['right']+[e['run']]for e in z['first_witness']['witness']],
                runs={k:[v[q]for q in ('i','s','j','t','n')]for k,v in z['witness_runs'].items()}))
        for part,start in enumerate(range(0,len(records),100)):
            payload=dict(selection=tag,background=f'WINDOWS.json/base_equalities/{tag}',
                schema=dict(envelopes='[body,start,end)',path='[left_body,left_clock,left_glyph,right_body,right_clock,right_glyph,run_id]',runs='run_id:[i,s,j,t,length]; -1 path edge is common reset'),
                definition='Every inclusion-minimal impossible literal-copy conjunction; one-cell envelopes are conditional on a one-physical-letter explanation. Empty domain refutes that explanation. Full candidate sets, not only hulls, are supplied.',records=records[start:start+100])
            (R/f'CONFLICTS_{tag}_{part:03d}.json').write_text(json.dumps(payload,separators=(',',':'))+'\n')
        clauses=[dict(not_all=c)for c in x['minimal_conflicts']]
        contract[tag]=dict(background=bb[tag],literal_compatible_backbone=keep,
            unproven_literal_windows=[w for w in ws if w['id']in keep],near_copy_candidates=near,
            drop_as_whole_literal_flags=release,all_optimal_whole_flag_releases=x['minimum_releases'],copy_flag_clauses=clauses,
            meaning='One deterministically chosen maximum closure-compatible backbone, not proof of the true source. All optimal alternatives listed. Each clause is a hard conditional consequence of fixed per-letter actions plus the stated background. Do not force any individual copy flag true from ciphertext isomorphism alone.')
        p=G/f'CENSUS_{tag}_full.json';write(p,x);bulk.append(pin(p,False))
        # Replace bulky duplicative raw receipts by a small authenticated link.
        dump(f'CENSUS_{tag}',dict(summary=summaries[tag],full_receipt=pin(p,False),conflict_shards=f'CONFLICTS_{tag}_*.json'))
    full=R/'EYE_CENSUS.json';p=G/'EYE_CENSUS_full.json';p.write_bytes(full.read_bytes());bulk.append(pin(p,False))
    dump('EYE_CENSUS',dict(selections=summaries,full_receipt=pin(p,False),
        S3_new_pairs_beyond_known_two=[c for c in summaries['S3']['pairwise_conflicts']if c not in ([8,9],[10,11])],
        scope='Minimal flag conflicts are dependent logical obstructions, not independent cipher signals or edits. Necessary closure only, no Eye decoder, no fitted key. Discovery and D windows/background are identical.'))
    dump('REBUILT_CONTRACT',dict(version='oc1251-v1',coordinates='zero-based bodies, header stripped; all intervals half-open',
        map_law='D <- D U_a; emit D(r_a); inverse charts telescope at the identical physical state',selections=contract,
        solver_rule='For each not_all list C, impose sum(copy_i for i in C)<=len(C)-1. If copy_i is true, post every source equality in its exact window and derive shared maps; if false, do not retain an independent constant whole-window map. Recompute all implied copies after releases. A near-copy offset/interval is a conditional modelling option, not an observed plaintext edit.'))
    dump('SUMMARY',summaries);dump('BULK_MANIFEST',dict(files=bulk,regenerate='See REPRODUCE.md; all task-owned bulk is deterministic and ignored.'))
    clock('stage4_contract_complete',minimum_releases={k:v['minimum_release_count']for k,v in summaries.items()})

def joint():
    clock('stage4_joint_before');ct=eye();ws,selections=windows();bb=bases();x=read(R/'REBUILT_CONTRACT.json');rows={}
    for tag in ('S3','D','U'):
        q=x['selections'][tag];runs=[w for w in ws if w['id']in q['literal_compatible_backbone']]
        for near in q['near_copy_candidates']:
            assert len(near['one_mismatched_offset_candidates'])==1
            k=near['one_mismatched_offset_candidates'][0];runs+=trim_around(near['window'],k,k+1)
        r=closure(ct,runs,bb[tag],detail=True);assert not r['survives']
        rows[tag]=dict(survives=r['survives'],row_conflicts=len(r['row_conflicts']),direct=len(r['direct_conflicts']),segments=runs)
        q['joint_near_copy_enforcement_allowed']=False
        q['joint_one_offset_split_check']=dict(survives=r['survives'],colliding_rows=len(r['row_conflicts']),direct_records=len(r['direct_conflicts']),
            warning='Imposing every separately feasible one-offset near-copy candidate together is contradictory. Keep them as separate optional branches; only the literal backbone is jointly closure-compatible.')
    dump('JOINT_SPLIT_CHECK',rows);dump('REBUILT_CONTRACT',x)
    clock('stage4_joint_complete')

def background():
    clock('background_sensitivity_before');ct=eye();ws,selections=windows()
    base=read(ROOT/'results/cleanroom_1242_20261110/S3_CONTRACT_REPLAY1242.json')['opening'];out={};native=Native(ct,base)
    for tag in ('S3','D','U'):
        x=read(G/f'CENSUS_{tag}_full.json');cores=x['minimal_conflicts'];gone=[c for c in cores if native([w for w in ws if w['id']in c])]
        assert not gone
        out[tag]=dict(minimal_cores_requiring_nonopening_mask=gone,all_minimal_cores=len(cores),survive_without_mask=len(gone))
    dump('BACKGROUND_SENSITIVITY',dict(selections=out,scope='Remove all nonopening mask premises and recheck every full-background minimal conflict. Zero lost cores means the same complete obstruction list and exact release result hold with shared openings alone, by monotonicity.'))
    clock('background_sensitivity_complete')

def audit():
    clock('stage4_final_audit_before');files=[]
    for p in sorted(G.rglob('*')):
        if p.is_file()and '/tmp/'not in str(p)and '/cache/'not in str(p):files.append(pin(p,False))
    dump('BULK_MANIFEST',dict(files=files,regenerate='See REPRODUCE.md',dependencies='Python3.12, python-sat, ortools; clang++17 for task-local dylib. Every numerical tool single-threaded; no remaining helper.'))
    clock('stage4_final_audit_complete',files=len(files))

if __name__=='__main__':globals()[sys.argv[1]]()
