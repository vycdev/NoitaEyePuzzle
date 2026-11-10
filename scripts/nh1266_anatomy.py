"""Post-seal input-only diagnosis of the exact reset layer; no full-key fit."""
from nh1266_puzzle import *
def main():
 clock('post_seal_reset_anatomy');rows=[]
 for path in sorted(R.glob('GRADE_pilot*.json')):
  stage=path.stem[6:];assert (R/('SEAL_'+stage+'.json')).exists()
  for c in read(R/('INPUTS_'+stage+'.json'))['cases']:
   if c['type']!='plant':continue
   p=read(ROOT/c['input']['path']);n=p.get('n',83);a=p.get('a',27);rs=model.banks(n,a);mapping={};seen={}
   for text,ct in zip(p['crib'],p['ciphertext']):
    y=ct[0];v=rs[text[0]];assert mapping.get(y,v)==v and seen.get(v,y)==y;mapping[y]=v;seen[v]=y
   missing=[y for y in range(n) if y not in mapping];vals=[v for v in range(n) if v not in seen];q=[mapping.get(y,-1) for y in range(n)]
   for y,v in zip(missing,vals):q[y]=v
   T=[p.get('fixed_actions',{}).get(str(j),list(range(n))) for j in range(a)];prefix=dict(p,crib=[r[:1] for r in p['crib']],ciphertext=[r[:1] for r in p['ciphertext']],copies=[]);key=dict(T=T,q=q,plaintext=prefix['crib']);model.verify(prefix,key)
   # All unobserved names can be permuted freely for this one-letter prefix,
   # keeping the above legal moves fixed. This is not full-text equivalence.
   wp=G/'replay'/(c['tag']+'.reset_witness.json');write(wp,dict(input=prefix,key=key));o=read(G/'outputs'/(c['tag']+'.json'));lp=read(str(G/'outputs'/(c['tag']+'.json'))+'.layers.json');first=lp['layers'][0] if lp['layers'] else {};rows.append(dict(tag=c['tag'],prefix_physical_pull_decode_verified=True,forced_names=len(mapping),unused_names=len(missing),conditional_free_name_completions=str(math.factorial(len(missing))),log2_completions=math.lgamma(len(missing)+1)/math.log(2),original_first_layer=first and {k:v for k,v in first.items() if k!='model'},witness=pin(wp),full_text_certificate=False,solver_status=o['status']))
 dump('RESET_ANATOMY1266',dict(utc=utc(),post_seal=True,no_retained_answers_read=True,rows=rows,scope='Analytical witness for only the first observation of each reset. No solver rerun, no whole-text fit, no new validation credit.'))
if __name__=='__main__':main()
