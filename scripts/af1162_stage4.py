"""One frozen import; exact free-naming legality and separate AFFCOORD."""
from af1162_experiment import *
from concurrent.futures import ThreadPoolExecutor
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'

def main():
    clock('stage4_start');stage_start=time.monotonic()
    import af1162_readability as lm
    lm.model()
    gate=read(R/'GATE1162.json');ladder=read(R/'LADDER1162.json');encoding=ladder['encoding']
    freeze=dict(status='FROZEN_BEFORE_ONE_EYE_IMPORT',route='GATEDciphertext-only only for designs listed; otherwise UNGATEDexactphysicallegality',gated_designs=gate['free_naming_authorized'],prior_disclosure='1161 imported the original Eye packet once but started no solver, including no decoder/control/null/coordinate solver. All-nine public framing, openingtree/mask,83labels,no-doubles and detected18passages are prior knowledge. No fresh message9claim.',unexamined_prediction='Exact free-naming legality of either fixed phase design over every83label naming; independent period-free affine-coordinate condition on this detector18set. Neither was solved in1161.',models=list(DESIGNS),encoding=encoding,free_naming='One global bijection83labels, arbitrary physicalA27text; no source/copy/plaintext/openingcrib constraint on Eye or random packets',AFFCOORD='Commutator translation rows with independent edge/row-combination certificates, then every moved reference in decreasing edge-count/stable-index order,82multipliersperreference and replayed traces;stalls use unchangedCPwithin same cap. InjectiveF83coordinates and one nonzero affine action per detected copy passage; conditional equal-plaintext hypothesis, not a plaintext decoder.',raw_input='data/derived/messages.json',raw_sha256=RAW_SHA,packet_sha256=PACKET_SHA,body_order=['east1','west1','east2','west2','east3','west3','east4','west4','east5'],drop_c0=True,lengths=L,framing='933/959',caps=dict(design=600,coordinate=600,parent_null_build=60,parent_null_decode=60,random=30,stage4=2700),memory=6*1024**3,workers=2,threads=1,monitor=read(R/'MONITOR1162.json')['selected'],monitor_policy='libproc every.25s,3consecutive short reads whilealive,one retry then self-reportpipe2s;wait4ru_maxrss',nulls=dict(seeds=list(range(1162300000,1162300004)),law='Unchanged1084strict4cellshuffle,alloriginaldetectedpassagesandborderslocked;histograms,openings,mask,nodoublespreserved;nooutputconditioning'),random=dict(iid=8,opening_conditioned=8,seeds=list(range(1162250000,1162250008)),paired_across_designs=True,conditioned_law='Unchanged1158sequentialallowedlabelcolouring,notuniformoverallconditionedstrings'),first_death='On exactfullUNSATonly,exactprefixbinarysearchunderthesame600s;uncertifiedifanyprefixcaps',scorer='UnchangedA27v3report-only;fullSATmustindependentlyreencrypteverymessage',readable_rule='OnacceptedreadableSATsaveexacttext,key,naming,ruleandcommit,andalert;legalitySATaloneisnotrecoverypower',code=[pin(p) for p in sorted((ROOT/'scripts').glob('af1162_*.py'))],Eye_imports=0)
    write(R/'FREEZE1162.json',freeze);checkpoint('stage4 FREEZE1162 before one original Eye import')
    assert subprocess.check_output(['git','show','origin/main:results/affname2_1162_20261107/FREEZE1162.json'])==(R/'FREEZE1162.json').read_bytes()
    latch=R/'EYE_IMPORT_STARTED1162.json';assert not latch.exists(),'No second Eye import'
    write(latch,dict(Eye_imports=1,utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_pushed=True))
    raw=(ROOT/freeze['raw_input']).read_bytes();assert hashlib.sha256(raw).hexdigest()==RAW_SHA
    data=json.loads(raw)['messages'];ct=[data[n]['values'][1:] for n in freeze['body_order']];assert list(map(len,ct))==L
    packet=(json.dumps(dict(ciphertext=ct),indent=2,sort_keys=True)+'\n').encode();assert hashlib.sha256(packet).hexdigest()==PACKET_SHA
    original=G/'inputs/eye_parent.json';original.write_bytes(packet)
    write(R/'EYE_INPUT_SEAL1162.json',dict(original=pin(original),packet_sha256=PACKET_SHA,Eye_imports=1))
    def bounded(script,spec,cap,tag,score=True):
        if script.endswith('coord_exact.py'):spec=dict(spec,all_references=True)
        elapsed=time.monotonic()-stage_start
        if elapsed+cap>2700 or (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+cap>11400:
            return unrun('Declared Stage4or3h10time limit leaves insufficient full call budget')
        clock('stage4_'+tag+'_before')
        row=call(script,spec,cap,tag,score=score)
        if script.endswith('decode.py') and row['result']['status']=='SAT':
            output=load_result(row)
            review=dict(tag=tag,text=[''.join(ABC[a] for a in rr) for rr in output['plaintext']],key=output['key'],naming=output['naming'],A27_v3=row['result'].get('A27_v3'),report_only=True,exact_independent_reencryption=True)
            write(G/f'outputs/{tag}_text_review.json',review)
            # Display every full Eye candidate for direct reading, regardless
            # of its report-only score; controls retain the same exact review.
            if tag.startswith('eye_full_'):print('EYE_SAT_TEXT',json.dumps(review),flush=True)
        if row['result'].get('A27_v3',{}).get('accepted_v3'):
            output=load_result(row)
            alert=dict(status='READABLE_REVIEW_REQUIRED',text=[''.join(ABC[a] for a in rr) for rr in output['plaintext']],key=output['key'],naming=output['naming'],rule=spec['name'],output=row['output'],exact_independent_reencryption=True,commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
            write(R/('READABLE_ALERT1162_'+tag+'.json'),alert);print('READABLE_ALERT',json.dumps(alert),flush=True)
        return row
    nulls=[]
    for case in range(4):nulls.append(bounded('scripts/af1162_nulls.py',dict(parent=ct,seed=1162300000+case),60,f'eye_nullbuild_{case}',False))
    write(R/'EYE_NULL_BUILD1162.json',dict(rows=nulls,summary=summarize(nulls)))
    randoms=[(kind,case,random_packet(1162250000+case,kind!='iid')) for kind in ['iid','opening_conditioned'] for case in range(8)]
    def design(name):
        full=bounded('scripts/af1162_decode.py',dict(name=name,ciphertext=ct,encoding=encoding,seconds=598,first_death=True),600,f'eye_full_{name}')
        parents=[]
        for case,nu in enumerate(nulls):
            if nu['result']['status']=='PASS':parents.append(bounded('scripts/af1162_decode.py',dict(name=name,ciphertext=load_result(nu)['ciphertext'],encoding=encoding,seconds=58),60,f'eye_null_{name}_{case}'))
            else:parents.append(unrun('Strict parent null constructor did not return'))
        rr=[]
        for kind,case,cc in randoms:
            o=bounded('scripts/af1162_decode.py',dict(name=name,ciphertext=cc,encoding=encoding,seconds=28),30,f'eye_random_{name}_{kind}_{case}');o.update(kind=kind,case=case);rr.append(o)
        row=dict(design=name,route='GATED' if name in gate['free_naming_authorized'] else 'UNGATED_LEGALITY',full=full,parent_nulls=parents,parent_null_summary=summarize(parents),random=rr,random_summaries={k:summarize([r for r in rr if r['kind']==k]) for k in ('iid','opening_conditioned')})
        write(R/f'EYE_{name}1162.json',row);return row
    with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(design,DESIGNS))
    write(R/'EYE_VERDICTS1162.json',dict(rows=rows,Eye_imports=1))
    coord=bounded('scripts/af1162_coord_linear.py',dict(ciphertext=ct,seconds=598),600,'eye_AFFCOORD',False)
    cn=[];cr=[]
    for case,nu in enumerate(nulls):
        if nu['result']['status']=='PASS':cn.append(bounded('scripts/af1162_coord_linear.py',dict(ciphertext=load_result(nu)['ciphertext'],seconds=58),60,f'eye_null_AFFCOORD_{case}',False))
        else:cn.append(unrun('Parent null not generated'))
    for kind,case,cc in randoms:
        o=bounded('scripts/af1162_coord_linear.py',dict(ciphertext=cc,seconds=28),30,f'eye_random_AFFCOORD_{kind}_{case}',False);o.update(kind=kind,case=case);cr.append(o)
    write(R/'AFFCOORD_EYE1162.json',dict(parent=coord,nulls=cn,null_summary=summarize(cn),random=cr,random_summaries={k:summarize([r for r in cr if r['kind']==k]) for k in ('iid','opening_conditioned')},requested_detected_passages=18,actual_detected_passages=coord['result'].get('detected_passages'),old14window_verdict_not_transferred=True))
    eye_pins=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name.startswith('eye_')]
    write(R/'EYE_STAGE_ARTIFACTS1162.json',dict(files=eye_pins,Eye_imports=1))
    write(R/'STAGE4_TIMING1162.json',dict(seconds=time.monotonic()-stage_start,cap=2700))
    clock('stage4_complete',Eye_imports=1,designs=[r['full']['result']['status'] for r in rows],AFFCOORD=coord['result']['status'])
    checkpoint('stage4 frozen Eye legality random controls and conditional affine coordinates')

if __name__=='__main__':main()
