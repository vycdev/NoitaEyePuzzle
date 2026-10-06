"""One-case independent actual runner; invoked only from its own frozen STARTED."""
from __future__ import annotations
import hashlib,json,time,sys
from pathlib import Path
from screen import CAP,SOURCES,INPUT_PATH,SourceIndex,find_offsets,index_tape,normalize

HERE=Path(__file__).resolve().parent
ROOT=Path(__file__).resolve().parents[3]
EXPECTED_NAMES=('east1','west1','east2','west2','east3','west3','east4','west4')
EXPECTED_INPUT_SHA='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'

def sha(raw): return hashlib.sha256(raw).hexdigest()

def run(case_dir):
    case_dir=Path(case_dir); protocol=json.loads((case_dir/'STARTED.json').read_text(encoding='utf-8'))
    if protocol['screen_sha256']!=sha((HERE/'screen.py').read_bytes()) or protocol['actual_driver_sha256']!=sha(Path(__file__).read_bytes()): raise RuntimeError('frozen independent source hash mismatch')
    if protocol['caps']!=CAP: raise RuntimeError('cap menu mismatch')
    lang=protocol['language']; policy=protocol['normalization']; direction=protocol['direction']
    menu=json.loads((HERE/'ACTUAL_MENU_STARTED.json').read_text(encoding='utf-8'))
    expected_cases={f'{l}_{p}' for l in SOURCES for p in ('letters_only','letters_collapsed_space')}
    if set(menu['case_protocol_sha256'])!=expected_cases: raise RuntimeError('independent menu inventory mismatch')
    if menu['screen_sha256']!=sha((HERE/'screen.py').read_bytes()) or menu['actual_driver_sha256']!=sha(Path(__file__).read_bytes()): raise RuntimeError('frozen independent menu sources changed')
    case_name=f'{lang}_{policy}'
    if case_dir.name!=case_name or menu['case_protocol_sha256'].get(case_name)!=sha((case_dir/'STARTED.json').read_bytes()): raise RuntimeError('independent case STARTED changed or routed incorrectly')
    if protocol['input_sha256_from_brief']!=menu['input_sha256_from_brief'] or protocol['input_sha256_from_brief']!=EXPECTED_INPUT_SHA or protocol['source']!=menu['sources'][lang]: raise RuntimeError('independent case protocol mismatch')
    if direction!='forward' or protocol.get('phase_menu')!=[0,1,2] or protocol.get('body_count')!=8 or protocol.get('body_events')!=914: raise RuntimeError('independent case model/menu mismatch')
    rel,source_expected=SOURCES[lang]
    if protocol['source']!={'path':rel,'sha256':source_expected}: raise RuntimeError('source menu mismatch')
    begin=time.monotonic(); deadline=begin+CAP['seconds']; actual_read=False
    try:
        raw_source=(ROOT/rel).read_bytes()
        if sha(raw_source)!=source_expected: raise ValueError('public source identity mismatch')
        source=normalize(raw_source.decode('utf-8-sig'),policy)
        raw_input=(ROOT/INPUT_PATH).read_bytes()
        actual_read=True
        if sha(raw_input)!=protocol['input_sha256_from_brief']: raise ValueError('input bytes disagree with brief literal digest')
        rows=json.loads(raw_input.decode('utf-8-sig'))['body_rows']
        if not isinstance(rows,list) or len(rows)!=8 or tuple(n for n,_ in rows)!=EXPECTED_NAMES: raise ValueError('first-eight body order mismatch')
        if sum(len(v) for _,v in rows)!=914 or any(type(x) is not int or not 0<=x<83 for _,v in rows for x in v): raise ValueError('input dimensions/domain mismatch')
        index=SourceIndex(source,deadline)
        bodies=[]
        for name,values in rows:
            if direction=='reverse': values=list(reversed(values))
            phases=[]
            for phase in (0,1,2):
                if time.monotonic()>=deadline:
                    phases.append({'status':'UNKNOWN_TIME_CAP','phase':phase,'register_label_tape':list(index_tape(values,phase)),'reason':'deadline reached before phase scan'}); continue
                tape=index_tape(values,phase)
                found=find_offsets(tape,index,cap=CAP['matches_per_body_phase'],deadline=deadline)
                phases.append({'phase':phase,'status':found['status'],'register_label_tape':list(tape),'tap_rule':'tap one-based cell19 iff (zero-based i+phase)%3==1 else cell3',
                    'source_window_count':found.get('offsets_total'),'source_offsets_scanned':found.get('offsets_checked'),'constraints_applied':found.get('constraints_applied'),
                    'match_count':found.get('match_count'),'match_count_at_least':found.get('match_count_at_least'),'matches':found.get('matches',[])})
            bodies.append({'body':name,'events':len(values),'phases':phases})
        complete=len(bodies)==8 and all(len(b['phases'])==3 and all(p['status']=='COMPLETE' for p in b['phases']) for b in bodies)
        overall='COMPLETE' if complete else 'UNKNOWN'
        output={'status':overall,'language':lang,'normalization':policy,'direction':direction,'source_path':rel,'source_sha256':source_expected,'normalized_source_length':len(source),'normalized_source_sha256':sha(source.encode('utf-8')),
            'input_path':INPUT_PATH,'input_sha256':protocol['input_sha256_from_brief'],'body_names':[n for n,_ in rows],'body_count':len(bodies),'body_events':sum(b['events'] for b in bodies),'body_lengths':[b['events'] for b in bodies],
            'phase_menu':[0,1,2],'caps':CAP,'scope':'Each body and phase independently matched against all contiguous source windows under an injective stationary 25-cell reset codebook; no shared codebook across bodies.',
            'bodies':bodies,'elapsed_seconds':time.monotonic()-begin,'actual_input_access':actual_read,'private_fixture_access':False}
    except TimeoutError as exc:
        output={'status':'UNKNOWN_TIME_CAP','language':lang,'normalization':policy,'direction':direction,'reason':str(exc),'elapsed_seconds':time.monotonic()-begin,'actual_input_access':actual_read,'private_fixture_access':False}
    except Exception as exc:
        output={'status':'UNKNOWN_ERROR','language':lang,'normalization':policy,'direction':direction,'error_type':type(exc).__name__,'reason':str(exc),'elapsed_seconds':time.monotonic()-begin,'actual_input_access':actual_read,'private_fixture_access':False}
    out=case_dir/'result.json'
    with out.open('x',encoding='utf-8',newline='\n') as f: json.dump(output,f,ensure_ascii=False,indent=2); f.write('\n')
    return output

if __name__=='__main__':
    result=run(sys.argv[1]); print(json.dumps({'status':result['status'],'language':result.get('language'),'normalization':result.get('normalization'),'direction':result.get('direction'),'elapsed_seconds':result['elapsed_seconds']}))
