"""Reproduce the fixed-width source screen using archived first-eight bodies.

Based on independent Luna27 replication; original worker10 controls were faulty.
All output files are exclusive. No RAW, private fixture, or ninth message is read.
"""
import argparse, hashlib, itertools, json, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = Path('results/breadth_first_eight_v1.json')
INPUT_SHA = 'f4a6ab935b5b2265ff66f834e94deba57128d28c5719e953d5bd51a333a077b3'
NORMALIZER = Path('scripts/homophonic_source_screen.py')
NORMALIZER_SHA = '741d8fd10ddacc81ae6f2608509ceabafc81b8d7fc54c6c45adf1ae63aa55b74'
SOURCES = (
 ('data/reference_texts/kalevala_finnish_pg7000.txt',658382,'23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'),
 ('data/reference_texts/kalevala_english_pg5186.txt',870311,'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'))
POLICIES=('nfc_letters','nfc_letters_spaces','nfkd_letters','nfkd_letters_spaces')
WIDTHS=(2,3)
DIRECTIONS=('forward','reverse')


def sha(blob): return hashlib.sha256(blob).hexdigest()
def fail(message): raise RuntimeError(message)

def normalize(text, policy):
    form='NFKD' if policy.startswith('nfkd') else 'NFC'
    text=unicodedata.normalize(form,unicodedata.normalize(form,text).upper())
    if form=='NFKD': text=''.join(c for c in text if not unicodedata.category(c).startswith('M'))
    spaces=policy.endswith('_spaces')
    text=''.join(c for c in text if c.isalpha() or (spaces and c.isspace()))
    return ' '.join(text.split()) if spaces else text

def strip_envelope(text):
    starts=list(re.finditer(r'^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',text,re.M))
    ends=list(re.finditer(r'^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',text,re.M))
    if len(starts)!=1 or len(ends)!=1 or starts[0].end()>=ends[0].start(): fail('PG envelope mismatch')
    return text[starts[0].end():ends[0].start()]

def regex_matches(labels, text, width):
    # For each first-seen label capture a whole width-sized string; repeated labels
    # become regex backreferences. This checks every overlapping start, including end.
    names={}
    terms=[]
    for label in labels:
        if label in names: terms.append(f'(?P={names[label]})')
        else:
            group=f'g{len(names)}'; names[label]=group
            terms.append(f'(?P<{group}>.{{{width}}})')
    pat=re.compile('(?=(' + ''.join(terms) + '))',re.DOTALL)
    found=[]
    for m in pat.finditer(text):
        found.append((m.start(),{label:m.group(group) for label,group in names.items()}))
    return max(0,len(text)-len(labels)*width+1),found

def literal_matches(labels, text, width):
    n=max(0,len(text)-len(labels)*width+1)
    out=[]
    for start in range(n):
        mapping={}; good=True
        for i,label in enumerate(labels):
            piece=text[start+i*width:start+(i+1)*width]
            if label in mapping and mapping[label]!=piece:
                good=False; break
            mapping[label]=piece
        if good: out.append((start,mapping))
    return n,out

def controls():
    comparisons=0
    alphabet='AB'
    # Exhaust every tiny text through length 7 and representative repeat/collision
    # patterns. Compare offsets AND recovered maps against independent slicing logic.
    patterns=((0,),(0,0),(0,1),(0,1,0),(0,1,1),(0,1,0,1))
    for width in WIDTHS:
        for n in range(8):
            for chars in itertools.product(alphabet,repeat=n):
                text=''.join(chars)
                for labels in patterns:
                    a=regex_matches(labels,text,width)
                    b=literal_matches(labels,text,width)
                    if a!=b: fail(f'literal oracle mismatch width={width}, text={text!r}, labels={labels!r}')
                    comparisons+=1
    # A true match starts at the rightmost valid offset, for both widths.
    for width in WIDTHS:
        x='A'*width; y='B'*width
        text='Z'+x+y+x
        labels=(0,1,0)
        offsets,matches=regex_matches(labels,text,width)
        expected=len(text)-len(labels)*width
        if offsets!=expected+1 or not matches or matches[-1][0]!=expected:
            fail('rightmost valid offset positive control failed')
        if matches[-1][1]!={0:x,1:y}: fail('rightmost mapping recovery failed')
        # Same label emitting distinct chunks must fail.
        neg=regex_matches((0,1,0),x+y+('C'*width),width)[1]
        if neg: fail('same-label contradiction negative control failed')
        # Distinct labels are explicitly permitted to collide.
        col=regex_matches((0,1),'A'*(2*width),width)[1]
        if not col or any(m[0]!=m[1] for _,m in col): fail('many-to-one collision control failed')
        comparisons+=3
    return {'status':'PASS','literal_comparisons':comparisons,'widths':list(WIDTHS),
            'rightmost_valid_offset_positive':True,'same_label_conflict_negative':True,
            'distinct_label_collision_positive':True}

def join_all(body_rows):
    states=[({},[])]
    for name,candidates in body_rows:
        nxt=[]
        for shared,chosen in states:
            for off,mapping in candidates:
                if all(label not in shared or shared[label]==chunk for label,chunk in mapping.items()):
                    merged=dict(shared); merged.update(mapping)
                    nxt.append((merged,chosen+[(name,off)]))
        states=nxt
        if not states: break
    return states

