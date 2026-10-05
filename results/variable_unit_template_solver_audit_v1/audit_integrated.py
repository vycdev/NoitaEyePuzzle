import ast, collections, importlib.util, itertools, json, sys
from pathlib import Path
if sys.flags.optimize!=0: raise SystemExit('optimizations must be disabled')
p=Path('scratch/variable_unit_template_solver_v1/solver.py')
spec=importlib.util.spec_from_file_location('integrated',p); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
def literal_starts(labels,text,maxw):
 out=set(); key={}
 def rec(i,pos):
  if i==len(labels): out.add(start); return
  c=labels[i]
  if c in key:
   u=key[c]
   if text.startswith(u,pos):rec(i+1,pos+len(u))
  else:
   for w in range(1,maxw+1):
    u=text[pos:pos+w]
    if len(u)==w:
     key[c]=u;rec(i+1,pos+w);del key[c]
 for start in range(len(text)+1): rec(0,start)
 return out
# Exact chooser policy oracle over 930 collections.
def selector_oracle(bodies,max_tokens=12):
 wins=[]
 for bi,b in enumerate(bodies):
  for width in range(1,min(max_tokens,len(b))+1):
   for st in range(len(b)-width+1):
    labs=b[st:st+width]; constraints=sum(v-1 for v in collections.Counter(labs).values())
    wins.append((width,bi,st,constraints,labs))
 for threshold in (3,2,1):
  valid=[w for w in wins if w[3]>=threshold]
  if valid:
   width,bi,st,c,labs=min(valid,key=lambda x:(x[0],x[1],x[2]))
   return {'body_index':bi,'start':st,'width':width,'repeat_constraints':c,'threshold':threshold,'labels':list(labs)}
 b=bodies[0];return {'body_index':0,'start':0,'width':min(max_tokens,len(b)),'repeat_constraints':0,'threshold':0,'labels':list(b[:max_tokens])}
words=[list(s) for n in range(1,5) for s in itertools.product((0,1),repeat=n)]
selector_cases=0
for nb in (1,2):
 for tup in itertools.product(words,repeat=nb):
  bodies=[list(x) for x in tup]
  if mod.select_local_template(bodies)!=selector_oracle(bodies):raise SystemExit(f'chooser mismatch {bodies}')
  selector_cases+=1
# Independent literal source-start oracle over escaped punctuation, newline, all max unit widths.
sequences=[list(s) for n in range(1,5) for s in itertools.product((0,1),repeat=n)]
texts=[''.join(s) for n in range(5) for s in itertools.product(('a','.','\\','\n'),repeat=n)]
regex_cases=0
for maxw in (1,2,3):
 for labels in sequences:
  for text in texts:
   literal=literal_starts(labels,text,maxw)
   candidates=set(mod.local_template_starts(labels,text,maxw))
   if not literal<=candidates:raise SystemExit(f'filter false negative labels={labels} text={text!r} width={maxw}: {literal-candidates}')
   regex_cases+=1
# Confirm implementation mechanics directly: no parse captures escape local_template_starts;
# its output derives only from offsets. Branch split only swaps first anchor start source.
src=p.read_text(encoding='utf-8'); astmod=ast.parse(src)
funcs={n.name:n for n in astmod.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
local=ast.get_source_segment(src,funcs['local_template_starts'])
solve=ast.get_source_segment(src,funcs['solve'])
if 'groupdict' in local or 'groups(' in local or '.group(' in local: raise SystemExit('captured regex parse consumed')
if 'return [m.start() for m in pattern.finditer(text)]' not in local:raise SystemExit('offset list behavior changed')
if 'candidate_starts=template_starts if not key else range(len(text))' not in solve:raise SystemExit('template start filter is not conditioned solely on empty key')
if 'widths=(len(key[c]),) if bound else range(1,max_unit_length+1)' not in solve:raise SystemExit('full width enumeration absent from anchor search')
if 'for width in widths:' not in solve:raise SystemExit('anchor width loop absent')
if 'anchor(bi)' not in solve:raise SystemExit('subsequent original anchor selection absent')
print(json.dumps({'status':'PASS','chooser_cases':selector_cases,'regex_oracle_cases':regex_cases,'literal_start_false_negatives':0,'max_widths':[1,2,3],'text_alphabet':['a','.', '\\','newline'],'python_optimization':sys.flags.optimize,'source_filter_mechanics':'key-empty only; offsets only; all widths retained; later original anchor restored'},sort_keys=True))
