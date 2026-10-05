import itertools, importlib.util, json, sys
from pathlib import Path
if sys.flags.optimize!=0: raise SystemExit('optimizations must be disabled')
source=Path('scratch/variable_unit_local_template_v1/attempt_03/run.py')
spec=importlib.util.spec_from_file_location('peer_template',source); peer=importlib.util.module_from_spec(spec); spec.loader.exec_module(peer)

def literal(labels,text,start):
    out=[]; key={}
    def visit(i,pos):
        if i==len(labels): out.append((pos,tuple(sorted(key.items())))); return
        c=labels[i]
        if c in key:
            u=key[c]
            if text.startswith(u,pos): visit(i+1,pos+len(u))
        else:
            for width in (1,2,3):
                u=text[pos:pos+width]
                if len(u)==width:
                    key[c]=u; visit(i+1,pos+width); del key[c]
    visit(0,start)
    return set(out)

def normalized(found): return {(end,tuple(sorted(key.items()))) for end,key in found}

# Exhaustive anchored oracle comparison across all binary strings up to five chars.
sequences=[list(s) for n in range(1,5) for s in itertools.product((0,1),repeat=n)]
texts=[''.join(s) for n in range(0,6) for s in itertools.product('ab',repeat=n)]
anchored_cases=0
for labels in sequences:
    for text in texts:
        got_starts=set(peer.starts(labels,text))
        expected_starts=set()
        for start in range(len(text)+1):
            oracle=literal(labels,text,start)
            if oracle: expected_starts.add(start)
            got,_=peer.exact_parse(labels,text,start,cap=10000)
            if normalized(got)!=oracle: raise SystemExit(f'exact parse mismatch labels={labels} text={text!r} start={start} got={normalized(got)} expected={oracle}')
            anchored_cases+=1
        if not expected_starts <= got_starts: raise SystemExit(f'regex false negative labels={labels} text={text!r}: {expected_starts-got_starts}')

# All planted templates with every binary unit width 1..2 and all binary pads width 0..2.
units=[''.join(x) for n in (1,2) for x in itertools.product('ab',repeat=n)]
pads=[''.join(x) for n in range(3) for x in itertools.product('ab',repeat=n)]
planted=0
for labels in sequences:
    for units_for_labels in itertools.product(units,repeat=2):
        key={0:units_for_labels[0],1:units_for_labels[1]}
        emitted=''.join(key[c] for c in labels)
        for pre in pads:
            for suf in pads:
                text=pre+emitted+suf; start=len(pre)
                if start not in peer.starts(labels,text): raise SystemExit(f'planted false negative {labels} {key} {text!r} at {start}')
                planted+=1

# Escaping, DOTALL, homophones, overlapping lookahead, and final legal candidate offset.
special=[
    ([4,9,4],'.\\.',0),
    ([4,9], '\n.x',0),
    ([4,9,4], 'aaaa',0),
    ([4,9], 'zzab',2),
]
for labels,text,start in special:
    if start not in peer.starts(labels,text): raise SystemExit(f'special expected offset dropped: {labels},{text!r},{start}')
    if normalized(peer.exact_parse(labels,text,start)[0])!=literal(labels,text,start): raise SystemExit(f'special parse mismatch {labels},{text!r},{start}')
if peer.starts([4,9,4],'aaaa') != [0,1]: raise SystemExit('overlapping starts not all retained')
if peer.starts([4,9],'zzab')[-1] != 2: raise SystemExit('final legal start missing')
if peer.starts([4,9],'a') != []: raise SystemExit('out-of-bounds start retained')

# Independent implementation of the frozen shortest/earliest 3,2,1 policy.
def policy(bodies,max_tokens=12):
    allwins=[]
    for bi,body in enumerate(bodies):
        for start in range(len(body)):
            for width in range(1,min(max_tokens,len(body)-start)+1):
                labels=body[start:start+width]
                cons=sum(v-1 for v in __import__('collections').Counter(labels).values())
                allwins.append((width,bi,start,cons,labels))
    for threshold in (3,2,1):
        valid=[x for x in allwins if x[3]>=threshold]
        if valid:
            w,bi,st,cons,labs=min(valid,key=lambda x:(x[0],x[1],x[2]))
            return {'body_index':bi,'start':st,'width':w,'repeat_constraints':cons,'threshold':threshold,'labels':labs}
    body=bodies[0]
    return {'body_index':0,'start':0,'width':min(max_tokens,len(body)),'repeat_constraints':0,'threshold':0,'labels':body[:max_tokens]}
words=[list(s) for n in range(1,5) for s in itertools.product((0,1),repeat=n)]
selection_cases=0
for nbody in (1,2):
  for bodies in itertools.product(words,repeat=nbody):
    bodies=[list(b) for b in bodies]
    expected=policy(bodies)
    got=peer.choose_template(bodies)
    if got!=expected: raise SystemExit(f'template policy mismatch {bodies}: {got} != {expected}')
    selection_cases+=1
print(json.dumps({'status':'PASS','anchored_exact_parse_comparisons':anchored_cases,'planted_regex_cases':planted,'special_cases':len(special),'overlap_offsets':[0,1],'template_selection_cases':selection_cases,'python_optimization':sys.flags.optimize},sort_keys=True))
