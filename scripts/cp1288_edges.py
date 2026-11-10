"""Sound assumption provenance for TCCORE domain propagation.

Each domain restriction carries a sufficient (not minimal) set of negative
support-member assumptions. A contradiction yields a valid support cut.
Outside row r fixes itself; excluding an outside image c from another row
uses c's fixed row plus the permutation constraint. Word/action propagation
unions antecedent explanations. Hard card names, graph equations, reader
legality, bijection and exact width require no retractable assumption.
"""
from cp1288_exact import *
class EdgeSupportWords(SupportWords):
 def setup_domains(self):
  self.explanation=None
  try:super().setup_domains()
  except Contradiction as e:
   # Only these two initial failures depend on a restricted support pool.
   # Card-name anchors, fixed moves, text/copy and graph conflicts are hard.
   if str(e)not in ('POOL_TOO_SMALL','NO_LEGAL_ACTION_IMAGE'):self.explanation=0
   raise
  n=self.n
  self.word_why={r:0 for r in self.roots};self.action_why=[]
  for j,rows in enumerate(self.action_domains):
   outside=set(range(n))-set(self.pool.get(j,[]))
   all_outside=sum(1<<(j*n+c)for c in outside)if j not in self.fixed else 0
   self.action_why.append([0 if j in self.fixed else (1<<(j*n+r)if r in outside else all_outside)for r in range(n)])
 def fail(self,reason,why):
  self.explanation=why;raise Contradiction(reason)
 def propagate(self):
  self.phase='exact_domain_propagation_with_assumption_provenance';n=self.n
  queue=collections.deque(range(len(self.edges)));queued=set(queue);dirty=set(range(self.a))
  def enqueue(indices):
   for i in indices:
    if i not in queued:queued.add(i);queue.append(i)
  def trim_node(r,mask,why):
   new=self.domains[r]&mask
   if not new:self.fail('EMPTY_WORD_DOMAIN',self.word_why[r]|why)
   if new!=self.domains[r]:
    self.word_why[r]|=why
    self.stats['word_values_removed']+=self.domains[r].bit_count()-new.bit_count();self.domains[r]=new;enqueue(self.adj[r])
  def trim_action(j,r,mask,why):
   old=self.action_domains[j][r];self.conflict_action=(j,r,old,mask);new=old&mask
   if not new:self.fail('EMPTY_ACTION_DOMAIN',self.action_why[j][r]|why)
   if old!=new:
    self.action_why[j][r]|=why
    self.stats['action_values_removed']+=old.bit_count()-new.bit_count();self.action_domains[j][r]=new;dirty.add(j);enqueue(self.label_edges[j])
  while queue or dirty:
   self.check()
   while dirty:
    j=dirty.pop();self.failure_phase='action_feedback';self.failure_letter=j;rows=self.action_domains[j];singles={};columns=[[]for _ in range(n)]
    for r,d in enumerate(rows):
     if d.bit_count()==1:
      if d in singles:self.fail('DUPLICATE_ACTION_IMAGE',self.action_why[j][r]|self.action_why[j][singles[d]])
      singles[d]=r
     for v in bits(d):columns[v].append(r)
    occupied=sum(singles);singleton_why=0
    for r in singles.values():singleton_why|=self.action_why[j][r]
    for r,d in enumerate(rows):
     if d.bit_count()>1:trim_action(j,r,~occupied,singleton_why)
    all_why=0
    for why in self.action_why[j]:all_why|=why
    for v,rs in enumerate(columns):
     if not rs:self.fail('EMPTY_ACTION_COLUMN',all_why)
     if len(rs)==1:trim_action(j,rs[0],1<<v,all_why)
    if j not in self.fixed:
     moved=[r for r,d in enumerate(rows)if not d&(1<<r)]
     optional=[r for r,d in enumerate(rows)if d&(1<<r)and d!=(1<<r)]
     required=self.p['support']-len(moved);all_why=0
     for why in self.action_why[j]:all_why|=why
     if required<0 or required>len(optional):self.fail('SUPPORT_CARDINALITY',all_why)
     if required==0:
      for r in optional:trim_action(j,r,1<<r,all_why)
     elif required==len(optional):
      for r in optional:trim_action(j,r,~(1<<r),all_why)
   if not queue:continue
   i=queue.popleft();queued.remove(i);u,j,v=self.edges[i];du=self.domains[u];dv=self.domains[v]
   self.failure_phase='word_edge';self.failure_letter=j;self.conflict_edge=(u,j,v,du,dv);rows=self.action_domains[j];fu=0;fv=0
   why=self.word_why[u]|self.word_why[v]
   for r in bits(du):
    why|=self.action_why[j][r]
    images=rows[r];shifted=((images<<1)&((1<<n)-1))|(images>>(n-1));possible=shifted&dv
    if possible:fu|=1<<r;fv|=possible
   trim_node(u,fu,why);trim_node(v,fv,why)
   du=self.domains[u];dv=self.domains[v];why=self.word_why[u]|self.word_why[v]
   if du.bit_count()==1:
    r=du.bit_length()-1;back=(dv>>1)|((dv&1)<<(n-1));trim_action(j,r,back,why)
   if dv.bit_count()==1:
    image=(dv.bit_length()-2)%n
    for r,d in enumerate(rows):
     if not du&(1<<r)and d&(1<<image):trim_action(j,r,~(1<<image),why)
   self.stats['arc_visits']+=1
  self.stats['remaining_word_values']=sum(v.bit_count()for v in self.domains.values())
  self.stats['singleton_word_nodes']=sum(v.bit_count()==1 for v in self.domains.values())
  self.stats['remaining_action_values']=sum(v.bit_count()for row in self.action_domains for v in row)
