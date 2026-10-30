import json,hashlib,itertools,pathlib,datetime
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'
def physical(k,vals,decode=False):
 deck=k['deck'][:]; hist=[]; last=None; out=[]
 for val in vals:
  shift=sum(hist) if k['kind']=='LF4' else 0
  sites=[k['read'][(shift-i if k['kind']=='LF4' else i)%len(k['read'])] for i in range(len(k['read']))]
  if last is not None and k['guard']:
   loc=deck.index(last)
   if loc in sites:sites[sites.index(loc)]=k['spare']
  symbol=sites.index(deck.index(val)) if decode else val
  cipher=val if decode else deck[sites[symbol]]
  out.append(symbol if decode else cipher)
  deck=[deck[i] for i in k['actions'][symbol]]
  hist=(hist+[symbol])[-3:];last=cipher
 return out
def literal(q):
 edges=[]
 for h in q['H']:
  f=dict(h['arrows']);edges.append((h['i'],h['j'],h['start'],h['end'],h['offset'],f));edges.append((h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()}))
 best=bad=paths=0;hist={};witness=None
 for i,a in enumerate(edges):
  for j,b in enumerate(edges):
   if a[1]!=b[0] or a[0]==b[1]:continue
   for z,c in enumerate(edges):
    if b[1]!=c[0] or c[1]!=a[0] or a[4]+b[4]+c[4]:continue
    lo=max(a[2],b[2]-a[4],c[2]-a[4]-b[4]); hi=min(a[3],b[3]-a[4],c[3]-a[4]-b[4])
    if lo>=hi:continue
    vals=set(q['S'][a[0]][lo:hi]);wrong=sum(c[5][b[5][a[5][x]]]!=x for x in vals);bad+=wrong;paths+=1
    if not wrong:
     n=len(vals);hist[n]=hist.get(n,0)+1
     if n>best:best=n;witness=[i,j,z,lo,hi,n]
 return {'support':best,'conflicts':bad,'oriented_overlapping_paths':paths,'consistent_support_histogram':hist,'maximum_witness':witness,'maximum_certificate':'Exhaustive enumeration of all oriented passage triples with matching vertices, zero offset sum and nonempty positional overlap.'}
if __name__ == "__main__":
 q=json.loads((G/'control_packet.jsonl').read_text())
 source=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/lf4_k0_corner_rate_precision_20261030/generated/main/packets.jsonl')
 expected='cc910d763dbade16e877e6992eae814d5dfd4060060c074b63217f1eef8af022';assert hashlib.sha256(source.read_bytes()).hexdigest()==expected
 old=next(json.loads(s) for s in source.open() if '598100004' in s and '"K0"' in s)
 assert old==q
 for p,c in zip(q['pt'],q['S']):assert physical(q['key'],p)==c and physical(q['key'],c,True)==p
 r=literal(q);assert r['support']==24 and r['conflicts']==0
 r.update(trial=q['trial'],arm=q['id'],physical_characters=sum(map(len,q['pt'])),packet_equal_authenticated_original=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 (D/'ORACLE_CERTIFICATE.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
 print(json.dumps(r))
