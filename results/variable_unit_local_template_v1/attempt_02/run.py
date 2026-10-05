from __future__ import annotations
import hashlib, itertools, json, pathlib, random, re, time, tracemalloc
from collections import Counter
ROOT=pathlib.Path(__file__).resolve().parents[2]; HERE=pathlib.Path(__file__).resolve().parent
BASE=ROOT/'scripts/variable_unit_source_search.py'
BIDIR=[ROOT/f'results/variable_unit_bidirectional_calibration_v1/case_{i}.json' for i in range(3)]
NATURAL=[ROOT/f'scratch/variable_unit_natural_calibration_v2/{lang}_result.json' for lang in ('EN','FI')]

def sha(b): return hashlib.sha256(b).hexdigest()
def choose_template(bodies,max_tokens=12):
    """Choose source-agnostic shortest/earliest <=12 token window meeting 3, then 2, then 1 independent equalities."""
    for need in (3,2,1):
        options=[]
        for bi,body in enumerate(bodies):
            for width in range(1,min(max_tokens,len(body))+1):
                for start in range(len(body)-width+1):
                    labels=body[start:start+width]
                    constraints=sum(n-1 for n in Counter(labels).values())
                    if constraints>=need: options.append((width,bi,start,constraints,labels))
                if options: break
            if options and min(x[0] for x in options)==1: break
        if options:
            width,bi,start,constraints,labels=min(options,key=lambda x:(x[0],x[1],x[2]))
            return {'body_index':bi,'start':start,'width':width,'repeat_constraints':constraints,'threshold':need,'labels':list(labels)}
    return {'body_index':0,'start':0,'width':min(max_tokens,len(bodies[0])),'repeat_constraints':0,'threshold':0,'labels':list(bodies[0][:max_tokens])}
def compile_sieve(labels):
    names={};parts=[]
    for c in labels:
        if c not in names:
            name=f'c{len(names)}'; names[c]=name; parts.append(f'(?P<{name}>.{{1,3}})')
        else: parts.append(f'(?P={names[c]})')
    return re.compile('(?=(' + ''.join(parts) + '))',re.DOTALL)
def starts(labels,text): return [m.start() for m in compile_sieve(labels).finditer(text)]
def exact_parse(labels,text,start,cap=100000):
    """Enumerate every anchored variable-width parse, enforcing one unit per repeated label."""
    found=[];key={};steps=0
    def visit(i,pos):
        nonlocal steps
        steps+=1
        if steps>cap: raise RuntimeError('exact_parse_cap')
        if i==len(labels): found.append((pos,dict(key))); return
        c=labels[i]
        if c in key:
            u=key[c]
            if text.startswith(u,pos): visit(i+1,pos+len(u))
        else:
            for n in (1,2,3):
                u=text[pos:pos+n]
                if len(u)==n: key[c]=u; visit(i+1,pos+n); del key[c]
    visit(0,start); return found,steps
