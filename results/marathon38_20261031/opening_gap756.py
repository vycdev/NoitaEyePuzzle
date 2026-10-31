"""Complete saved-packet attribution with every imposed source equality."""
import sys,pathlib,textwrap
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common756 import *
import stage1_756 as T
clock('opening_aware_gap_before',True)
OE=[(OFF[i]+t,OFF[j]+t)for i,j in itertools.combinations(range(9),2)for t in range(fork(i,j))]
src=(P/'stage1_756.py').read_text();a=src.index(" jobs=load(Q/'generated/placement/jobs.json')");b=src.index(" print('gap complete',flush=True);cr=[]",a);block=textwrap.dedent(src[a:b]);assert "plain=shape(es);want=shape(wes)"in block
block=block.replace("plain=shape(es);want=shape(wes)","es=es+OE;wes=wes+OE;plain=shape(es);want=shape(wes)").replace("'J_GAP.json'","'J_GAP_OPENING_AWARE.json'").replace("'gap_rows.jsonl'","'opening_gap_rows.jsonl'")
empty=G/'opening_gap_empty';empty.mkdir(exist_ok=False)
for base in(P,empty):
 ctx=dict(T.__dict__);gg=G if base==P else empty/'generated';gg.mkdir(exist_ok=True);ctx.update(P=base,G=gg,OE=OE)
 def writer(name,value,base0=None):
  if name=='J_GAP_OPENING_AWARE.json':value=dict(value,status='LATE_DESCRIPTIVE',source_equality_scope='All imposed opening + map + realized/wanted site equalities; no global named-letter accidental joins. Original map/site-only attribution remains preserved separately.',initial_label=load(P/'J_GAP.json')['label'],selection_influence=False)
  save(name,value,base if base0 is None else base0)
 ctx['save']=writer;exec(compile(block,'opening_gap_saved_chunk','exec'),ctx)
assert objsha(load(P/'J_GAP_OPENING_AWARE.json'))==objsha(load(empty/'J_GAP_OPENING_AWARE.json'))
save('J_GAP_OPENING_AWARE_REBUILD.json',dict(status='PASS',canonical_equal=True,rows=sum(1 for _ in stream(G/'opening_gap_rows.jsonl')),new_draws=0,initial_scope_label=load(P/'J_GAP.json')['label'],full_source_label=load(P/'J_GAP_OPENING_AWARE.json')['label'],equalities='opening tree + map + sites',empty_directory=str(empty.relative_to(ROOT))))
clock('opening_aware_gap_checkpoint',True)
