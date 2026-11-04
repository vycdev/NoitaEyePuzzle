"""Replay saved task-owned tables/packets into a fresh ignored directory; no solver."""
from cr1036_models import *
from cr1036_physical import physical
from cr1036_nulls import null
import argparse,shutil

def main():
 clock('regeneration_before')
 ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);args=ap.parse_args();dest=(ROOT/args.output).resolve();assert dest.is_relative_to(G)and not dest.exists();dest.mkdir(parents=True);matched=[]
 # Rebuild each normal admitted table independently of the saved bytes.
 for m in read(R/'PRICING1036.json')['admitted']:
  p=dest/(m+'.actions');p.write_bytes(b''.join(pull(m,83,27,x,k,z)for x,k,z in itertools.product(range(27),repeat=3)));assert sha(p)==sha(tablepath(m));matched.append(pin(p))
 # Every native packet can be regenerated exactly from its parsed compact tokens;
 # independently verify pilot plant encryption with the saved public-source seeds.
 ctx={};definitions(ROOT/'scripts/cr1033_recount.py',['parse_many'],ctx);ctx['Path']=Path
 for row in(G/'CALLS1036.jsonl').read_text().splitlines():
  c=json.loads(row);p=dest/(c['name']+'.in');ps=ctx['parse_many'](c['input']['path']);
  for v in ps:
   if v['cap'].is_integer():v['cap']=int(v['cap'])
  p.write_text(''.join(encode(v)for v in ps));assert sha(p)==c['input']['sha256'];matched.append(pin(p))
 # Seed replay for all four sources, unknown keys and matched synthetic nulls.
 from cr1036_pilot import synthetic_null
 ctx=dict(random=random,itertools=itertools,collections=collections,GEN=G,LENGTHS=L,SHAPE=SHAPE);tree=ast.parse((ROOT/'scripts/rt1023_sources.py').read_text());ctx['COPIES']=next(ast.literal_eval(n.value)for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='COPIES'for t in n.targets));definitions(ROOT/'scripts/rt1023_sources.py',['target_lcp','lcp','plant_text'],ctx)
 f=read(R/'PILOT_PROTOCOL1036.json');replayed=0
 for j,(m,bid)in enumerate(zip(f['chosen_variants'],f['books'])):
  text,source=ctx['plant_text'](bid,27,1036210000+j);rng=random.Random(1036220000+j);q=list(range(83));rng.shuffle(q);w=[rng.randrange(27),rng.randrange(27),0,0];ct=physical(m,83,27,w,q,text=text)[1];ans=read(G/f'answers/pilot{j}.json');assert dict(model=m,w=w,q=q,text=text,source=source,ct=ct)==ans;cr=[b[:s]for b,s in zip(text,SHAPE)];assert packet(ct,cr)==read(G/f'inputs/pilot{j}_plant.json')
  for i in range(4):
   child,cert=synthetic_null(ct,1036230000+4*j+i);assert packet(child,cr)==read(G/f'inputs/pilot{j}_null{i}.json');assert cert==read(G/f'inputs/pilot{j}_null{i}_cert.json');replayed+=1
 write(R/'REGENERATION1036.json',dict(status='PASS',normal_tables=len(f['admitted']),native_packet_files=len(matched)-len(f['admitted']),source_key_cases=4,synthetic_null_seed_replays=replayed,output=str(dest),scope='No solver or extra statistical power; exact token packet replay plus independent source/key/ciphertext/null seed reconstruction. Actual Eye nulls independently recertified by recount, not regenerated here.'))
 clock('regeneration_complete',files=len(matched),null_seed_replays=replayed)
 print('REGENERATION PASS',len(matched),replayed,flush=True)
if __name__=='__main__':main()
