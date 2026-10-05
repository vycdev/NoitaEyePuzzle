import itertools,json,sys
Q=('B','A','O','E')

def step(s,d,a,b):
 if s=='B':return 'A' if d==a else 'O'
 if s=='A':return 'E' if d==b else 'B'
 return 'B'

def dfa_end(ds,a,b,start='B'):
 s=start
 for d in ds:s=step(s,d,a,b)
 return s

def direct_parse_complete(ds,a,b):
 i=0;leaves=[]
 while i<len(ds):
  if i+1>=len(ds):return False
  pair=(ds[i],ds[i+1]);i+=2
  if pair==(a,b):
   if i>=len(ds):return False
   leaves.append((a,b,ds[i]));i+=1
  else:leaves.append(pair)
 return True

def sync_to_boundary(suffix,a,b):
 return all(dfa_end(suffix,a,b,start)=='B' for start in Q)

def shortest_sync_suffix(stream,a,b):
 for k in range(len(stream)+1):
  if sync_to_boundary(stream[len(stream)-k:] if k else (),a,b):return k
 return None

def all_words(max_len):
 for n in range(max_len+1):yield from itertools.product(range(5),repeat=n)

def main():
 if sys.flags.optimize:raise RuntimeError('optimized mode')
 total=0;sync_suffix_cases=0;escaped_pair_cases=0;maximum_sync_length=0
 streams=list(all_words(5));prefixes=list(all_words(4))
 for a in range(5):
  for b in range(5):
   for ds in streams:
    dfa=(dfa_end(ds,a,b)=='B');direct=direct_parse_complete(ds,a,b)
    if dfa!=direct:raise RuntimeError(('DFA/parser acceptance disagreement',(a,b),ds,dfa,direct))
    # Independently search suffix lengths by direct four-start simulation.
    expected=None
    for k in range(len(ds)+1):
     suffix=ds[len(ds)-k:] if k else ()
     if all(dfa_end(suffix,a,b,start)=='B' for start in Q):expected=k;break
    if shortest_sync_suffix(ds,a,b)!=expected:raise RuntimeError(('suffix minimum mismatch',(a,b),ds))
    total+=1
   # Find shortest synchronizing-to-boundary word up to five digits, if any.
   found=None
   for suffix in streams:
    if sync_to_boundary(suffix,a,b):found=suffix;break
   if found is not None:
    sync_suffix_cases+=1;maximum_sync_length=max(maximum_sync_length,len(found))
    for prefix in prefixes:
     if not direct_parse_complete(prefix+found,a,b):raise RuntimeError(('tail sync failed to determine parse',(a,b),prefix,found))
   # A non-boundary synchronizer is not a complete-parse certificate.
   nonboundary=None
   for ds in streams:
    finals={dfa_end(ds,a,b,start) for start in Q}
    if len(finals)==1 and next(iter(finals))!='B':nonboundary=ds;break
   if nonboundary is not None:
    if dfa_end(nonboundary,a,b)=='B':raise RuntimeError('nonboundary synchronizer unexpectedly completes from B')
    escaped_pair_cases+=1
 result={'status':'PASS','escape_pairs':25,'digit_streams_per_escape':len(streams),'dfa_vs_direct_parse_comparisons':total,
  'escape_pairs_with_sync_to_boundary_suffix_len_le5':sync_suffix_cases,'max_shortest_sync_len_found':maximum_sync_length,
  'nonboundary_synchronizer_examples':escaped_pair_cases,'prefixes_checked_per_sync_word':len(prefixes),
  'mathematical_scope':'A suffix is tail-only complete-parse evidence iff its transition map sends every parser state to boundary B. A suffix syncing all states to A/O/E is not sufficient; it forces incomplete parsing.',
  'status_scope':'Synthetic DFA/parser controls only; no numeric input, corpus, or actual messages read.'}
 with open('results/prefix_grammar_discriminator_design_v1/attempt_02/synthetic_result.json','w',encoding='utf-8',newline='\n') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()

