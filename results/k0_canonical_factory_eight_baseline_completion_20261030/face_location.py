"""Independent face-to-location state update, including guarded reads."""
def codec(k,seq,decode=False,with_trace=False):
 n=len(k['deck']); loc={face:i for i,face in enumerate(k['deck'])}; read=k['read']; previous=None; out=[]; trace=[]; guards=0
 for value in seq:
  at={position:face for face,position in loc.items()}; bank=[at[p] for p in read]
  if previous in bank:
   spare=next(p for p in range(n) if p not in read);bank[bank.index(previous)]=at[spare];guards+=1
  if decode:
   if bank.count(value)!=1: raise ValueError('invalid face')
   a=bank.index(value); face=value
  else: a=value;face=bank[a]
  if face==previous: raise ValueError('double')
  out.append(a if decode else face)
  action=k['actions'][a]; destination={source:dest for dest,source in enumerate(action)}
  loc={face:destination[position] for face,position in loc.items()}; previous=face
  if with_trace: trace.append(dict(a=a,c=face,locations=[loc[i] for i in range(n)]))
 return dict(out=out,guards=guards,trace=trace)
