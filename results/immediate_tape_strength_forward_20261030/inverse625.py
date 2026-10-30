"""Independent face-to-position state and decoder, also used for re-encryption."""
def inverse(p):
 out=[0]*len(p)
 for i,x in enumerate(p):out[x]=i
 return out
def codec(k,seq,decode=False,trace=False):
 position=inverse(k['deck']); moves=[inverse(p) for p in k['actions']];previous=None;out=[];steps=[]
 for value in seq:
  reader=list(k['read']); guard=reader.index(position[previous]) if previous is not None and position[previous] in reader else -1
  if guard>=0:reader[guard]=k['spare']
  letter=reader.index(position[value]) if decode else value
  face=value if decode else position.index(reader[letter]);out.append(letter if decode else face)
  position=[moves[letter][site] for site in position];previous=face
  if trace:steps.append((face,letter,guard>=0,guard==letter,inverse(position)))
 return out,steps
