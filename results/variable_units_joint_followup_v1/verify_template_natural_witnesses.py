"""Independent literal verification only; no solver import and no Eye input."""
import hashlib,json,re,unicodedata
from pathlib import Path
ROOT=Path.cwd();OUT=ROOT/'scratch/variable_unit_template_natural_independent_v1'
def sha(b):return hashlib.sha256(b).hexdigest()
def save(path,data):
    with path.open('x',encoding='utf-8') as f:json.dump(data,f,indent=2);f.write('\n')
OUT.mkdir(exist_ok=False)
refs={'EN':('kalevala_english_pg5186.txt','e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017','ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
      'FI':('kalevala_finnish_pg7000.txt','23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631','ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6')}
save(OUT/'STARTED.json',{'source_sha256':sha(Path(__file__).read_bytes()),'references':refs,
 'menu':['EN window','FI window','FI whole'],'criterion':'All used mappings, complete plaintexts, local/global start and end offsets equal unchanged plant; literal corpus slice matches. EN whole UNKNOWN validated as nonwitness.','no_eye_input':True})
rows=[]
for lang,(name,expected,alphabet) in refs.items():
    raw=(ROOT/'data/reference_texts'/name).read_bytes()
    if sha(raw)!=expected:raise ValueError('corpus identity')
    text=raw.decode('utf-8');lines=text.splitlines(keepends=True)
    starts=[i for i,line in enumerate(lines) if re.fullmatch(r'\*\*\* START OF THE PROJECT GUTENBERG EBOOK .*\*\*\*\s*',line)]
    ends=[i for i,line in enumerate(lines) if re.fullmatch(r'\*\*\* END OF THE PROJECT GUTENBERG EBOOK .*\*\*\*\s*',line)]
    if len(starts)!=1 or len(ends)!=1 or starts[0]>=ends[0]:raise ValueError('envelope')
    body=''.join(lines[starts[0]+1:ends[0]])
    normalized=''.join(c for c in unicodedata.normalize('NFC',unicodedata.normalize('NFC',body).upper()) if c in alphabet)
    fx=json.loads((ROOT/f'scratch/variable_unit_natural_calibration_v2/{lang}_result.json').read_text(encoding='utf-8'))
    if len(normalized)!=fx['normalized_length']:raise ValueError('normalized length')
    for stage in ('window','whole'):
        path=ROOT/'scratch/variable_unit_template_fullsource_v1'/('attempt_1_window' if stage=='window' else 'attempt_2_whole')/f'{lang}_result.json'
        d=json.loads(path.read_text(encoding='utf-8'));r=d['solver_result']
        if r['status']=='UNKNOWN_NODE_CAP':
            if lang!='EN' or stage!='whole' or r['nodes']!=200000 or r['key'] is not None or r['placements'] is not None:raise ValueError('UNKNOWN record')
            rows.append({'language':lang,'stage':stage,'result_sha256':sha(path.read_bytes()),'status':'UNKNOWN_NO_WITNESS'})
            continue
        if r['status']!='MATCHED_FINITE_SOURCE':raise ValueError('unexpected nonmatch')
        used={c for b in fx['plant']['bodies'] for c in b};key={int(k):v for k,v in r['key'].items()}
        if set(key)!=used or any(key[c]!=fx['dictionary'][c] for c in used):raise ValueError('key')
        source=normalized if stage=='whole' else normalized[fx['window_start_in_normalized_text']:fx['window_start_in_normalized_text']+8000]
        for i,b in enumerate(fx['plant']['bodies']):
            lo,hi=r['placements'][str(i)];offset=fx['window_start_in_normalized_text'] if stage=='whole' else 0
            plain=''.join(key[c] for c in b)
            if [lo,hi]!=[fx['plant']['starts'][i]+offset,fx['plant']['ends'][i]+offset]:raise ValueError('placement')
            if not 0<=lo<hi<=len(source) or source[lo:hi]!=plain or plain!=fx['plant']['plaintexts'][i] or plain!=d['decoded_plaintexts'][i]:raise ValueError('literal')
        rows.append({'language':lang,'stage':stage,'result_sha256':sha(path.read_bytes()),'status':'PASS','used_key_labels':len(used),'all8_full_spans_and_keys_exact':True})
save(OUT/'result.json',{'status':'PASS','rows':rows,'scope':'Saved synthetic positive witnesses only; does not replay searches or establish any Eye decoding.'})
print(json.dumps({'status':'PASS','rows':rows}))
