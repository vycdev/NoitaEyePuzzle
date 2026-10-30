from engine665 import *
clock('supplementary_mutants_before')
S=[[0]*o+[i]*(i+1)+[1]*(i+2) for i,o in enumerate(OPEN)];h=dense(S);d=decomp(h);N=int(h.sum());v=h.sum(axis=0);obs=np.count_nonzero(v)
wrong_open=np.zeros((9,83),int)
for i,(seq,o) in enumerate(zip(S,OPEN)):
 for a in seq[o-1:]:wrong_open[i,a]+=1
wrong_zeros=sum((int(x)-N/obs)**2/(N/obs) for x in v if x)
assert abs(decomp(wrong_open)['b']-d['b'])>1e-6 and abs(wrong_zeros-d['b'])>1e-6 and abs(sum(d['self'])-d['b'])>1e-6
assert np.median([0,100,100])-np.median([0,0,100])!=np.median([0,100,0])
base={'trial':1,'stage':'fixture','language':'en','book':{'id':1},'source_hash':'fixture','pt':[[0]*len(s) for s in S],'S':S,'key':{'deck':[0]},'control':False}
p=[dict(base,id=a) for a in ('R_6_3','K0')];r=[{'trial':1,'id':a,'group_corner':True,'b':0} for a in ('R_6_3','K0')]
for name,ps,rs in [('empty',[],[]),('missing_row',p,r[:1]),('duplicate_row',p,r+[r[0]]),('role', [dict(p[0],control=True),p[1]],r)]:
 try:writer(ps,rs,[1],G/'mutant_should_not_write');raise AssertionError(name+' survived')
 except ValueError:pass
assert not (G/'mutant_should_not_write').exists()
dump(D/'SUPPLEMENTARY_MUTANTS.json',{'timing':'post-census; supplements, does not retroactively upgrade pre-census controls','wrong_opening_b':decomp(wrong_open)['b'],'omitted_zero_labels_b':wrong_zeros,'no_cross_b':sum(d['self']),'correct_b':d['b'],'wrong_median_addition':'rejected','actual_writer_empty_missing_duplicate_role':'rejected'});clock('supplementary_mutants_checkpoint')
