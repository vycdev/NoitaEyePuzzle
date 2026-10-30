from common723 import *
import collections,os,re
def run():
    clock('delivery_checks_before',True);science=load(D/'PRE_MAIN_SEAL.json');checked=0
    for x in science['files']:
        assert pathlib.Path(x['path']).exists() and sha(x['path'])==x['sha256'],x['path'];checked+=1
    books=load(G/'runtime/results/fingerprint_catalogue_20261029/PROTOCOL.json')['source']['books'];allocation=load(D/'ALLOCATION.json');by={a['block']:a for a in allocation};rolecounts=collections.Counter();actualcells=collections.Counter();sources={};ids=set();current_plaintext=None;current_source=None
    for p in rows(G/'main/packets.jsonl'):
        a=by[p['block']];assert p['trial']==a['trial'] and p['source_trial']==a['source_trial'];assert p['source_trial']%9==a['source_book_index'];rolecounts[p['id']]+=1
        if p.get('FAIL'):continue
        expected=books[a['source_book_index']];assert p['book']['id']==expected['book'] and p['book']['language']==expected['language']==a['language']
        if p['id']=='DP24':
            ids.add(p['trial']);sources[p['block']]=p['source_hash'];assert p['key']['replica']==a['replica'];assert p['key']['A']==(27 if a['language']=='en' else 30);actualcells[a['language'],a['source_book_index'],a['replica']]+=1;current_plaintext=p['pt'];current_source=p['source_receipt']
            assert hashlib.sha256(json.dumps(p['pt'],separators=(',',':')).encode()).hexdigest()==p['source_hash']
        else:
            assert p['source_hash']==sources[p['block']]
            if p['id']=='K0':assert p['pt']==current_plaintext and p['source_receipt']==current_source and p['key']['id']=='K0'
    assert len(ids)==4096 and rolecounts==dict(DP24=4096,K0=4096,DP24_NULL=1024,K0_NULL=1024)
    assert len(actualcells)==36
    # Structural rendering check is delivery QA; it is not backdated as a
    # pre-main semantic control. All canonical rows already independently match.
    markdown=[]
    for p in [ROOT/'notes/DP24_REPEAT_MAP_CARD_20261030.md',ROOT/'notes/pending/step723_IDEAS_ROWS.md',D/'TABLES.md',D/'FEATURES.md']:
        width=None;tables=0;data=0
        for lineno,line in enumerate(p.read_text().splitlines(),1):
            if line.startswith('|'):
                count=len(line.split('|'))-2
                if width is None:width=count;tables+=1
                assert width==count,(p,lineno,width,count);data+=1
            else:width=None
        markdown.append(dict(path=str(p),tables=tables,table_lines=data))
    replay=load(G/'delivery_empty_replay/REPLAY.json');assert replay['status']=='PASS'
    save(D/'DELIVERY_CHECKS.json',dict(status='PASS',unchanged_pre_main_pins=checked,verified_original_blocks=len(ids),actual_book_prototype_cells=len(actualcells),actual_roles=dict(rolecounts),rendered_table_shapes=markdown,full_saved_replay=replay,own_process_nice=os.getpriority(os.PRIO_PROCESS,0),one_worker_numerical_threads=1,raw_Eye_reads=0,raw_Eye_hashes=0,unknown_readable_text=False,scientific_discrepancies=[]))
    save(D/'PRECEDENTS.json',dict(checked_before_build='Scoped rg on notes/IDEAS.md and data/research-map.json in the initial dependency inspection; only named completed notes used scientifically.',precedents={'662':'DICE24 literal parity exclusion stands; DP24 remains open; fixed8 prototypes and source/null laws reused','698':'Fixed-route class projection is proved; pilot failure is not LEMMA_FAILS','661':'Passage-position R/J/M definitions and committed T only; no delay repair','644':'EXACT16 H constants/depth conventions and spent instrument only; no verdict/weight transfer','700':'57vs39 C5 on saved cohort does not establish repeat-map advantage'},queue_item=749,no_item336_revival=True,no_running_step_inputs=True))
    clock('delivery_checks_checkpoint',True)
if __name__=='__main__':run()
