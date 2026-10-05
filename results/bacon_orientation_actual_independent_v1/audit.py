"""Independent literal-string audit of the completed Bacon orientation screen."""
import hashlib,itertools,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
INPUT=ROOT/'scratch/luna_first_eight_input_v1.json'
PRODUCER_DIR=ROOT/'results/bacon_orientation_actual_v1'
DRIVER=ROOT/'scripts/bacon_orientation_screen.py'
ALPHABET='ABCDEFGHIKLMNOPQRSTVWXYZ'
EXPECTED_SHA='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
MAPS=[m for m in itertools.product((0,1),repeat=5) if len(set(m))==2]

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read_json(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def literal_frame(labels,mapping,reverse,phase):
    digits=[d for c in labels for d in (c//25,(c//5)%5,c%5)]
    ordered=list(reversed(digits)) if reverse else digits
    bittext=''.join('1' if mapping[d] else '0' for d in ordered)
    groups=[bittext[i:i+5] for i in range(phase,len(bittext)-4,5)]
    codes=[int(group,2) for group in groups]
    invalid=None
    for g,code in enumerate(codes):
        if code>=24:
            offset=phase+5*g
            invalid={'group':g,'oriented_digit_offset':offset,'digits':ordered[offset:offset+5],
                     'bits':[int(b) for b in groups[g]],'code':code}
            break
    for group,code in zip(groups,codes):
        if (code>=24) != (group[:2]=='11'):
            raise AssertionError('five-bit prefix algebra mismatch')
    passed=bool(groups) and invalid is None
    record={'reverse':reverse,'phase':phase,'complete_groups':len(groups),
            'ignored_prefix_digits':min(phase,len(ordered)),
            'ignored_suffix_digits':max(0,len(ordered)-phase-5*len(groups)),
            'passes':passed,'first_invalid':invalid,
            'decoded':''.join(ALPHABET[c] for c in codes) if passed else None}
    return record

def audit():
    menu=read_json(HERE/'STARTED.json')
    if sha(HERE/'audit.py')!=menu['source_sha256']:raise RuntimeError('audit source changed')
    if sha(DRIVER)!=menu['driver_source_sha256']:raise RuntimeError('producer driver changed')
    if menu['input_expected_sha256']!=EXPECTED_SHA:raise RuntimeError('STARTED digest not parsed from brief')
    raw=INPUT.read_bytes()
    input_hash=hashlib.sha256(raw).hexdigest()
    if input_hash!=EXPECTED_SHA:raise RuntimeError('isolated input digest mismatch')
    data=json.loads(raw.decode('utf-8-sig'));rows=data.get('body_rows')
    if not isinstance(rows,list) or len(rows)!=8:raise AssertionError('expected eight body rows')
    names=[row[0] for row in rows]
    if len(set(names))!=8:raise AssertionError('body names not unique')
    bodies={name:values for name,values in rows}
    if sum(map(len,bodies.values()))!=914:raise AssertionError('expected 914 labels')
    if any(type(c)is not int or c not in range(83) for seq in bodies.values() for c in seq):raise AssertionError('noncanonical label')
    records_path=PRODUCER_DIR/'records.json'; completion_path=PRODUCER_DIR/'COMPLETION.json'
    records=read_json(records_path);completion=read_json(completion_path)
    record_hash=sha(records_path);completion_hash=sha(completion_path)
    if not isinstance(records,list) or len(records)!=30:raise AssertionError('producer record map count')
    if completion.get('status')!='COMPLETE' or completion.get('input_sha256')!=input_hash:raise AssertionError('completion identity/status')
    if completion.get('maps_tested')!=30 or completion.get('body_framings_tested')!=2400:raise AssertionError('completion frame counts')
    if completion.get('common_global_settings_tested')!=300:raise AssertionError('completion global setting count')
    if completion.get('common_global_settings_surviving')!=0:raise AssertionError('completion common survivor count')
    if completion.get('surviving_maps')!=[[0,0,0,0,1]] or completion.get('surviving_map_count')!=1:raise AssertionError('completion per-body survivor claim')
    if len(MAPS)!=30:raise AssertionError('independent map menu')
    total=0;valid_frames=0;invalid_frames=0;all_maps=[];per_map=[];common_count=0
    for mi,mapping in enumerate(MAPS):
        row=records[mi]
        if row.get('mapping')!=list(mapping):raise AssertionError(('map order',mi,row.get('mapping'),mapping))
        bodyrows=row.get('bodies')
        if not isinstance(bodyrows,list) or len(bodyrows)!=8:raise AssertionError(('body record count',mi))
        perbody=[];sets=[]
        for bi,(bodyrow,name) in enumerate(zip(bodyrows,names)):
            if bodyrow.get('name')!=name:raise AssertionError(('body order/name',mi,bi))
            labels=bodies[name];digits_count=3*len(labels)
            if bodyrow.get('digits')!=digits_count:raise AssertionError(('digit count',mi,name))
            framings=bodyrow.get('framings')
            if not isinstance(framings,list) or len(framings)!=10:raise AssertionError(('frame menu length',mi,name))
            passing=set()
            for fi,(reverse,phase) in enumerate(itertools.product((False,True),range(5))):
                expected=literal_frame(labels,mapping,reverse,phase)
                actual=framings[fi]
                if actual!=expected:raise AssertionError(('frame/witness/decoded mismatch',mi,name,reverse,phase))
                total+=1
                if expected['passes']:
                    valid_frames+=1;passing.add((reverse,phase))
                else:invalid_frames+=1
            anypass=bool(passing)
            if bodyrow.get('has_passing_framing')!=anypass:raise AssertionError(('body existential mismatch',mi,name))
            perbody.append(anypass);sets.append(passing)
        common=set.intersection(*sets)
        common_count+=len(common)
        expected_common=[list(x) for x in sorted(common)]
        if row.get('common_global_framings')!=expected_common:raise AssertionError(('common intersection mismatch',mi))
        survives=all(perbody)
        if row.get('survives_all_eight')!=survives:raise AssertionError(('map existential mismatch',mi))
        if survives:all_maps.append(list(mapping))
        per_map.append({'mapping':list(mapping),'per_body_survives':survives,'common_global_framings':expected_common})
    if total!=2400:raise AssertionError(('frame count',total))
    if all_maps!=completion['surviving_maps']:raise AssertionError(('completion survivors',all_maps,completion['surviving_maps']))
    if common_count!=completion['common_global_settings_surviving'] or common_count!=0:raise AssertionError(('global intersections',common_count))
    if not all_maps==[[0,0,0,0,1]]:raise AssertionError(('unexpected common-map count',all_maps))
    result={'status':'PASS','scope':'independent literal audit of isolated first-eight Bacon screen only; no ninth/language/provenance claim',
      'input_sha256':input_hash,'input_body_count':len(bodies),'input_label_count':sum(map(len,bodies.values())),
      'producer_records_sha256':record_hash,'producer_completion_sha256':completion_hash,'maps_checked':len(MAPS),
      'frame_checks':total,'valid_frames':valid_frames,'invalid_frames':invalid_frames,
      'all_first_invalid_witnesses_match':True,'all_valid_decoded_strings_match':True,
      'per_body_existential_quantifier_matches':True,'surviving_maps':all_maps,
      'common_global_settings_tested':300,'common_global_settings_surviving':common_count,
      'per_map':per_map,
      'independent_invalid_test':'For every group, code>=24 iff the first two mapped bits are11.',
      'interpretation':'The fixed 30-map screen has one map compatible when each body chooses a framing independently, but no map-direction-phase setting is shared across all eight. This is a finite compatibility result, not a historical-origin or plaintext conclusion.'}
    return result
if __name__=='__main__':
    if sys.flags.optimize:raise RuntimeError('optimized Python mode forbidden')
    result=audit();(HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps({'status':result['status'],'frame_checks':result['frame_checks'],'survivors':result['surviving_maps'],'global_intersections':result['common_global_settings_surviving']},indent=2))
