"""Post-seal W4 relaxation-versus-annealing loss diagnosis, never a retune."""
from hw1321_run import *
def ctype(row):
 s=support(row);d=defect(row)
 return 'identity'if s==0 else'swap'if d==1 else'triple'if s==3 else'four_cycle'if d==3 else'double_swap'
def run():
 clock('loss_diagnosis_before');rows=[]
 for r in read(R/'PILOT.json')['rows']:
  tag=r['tag'];p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(p['answer_tag']+'.json'));o=read(G/'outputs'/(tag+'.json'));path=G/'tmp'/(tag+'.true.warm');keyfile(path,a['key'])
  native_input(p,str(path)+'.in');child([G/'wide',str(path)+'.in',G/f'lm_{p["language"]}.bin',str(path)+'.out',0,1283,path],tag+'_true_objective',15)
  true=parse(str(path)+'.out');assert certificate(p,true['key'],true['plaintext'])and true['plaintext']==a['plaintext']
  freq=collections.Counter(x for row in a['plaintext']for x in row[:-1]);per=[]
  for rank in r['true_move_ranks']:
   j=rank['letter'];per.append(dict(rank,letter_char=ABC[j],nonterminal_uses=freq[j],true_type=ctype(a['key']['T'][j]),warm_type=ctype(o['warm']['key']['T'][j]),final_type=ctype(o['key']['T'][j]),warm_exact=o['warm']['key']['T'][j]==a['key']['T'][j],final_exact=o['key']['T'][j]==a['key']['T'][j]))
  rows.append(dict(tag=tag,language=p['language'],correct=r['correct'],certificate=r['certificate'],true_objective=true['objective'],selected_objective=r['objective'],physical_objective_gap=true['objective']-r['objective'],warm_names=r['warm_names'],final_names=r['names'],warm_exact_moves=r['warm_exact_moves'],final_exact_moves=r['exact_move_rows'],final_physical_supplied_misses=r['known']-r['crib_hits'],true_move_marginal_maxima=sum(x['true_maximum']for x in per if x['letter']),per_letter=per))
 dump('LOSS_DIAGNOSIS',dict(rows=rows,topK=False,explanation='True-row ranks use exhaustive legal W4 marginal scoring, not an unsearched menu. A nonmaximal true row is lost in the unchanged projected smoother; incorrect final names/moves and a positive physical objective gap measure unrepaired annealing loss. Exact-row differences alone do not imply text failure: unused rows or equivalent keys can differ. Supplied whole text is forced in projections and only a legal exact physical replay counts. No answer-based solver change or reselection.'))
 plants=read(R/'PLANTS.json');main=[r for r in plants['plants']if r['tag'].startswith('w4_')]
 dump('W4_REJECTION',dict(pilot_proposals=sum(r['draws']for r in main),pilot_rejections=sum(r['rejections']for r in main),pilot_rejection_rate=sum(r['rejections']for r in main)/sum(r['draws']for r in main),pilot_outside_counts=[r['outside_L1249']for r in main],denominator='Includes one fixed identity row0 attempt per key; each other accepted row contributes one success.'))
 clock('loss_diagnosis_checkpoint');print('DIAGNOSIS_DONE',flush=True)
if __name__=='__main__':run()
