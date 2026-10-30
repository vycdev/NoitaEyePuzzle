"""Exact supplied-key edge coordinates; separates genuine covariance from discovery."""
from common704 import *
from counters704 import inv,lcp,isae

def analyze(packets,scores):
 by={(r['trial'],r['id']):r for r in scores};result={}
 for scope in ('all','en','fi'):
  result[scope]={}
  for arm in ARMS[:2]:
   totals=collections.Counter();jhist=collections.Counter()
   for p in packets:
    if p['control'] or p['id']!=arm or (scope!='all' and p['language']!=scope):continue
    totals['blocks']+=1;k=p['key'];A=k['A'];back=inv(k['deck']);coordinates=[];states=[]
    f=lambda a:(2*a)%(2*A-7) if arm=='EDGE_FOLD' else a
    for w,S in zip(p['pt'],p['S']):
     coords=[];state=[];q=h=past=0
     for t,a in enumerate(w):
      # Independent closed form against chronological dynamics.
      expected=(t+past+(w[t-1] if t else 0)+a)%83
      assert expected==(q+a)%83==back[S[t]];coords.append(expected);state.append((q,h));q,h=(q+a+f(h)+1)%83,a
      if t:past+=w[t-1]+f(w[t-1])
     coordinates.append(coords);states.append(state);totals['closed_form_characters']+=len(w)
    maps=[];translated=[]
    for h in p['H']:
     delta={(back[b]-back[a])%83 for a,b in h['arrows']};istrans=len(delta)==1;maps.append(dict(h['arrows']));translated.append(istrans);totals['passages']+=1;totals['translation_compatible']+=istrans
     i,j=h['i'],h['j'];s,t=h['start'],h['other_start'];length=h['length'];same=p['pt'][i][s:s+length]==p['pt'][j][t:t+length];previous=(s==t==0) or (s>0 and t>0 and p['pt'][i][s-1]==p['pt'][j][t-1])
     totals['same_plaintext_passages']+=same;totals['settled_same_plaintext_passages']+=same and previous;totals['nontranslation_first_register_transient']+=same and not previous and not istrans;totals['nontranslation_other_passages']+=not same and not istrans
     if same and previous:assert istrans
    nc=pure=0
    for i,fm in enumerate(maps):
     for j,gm in enumerate(maps[:i]):
      if isae(p['H'][i]) and isae(p['H'][j]):continue
      for a in fm.keys()&gm.keys():
       if gm[a] in fm and fm[a] in gm:
        unequal=fm[gm[a]]!=gm[fm[a]];nc+=unequal;pure+=unequal and translated[i] and translated[j]
    assert pure==0 and nc==by[p['trial'],arm]['noncommuting'];totals['noncommuting_arrows']+=nc;totals['pure_translation_noncommuting']=0
    anyrun=False
    for i,j in itertools.combinations(range(9),2):
     w,v=p['pt'][i],p['pt'][j];d=lcp(w,v);common=0
     for t in range(d+1,min(len(w),len(v))):
      if w[t]!=v[t]:break
      common+=1
     totals['isolated_fork_common_suffix_positions']+=min(common,64)
     for lag in range(1,min(common,64)+1):assert p['S'][i][d+lag]!=p['S'][j][d+lag]
     vhit=[p['S'][i][d+lag]==p['S'][j][d+lag] for lag in range(1,min(65,len(w)-d,len(v)-d))]
     start=0
     for hit,group in itertools.groupby(vhit):
      length=len(list(group))
      if hit and length>=13:
       anyrun=True;totals['postfork13_runs']+=1;t=d+1+start;same=w[t:t+length]==v[t:t+length];equalstate=states[i][t]==states[j][t]
       totals['run13_same_plaintext_equal_state']+=same and equalstate;totals['run13_other']+=not(same and equalstate)
      start+=length
    assert anyrun==by[p['trial'],arm]['run13'];totals['groups_with_run13']+=anyrun
   result[scope][arm]=dict(totals)
 return result

if __name__=='__main__':
 clock('map_audit_before');base=G/'main';save('MAP_RETURN_AUDIT.json',dict(status='PASS',scopes=analyze(rows(base/'packets.jsonl'),rows(base/'rows.jsonl')),interpretation='All genuine settled common-input maps commute. Nonzero measured canonical NC requires at least one nontranslation map, which is either first-register transient or outside equal-input premise. Isolated-fork positions have zero return by exhaustive checks on every sampled actual source; later multi-letter cancellations remain permitted.'));clock('map_audit_checkpoint')
