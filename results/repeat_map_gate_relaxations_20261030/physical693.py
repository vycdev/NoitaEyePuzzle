"""Independent position-array physical execution of saved legal synthetic keys."""
def execute(key,seq,decode=False):
 deck=key['deck'][:];queue=[None]*key['d'];last=None;hist=[];out=[];guards=selected=0;n=len(deck);A=len(key['read'])
 for value in seq:
  shift=0 if key['kind']=='K0' else (sum(hist) if key['kind']=='LF4' else sum(x+1 for x in queue if x is not None))
  sites=[2*((a+shift)%(n//2)) if key['kind']=='RAIL' else key['read'][(shift-a if key['kind']=='LF4' else a+shift)%A] for a in range(A)]
  if key['guard'] and last is not None:
   sites2=[]
   for site in sites:
    if deck[site]==last:sites2.append(key['spare']);guards+=1
    else:sites2.append(site)
   sites=sites2
  if decode:
   label=value;letter=sites.index(deck.index(label));out.append(letter)
  else:
   letter=value;label=deck[sites[letter]];out.append(label)
  selected+=key['guard'] and sites[letter]==key['spare']
  old=queue.pop(0) if key['d'] else letter
  perm=key['S'] if old is None else key['actions'][old]
  deck=[deck[j] for j in perm]
  if key['d']:queue.append(letter)
  if key['kind']=='LF4':hist=(hist+[letter])[-3:]
  last=label
 return out,guards,selected

def verify(packet):
 n=0;g=s=0
 for pt,ct in zip(packet['pt'],packet['S']):
  enc,gg,ss=execute(packet['key'],pt);dec,_,_=execute(packet['key'],ct,True)
  assert enc==ct and dec==pt;g+=gg;s+=ss;n+=len(pt)
 assert (g,s)==(packet['guards'],packet['selected_guards']);return n