def main(outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    started=outdir/'STARTED.json'; output=outdir/'result.json'
    if started.exists() or output.exists(): fail('exclusive output path already exists')
    test=controls()
    hypothesis={
      'model':'One global deterministic label-to-string map; exactly fixed width 2 OR exactly fixed width 3 Unicode codepoints per label.',
      'predicate':'For every source offset and every body token, slice one whole fixed-width chunk. Every repeated label must equal its earlier whole chunk; distinct labels may map to identical chunks.',
      'source_scope':'Each body is an independently offset contiguous substring of one pinned Finnish or English Kalevala Gutenberg body.',
      'normalization':'Remove only unique ordered outer PG START/END lines; NFC or NFKD, Unicode uppercase; NFKD strips combining marks; retain isalpha and optionally all whitespace collapsed to single ASCII spaces.',
      'fixed_menu':{'sources':[{'path':p,'size_bytes':n,'sha256':h} for p,n,h in SOURCES], 'policies':list(POLICIES),'widths':list(WIDTHS),'directions':list(DIRECTIONS)},
      'offsets':'All whole-body starts from 0 through len(source)-token_count*width inclusive, provided nonnegative; no truncation or maximum-offset cap.',
      'global_rule':'For a setting, same label-to-chunk mapping must join across all eight bodies; offsets may differ.',
      'decision':'Record per-body survivor counts and all complete joins. Zero excludes this fixed menu and predicate only.',
      'snapshot':{'path':str(INPUT),'sha256':INPUT_SHA,'expected_body_count':8,'ninth_accessed':False},
      'normalizer_helper':{'path':str(NORMALIZER),'sha256':NORMALIZER_SHA},
      'independent_controls':test,
      'producer_sha256':sha(Path(__file__).read_bytes()),
      'snapshot_read_occurs_only_after_marker':True}
    with started.open('x',encoding='utf-8',newline='\n') as f:
        json.dump({'schema':'fixed-polygram-reproduction-started-v1','hypothesis':hypothesis},f,ensure_ascii=False,sort_keys=True,indent=2); f.write('\n')
    # Source and snapshot reads occur only after the exclusive STARTED marker.
    helper=(ROOT/NORMALIZER).read_bytes()
    if sha(helper)!=NORMALIZER_SHA: fail('normalizer hash mismatch')
    raw_sources=[]
    for path,size,digest in SOURCES:
        blob=(ROOT/path).read_bytes()
        if len(blob)!=size or sha(blob)!=digest: fail('source identity mismatch: '+path)
        raw_sources.append((path,blob.decode('utf-8',errors='strict')))
    input_blob=(ROOT/INPUT).read_bytes()
    if sha(input_blob)!=INPUT_SHA: fail('snapshot hash mismatch')
    data=json.loads(input_blob.decode('utf-8'))
    bodies=data['body_rows']
    if len(bodies)!=8: fail(f'expected eight bodies, got {len(bodies)}')
    cases=[]; total_offsets=0; total_hits=0; total_joins=0
    for path,raw in raw_sources:
      for policy in POLICIES:
        source=normalize(strip_envelope(raw),policy)
        for width in WIDTHS:
          for direction in DIRECTIONS:
            rows=[]
            for name,values in bodies:
                labels=values if direction=='forward' else list(reversed(values))
                scanned,found=regex_matches(labels,source,width)
                total_offsets+=scanned; total_hits+=len(found)
                rows.append((name,found))
                cases.append({'source':path,'policy':policy,'width':width,'direction':direction,'body':name,
                    'body_tokens':len(labels),'source_codepoints':len(source),'valid_offsets_scanned':scanned,
                    'individual_survivors':len(found),'offsets':[off for off,_ in found]})
            joined=join_all(rows); total_joins+=len(joined)
            cases.append({'source':path,'policy':policy,'width':width,'direction':direction,
                'global_eight_body_join_count':len(joined),
                'global_join_examples':[{'offsets':dict(chosen),'mapped_labels':len(mapping)} for mapping,chosen in joined[:3]]})
    result={'schema':'fixed-polygram-reproduction-result-v1','status':'COMPLETED',
      'started_sha256':sha(started.read_bytes()),'producer_sha256':sha(Path(__file__).read_bytes()),
      'input_sha256':sha(input_blob),'input_bodies':len(bodies),'ninth_accessed':False,
      'source_hashes':[{'path':p,'size_bytes':len(s.encode('utf-8')),'sha256':sha((ROOT/p).read_bytes())} for p,s in raw_sources],
      'normalizer_sha256':sha(helper),'python_version':sys.version,'unicode_version':unicodedata.unidata_version,
      'independent_controls':test,'individual_cases':256,'global_join_rows':32,
      'valid_offsets_scanned':total_offsets,'individual_survivors':total_hits,'global_joins':total_joins,'cases':cases}
    with output.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(result,f,ensure_ascii=False,sort_keys=True,indent=2); f.write('\n')
    print(json.dumps({k:result[k] for k in ('status','valid_offsets_scanned','individual_survivors','global_joins','independent_controls')},sort_keys=True))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True, help='Directory with no existing STARTED.json or result.json')
    main(parser.parse_args().output_dir)