def all_pads(): return ['']+[''.join(x) for n in (1,2) for x in itertools.product('ab',repeat=n)]
def main():
    marker=json.loads((HERE/'STARTED.json').read_text(encoding='utf-8'))
    check=[(pathlib.Path(__file__),marker['sources']['driver']['sha256']),(BASE,marker['sources']['baseline']['sha256'])]
    check += [(p,x['sha256']) for p,x in zip(BIDIR+NATURAL,marker['sources']['fixtures'])]
    for p,h in check:
        if sha(p.read_bytes())!=h: raise ValueError('frozen source/input hash mismatch: '+str(p))
    cases=[json.loads(p.read_text(encoding='utf-8-sig')) for p in BIDIR]
    nat=[json.loads(p.read_text(encoding='utf-8-sig')) for p in NATURAL]
    templates=[]
    for i,d in enumerate(cases):
        t=choose_template(d['cipher_bodies']); key=dict(d['key']); body=d['cipher_bodies'][t['body_index']]; char_delta=sum(len(key[c]) for c in body[:t['start']]); t.update({'case':i,'template_source':'case cipher_bodies','expected_offset':d['known_source_offsets'][t['body_index']] + char_delta}); templates.append(t)
    # Exhaustive proof over every variable-width key in binary alphabet for all two-label body words <=4 tokens.
    units=[''.join(x) for n in (1,2,3) for x in itertools.product('ab',repeat=n)]; pads=all_pads()
    sequences=[seq for n in range(1,5) for seq in itertools.product((0,1),repeat=n)]
    tick=time.perf_counter(); checked=0; multi=0
    for seq in sequences:
        labels=list(seq); rx=compile_sieve(labels)
        for u0 in units:
            for u1 in units:
                word=''.join(({0:u0,1:u1}[c]) for c in labels)
                for pre in pads:
                    for suf in pads:
                        text=pre+word+suf; pos=len(pre)
                        candidate=[m.start() for m in rx.finditer(text)]
                        if pos not in candidate: raise AssertionError(('false_negative',labels,u0,u1,text,pos))
                        checked+=1
                        if len(candidate)>1: multi+=1
    exhaustive_seconds=time.perf_counter()-tick
    profiles=[]; peak=0
    for case,d,t in zip(cases,cases,templates):
        labels=t['labels']; text=d['source_text']; off=t['expected_offset']; rx=compile_sieve(labels)
        tracemalloc.start(); t0=time.perf_counter(); found=[m.start() for m in rx.finditer(text)]; elapsed=time.perf_counter()-t0; _,mem=tracemalloc.get_traced_memory(); tracemalloc.stop(); peak=max(peak,mem)
        if off not in found: raise AssertionError(('planted template offset removed',t['case'],off))
        parses,steps=exact_parse(labels,text,off)
        known_key=dict(d['key']); plaintext=''.join(known_key[c] for c in labels); literal=[(end,key) for end,key in parses if ''.join(key[c] for c in labels)==plaintext]
        if not literal: raise AssertionError(('exact expansion lost known literal',t['case']))
        profiles.append({'case':t['case'],'source_chars':len(text),'selected_body':t['body_index'],'template_token_count':len(labels),'template_repeat_constraints':t['repeat_constraints'],'template_threshold':t['threshold'],'candidate_start_count':len(found),'planted_template_offset':off,'planted_offset_retained':True,'template_anchored_parse_count':len(parses),'template_exact_planted_parse_count':len(literal),'template_expansion_steps':steps,'regex_scan_seconds':elapsed,'regex_scan_peak_tracemalloc_bytes':mem})
    # Use natural calibration results as separately saved label streams. No natural source text window is in these records.
    natural_templates=[]
    for lang,d in zip(('EN','FI'),nat):
        t=choose_template(d['plant']['bodies']); natural_templates.append({'language':lang,'body_index':t['body_index'],'window_start':t['start'],'labels':t['labels'],'tokens':t['width'],'repeat_constraints':t['repeat_constraints'],'threshold':t['threshold'],'source_window_available':False})
    result={'schema':'variable-unit-local-template-results-v1','status':'PASS','started_sha256':sha((HERE/'STARTED.json').read_bytes()),'driver_sha256':sha(pathlib.Path(__file__).read_bytes()),'baseline_sha256':sha(BASE.read_bytes()),'fixture_sha256':[sha(p.read_bytes()) for p in BIDIR+NATURAL],'frozen_template_policy':'Examine all bodies using labels only; select shortest then earliest (body index, token start) substring up to 12 tokens with >=3 independent equalities sum(count(label)-1); if none, relax thresholds2 then1; otherwise zero-constraint first-body fallback. No source-text dependent selection.','sieve_semantics':'At each source offset, overlapping lookahead regex: first occurrence of each label matches any 1..3 chars; later occurrences are exact backreferences; labels appearing once are independent any-1..3 wildcards. Candidate retention is necessary only.','exhaustive_soundness':{'alphabet':'{a,b}','label_sequences':'all two-label sequences of lengths1..4','per-label_units':'all 14 nonempty binary strings of widths1..3, including equal units for homophony','prefix_suffix':'all binary strings of lengths0..2','valid_anchored_templates_checked':checked,'multiple_feasible_candidate_texts':multi,'false_negatives':0,'seconds':exhaustive_seconds,'scope':'Every planted source offset in the stated finite exhaustive set remained a candidate, including possible overlapping matches.'},'synthetic_source_profiles':profiles,'natural_fixture_template_selections':natural_templates,'aggregate':{'max_regex_peak_tracemalloc_bytes':peak},'limits':['Only saved synthetic bidirectional source windows were used for timing; the natural calibration fixture stores bodies/results but no source window, so it was not timed.','A retained start does not establish a complete parse or shared cross-body key. Full anchored expansion must still branch over all widths and enforce repeated-label key equality.','This is alternative preparation evidence, not an integrated solver or measured full-source bottleneck.']}
    with (HERE/'result.json').open('x',encoding='utf-8',newline='\n') as f: json.dump(result,f,ensure_ascii=False,indent=2); f.write('\n')
    print(json.dumps({'exhaustive':result['exhaustive_soundness'],'profiles':profiles,'natural_templates':natural_templates},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
