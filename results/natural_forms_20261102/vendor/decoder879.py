"""Separate inverse-location decoder. Does not call encoder, or its shift function."""
def table_value(seed,index,A):
 mask=(1<<64)-1
 value=((seed^index)+0x9e3779b97f4a7c15)&mask
 value=((value^(value>>30))*0xbf58476d1ce4e5b9)&mask
 value=((value^(value>>27))*0x94d049bb133111eb)&mask
 return (value^(value>>31))%A

def decode(cipher,key,wrong_window=False,swap_delay_window=False):
 locations={face:site for site,face in enumerate(key['deck'])}
 history=[];A=len(key['read']);last=None;guards=selected=0
 delay,window=key['d'],key['window']
 if wrong_window:window+=1
 if swap_delay_window:delay,window=window,delay
 for face in cipher:
  site=locations[face]
  if key['guard']and last is not None and locations[last]in key['read']:
   guards+=1
   if site==key['spare']:site=locations[last];selected+=1
  kind=key.get('form',0)
  if kind==0:shift=sum(letter+1 for letter in history[-window:])if window else 0
  elif kind==1:shift=sum((3**j)*(history[-1-j]+1)for j in range(min(3,len(history))))
  elif kind==2:
   coords=[history[-1-j]+1 if j<len(history)else 0 for j in range(3)]
   index=coords[0]*(A+1)**2+coords[1]*(A+1)+coords[2]
   shift=table_value(key['table_seed'],index,A)
  elif kind==3:shift=history[-3]+1 if len(history)>=3 else 0
  else:raise ValueError('form')
  letter=(key['read'].index(site)-shift)%A
  old=(history[-delay]if len(history)>=delay else None)if delay else letter
  pull=key['S']if old is None else key['actions'][old]
  inverse=[0]*83
  for destination,origin in enumerate(pull):inverse[origin]=destination
  locations={face:inverse[at]for face,at in locations.items()}
  history.append(letter);last=face
 return history,guards,selected
