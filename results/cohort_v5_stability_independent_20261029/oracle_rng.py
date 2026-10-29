"""Independent reconstruction of index streams, separate from production iterator."""
import hashlib,random

def stream(population,mode,cohort,total):
 label='121_pair' if cohort in ('121_TB3','121_TB6') else cohort
 h=hashlib.sha256(('231000000|'+mode+'|'+label).encode('utf8')).hexdigest();randomizer=random.Random(int(h[:32],16))
 groups={'en':[],'fi':[]}
 for i,row in enumerate(population):groups[row['language']].append(i)
 for _ in range(total):
  if mode=='stratified_bootstrap':
   out=[]
   for lang in ('en','fi'):
    group=groups[lang];out.extend(group[randomizer.randrange(len(group))] for j in range(64))
  elif mode=='stratified_subset':out=randomizer.sample(groups['en'],64)+randomizer.sample(groups['fi'],64)
  elif mode=='unstratified_bootstrap':out=[randomizer.randrange(len(population)) for j in range(128)]
  else:raise ValueError(mode)
  yield out
