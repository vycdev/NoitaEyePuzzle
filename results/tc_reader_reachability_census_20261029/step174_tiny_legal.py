import itertools,json,math,pathlib
P=pathlib.Path(__file__).resolve().parent
read=[0,1];u=[[1,2,3,0,4,5],[3,0,1,2,4,5]];v=[x[:] for x in u];v[0][4],v[0][5]=v[0][5],v[0][4]
assert all(a[r]!=read[i] for i,a in enumerate(u) for r in read)
assert all(a[r]!=read[i] for i,a in enumerate(v) for r in read)
assert all(u[i][r]==v[i][r] for i in range(2) for r in range(4)) and u!=v
def physical(actions,w):
 d=list(range(6));out=[]
 for a in w:
  out.append(d[read[a]]);d=[d[z] for z in actions[a]]
 assert all(x!=y for x,y in zip(out,out[1:]));return out
count=0
for n in range(7):
 for word in itertools.product(range(2),repeat=n):
  assert physical(u,word)==physical(v,word);count+=1
(P/'TINY_LEGAL.json').write_text(json.dumps({'readers':read,'actions':u,'alternative':v,'reader_reachable':[0,1,2,3],'words_through_length':6,'words_checked':count,'no_double_universal':True,'fixed_S_exact_m_claim':False},indent=2)+'\n')
