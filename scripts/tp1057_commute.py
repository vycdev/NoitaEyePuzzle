"""Stage4only: label-invariant obstruction for arithmetic passage translations."""
from tp1057_common import *
def count(maps):
 rows=[];comparisons=failures=extra_comparisons=extra_failures=0
 for i,j in itertools.combinations(range(len(maps)),2):
  f=dict(maps[i]['arrows']);g=dict(maps[j]['arrows'])
  for x in range(83):
   if x not in g or g[x]not in f or x not in f or f[x]not in g:continue
   fg=f[g[x]];gf=g[f[x]];bad=fg!=gf;comparisons+=1;failures+=bad;extra=not maps[i].get('ae',False)or not maps[j].get('ae',False);extra_comparisons+=extra;extra_failures+=extra and bad
   if bad:rows.append(dict(i=i,j=j,x=x,g_x=g[x],f_g_x=fg,f_x=f[x],g_f_x=gf,extra_dependent=extra))
 return dict(comparisons=comparisons,failures=failures,extras_comparisons=extra_comparisons,extras_failures=extra_failures,witnesses=rows)
def main():
 clock('stage4_commutation_before');assert(R/'PILOT1057.json').exists(),'StructuralEye-mapcheck belongs toStage4after pilot seal and grading'
 path=ROOT/'results/passage_map_group_structure_20261029/MAPS.json';raw=subprocess.check_output(['git','show','HEAD:'+str(path.relative_to(ROOT))]);maps=json.loads(raw);assert len(maps)==18
 first=count(maps);assert first['failures']>0
 # Independent direct list lookup of every jointly defined square.
 direct=[]
 for i,j in itertools.combinations(range(18),2):
  for x in range(83):
   def apply(h,y):return next((b for a,b in h['arrows']if a==y),None)
   fx=apply(maps[i],x);gx=apply(maps[j],x)
   if fx is None or gx is None:continue
   fg=apply(maps[i],gx);gf=apply(maps[j],fx)
   if fg is not None and gf is not None:direct.append((i,j,x,fg!=gf))
 assert len(direct)==first['comparisons']and sum(r[3]for r in direct)==first['failures']
 rng=random.Random(1057900000);phi=list(range(83));rng.shuffle(phi);relabeled=[dict(h,arrows=[[phi[x],phi[y]]for x,y in h['arrows']])for h in maps];second=count(relabeled)
 assert all(first[k]==second[k]for k in ['comparisons','failures','extras_comparisons','extras_failures'])
 inv={v:k for k,v in enumerate(phi)};controls=[]
 for k in range(4):
  translated=[]
  for h in maps:
   shift=rng.randrange(1,83);translated.append(dict(h,arrows=[[x,inv[(phi[x]+shift)%83]]for x,_ in h['arrows']]))
  z=count(translated);assert z['failures']==0;controls.append(dict(control=k,comparisons=z['comparisons'],failures=0))
 write(R/'NEXT1054_VERDICT1057.json',dict(verdict='REFUTED',scope='1054NEXTrestrictedtoQROW/TRIROWsource-contextarithmeticwithonecommonunknown glyph-coordinate labelling; not every source-contextcipher or independentcontextchart.',source=dict(path=str(path.relative_to(ROOT)),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)),all_maps=first,independent_recount=True,random_conjugation_invariance=True,translation_controls=controls,historical_comparison=dict(extras_failures=119,extras_comparisons=173,match=(first['extras_failures'],first['extras_comparisons'])==(119,173)),proof='For anybijectionphi, ifeachmapis phi^-1(x->x+d_i)phi, every jointlydefinedsquare mustclose: f(g(x))=g(f(x)). Recordedunequal endpointsarefixedbyobservedarrows and surviveallcompletions/relabelings. Thusnosuchcommonlabellingexists. QROW/TRIROW copiedspans withsynchronizedsourcecontextgiveconstanttranslations, includingtheirinteriorrestrictions.',no_decoding=True,no_eye_ciphertext_read=True))
 clock('stage4_commutation_checkpoint',verdict='REFUTED',comparisons=first['comparisons'],failures=first['failures'],extras_comparisons=first['extras_comparisons'],extras_failures=first['extras_failures'])
if __name__=='__main__':main()
