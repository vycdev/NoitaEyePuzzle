import itertools, importlib.util, json, sys
from pathlib import Path
from collections import Counter
if sys.flags.optimize!=0: raise SystemExit('optimizations must be disabled')
spec=importlib.util.spec_from_file_location('peer_template',Path('scratch/variable_unit_local_template_v1/attempt_03/run.py')); peer=importlib.util.module_from_spec(spec); spec.loader.exec_module(peer)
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
    visit(0,start); return set(out)
def normalized(found): return {(end,tuple(sorted(key.items()))) for end,key in found}
seqs=[list(s) for n in range(1,5) for s in itertools.product((0,1),repeat=n)]
texts=[''.join(s) for n in range(6) for s in itertools.product('ab',repeat=n)]
anchored=0
for labels in seqs:
 for text in texts:
  candidates=set(peer.starts(labels,text)); expected_starts=set()
  for start in range(len(text)+1):
   expected=literal(labels,text,start)
   if expected: expected_starts.add(start)
   got,_=peer.exact_parse(labels,text,start,cap=10000)
   if normalized(got)!=expected: raise SystemExit(f'exact_parse mismatch {labels=} {text=} {start=}')
   anchored+=1
  if not expected_starts<=candidates: raise SystemExit(f'regex false negative {labels=} {text=} {expected_starts-candidates}')
units=[''.join(x) for n in (1,2) for x in itertools.product('ab',repeat=n)]
pads=[''.join(x) for n in range(3) for x in itertools.product('ab',repeat=n)]
planted=0
for labels in seqs:
 for uv in itertools.product(units,repeat=2):
  key={0:uv[0],1:uv[1]}; emitted=''.join(key[c] for c in labels)
  for pre in pads:
   for suf in pads:
    text=pre+emitted+suf; st=len(pre)
    if st not in peer.starts(labels,text): raise SystemExit(f'planted false negative {labels=} {key=} {text=} {st=}')
    planted+=1
special=[([4,9,4],'.\\.',0),([4,9],'\n.x',0),([4,9,4],'aaaa',0),([4,9],'zzab',2)]
for labels,text,st in special:
 if st not in peer.starts(labels,text): raise SystemExit(f'special false negative {labels=} {text=} {st=}')
 if normalized(peer.exact_parse(labels,text,st)[0])!=literal(labels,text,st): raise SystemExit('special parse mismatch')
if peer.starts([4,9,4],'aaaa') != [0,1] or peer.starts([4,9],'zzab')[-1]!=2 or peer.starts([4,9],'a')!=[]: raise SystemExit('overlap/end boundary failure')
# Exhaustively audit chooser against advertised global shortest/earliest policy; collect divergences.
def policy(bodies,max_tokens=12):
 windows=[]
 for bi,body in enumerate(bodies):
  for width in range(1,min(max_tokens,len(body))+1):
   for st in range(len(body)-width+1):
    labs=body[st:st+width]; cons=sum(c-1 for c in Counter(labs).values()); windows.append((width,bi,st,cons,labs))
 for threshold in (3,2,1):
  cand=[x for x in windows if x[3]>=threshold]
  if cand:
   w,bi,st,cons,labs=min(cand,key=lambda x:(x[0],x[1],x[2]))
   return {'body_index':bi,'start':st,'width':w,'repeat_constraints':cons,'threshold':threshold,'labels':labs}
 body=bodies[0];return {'body_index':0,'start':0,'width':min(max_tokens,len(body)),'repeat_constraints':0,'threshold':0,'labels':body[:max_tokens]}
words=[list(s) for n in range(1,5) for s in itertools.product((0,1),repeat=n)]
selection=0;mismatches=[]
for nb in (1,2):
 for tup in itertools.product(words,repeat=nb):
  bodies=[list(x) for x in tup]; got=peer.choose_template(bodies); want=policy(bodies); selection+=1
  if got!=want and len(mismatches)<5:mismatches.append({'bodies':bodies,'got':got,'expected':want})
if not mismatches: raise SystemExit('expected chooser discrepancy was not reproduced')
print(json.dumps({'status':'CORE_PASS_POLICY_FAIL','anchored_exact_parser_cases':anchored,'planted_regex_embeddings':planted,'special_cases':len(special),'selection_collections':selection,'selection_mismatch_count_at_least':len(mismatches),'first_selection_mismatches':mismatches,'python_optimization':sys.flags.optimize},sort_keys=True))
