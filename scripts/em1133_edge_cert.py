from em1133_refine import *
def main():
 clock('edge_literal_certificate_before');facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts'];keys=read(G/'EDGE_ROTORS_core_keys.json');rows=[]
 for k in range(4):
  todo=[];refs=[]
  for key in keys:
   if key[0]!=k:continue
   _,u,v=key;p=pow(u,-1,83)
   for fi,f in enumerate(facts):
    g,h,c,d=f['edge'];x=p*(g-v)%83;y=p*(h-v)%83
    if c:x=chart(c,k).index(x)
    if d:y=chart(d,k).index(y)
    # Use t=48 at chart boundary, and a legal fixed tail clock60 otherwise.
    t=48 if c!=d else 60 if c else 20
    todo.append([x,y,t]);refs.append((key,fi,c,d,t))
  if not todo:continue
  text=f'{k} {len(todo)}\n'+' '.join(map(str,sizes('EDGE_ROTORS')))+'\n'+'\n'.join(' '.join(map(str,r)) for r in todo)+'\n'
  out=subprocess.run([str(G/'edge_witness')],input=text,text=True,capture_output=True,timeout=120);assert out.returncode==0,(k,out.returncode);words=json.loads(out.stdout);assert len(words)==len(refs)
  for word,(key,fi,c,d,t) in zip(words,refs):
   b=d if c!=d else c;ct=literal2('EDGE_ROTORS',key,[[] for _ in range(b)]+[word])[b];assert ct[t:t+2]==facts[fi]['edge'][:2];rows.append(dict(key=key,fact=fi,body=b,clock=t,word=word))
 write(G/'edge_literal_edge_witnesses.json',rows);write(R/'EDGE_LITERAL_CERT1133.json',dict(keys=len(keys),facts_per_key=241,witnesses=len(rows),artifact=pin(G/'edge_literal_edge_witnesses.json'),independent_literal_reencryption=True,scope='Every conservative-screen survivor realizes every fact individually in its exact chart context. Combined with rejection certificates this proves the exact per-edge survivor count, never a common whole-packet source.'))
 clock('edge_literal_certificate_complete')
if __name__=='__main__':main()
