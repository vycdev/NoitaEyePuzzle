#!/usr/bin/env python3
"""Post-seal saved ciphertext/score traversal and deterministic reconciliation."""
import argparse,collections,itertools,json,pathlib
import pipeline as p

def score_join(pred,scores):
 expected={tuple(x['identity']) for x in pred}; found={}
 for s in scores:
  ident=p.identity(s)
  if ident in expected:
   assert ident not in found,'duplicate score identity';found[ident]=s
 assert set(found)==expected,'missing score identity'
 return found

def decode(k,outputs):
 # Track label -> site, update by scattering through the inverse action.
 n=len(k['deck']);r=k['read'];acts=k['actions'];allwords=[]
 inverse=[]
 for action in acts:
  locmap=[0]*n
  for newsite,oldsite in enumerate(action):locmap[oldsite]=newsite
  inverse.append(locmap)
 for body in outputs:
  loc=[0]*n
  for site,label in enumerate(k['deck']):loc[label]=site
  word=[]
  for label in body:
   assert 0<=label<n and loc[label] in r
   a=r.index(loc[label]);word.append(a);loc=[inverse[a][oldsite] for oldsite in loc]
  allwords.append(word)
 return allwords

def evaluate(pred,packets,scores):
 assert len(pred)==len(packets) and len({tuple(x['identity']) for x in pred})==len(pred)
 smap=score_join(pred,scores);pmap={p.identity(x):x for x in packets};assert len(pmap)==len(packets) and set(pmap)=={tuple(x['identity']) for x in pred}
 discrepancies=[];actual=[];chars=0;doubles=0;lag=0;fractions=0
 for x in pred:
  ident=tuple(x['identity']);packet=pmap[ident];s=smap[ident];pt=packet['pt'];out=packet['S'];key=packet['key'];p.checkkey(key,pt)
  assert len(out)==len(pt) and all(len(a)==len(b) for a,b in zip(out,pt))
  encoded=p.physical(key,pt);dec=decode(key,out);chars+=sum(map(len,out));doubles+=sum(a==b for body in out for a,b in zip(body,body[1:]))
  if encoded!=out:discrepancies.append([ident,'encode'])
  if dec!=pt:discrepancies.append([ident,'decode'])
  c,o,b,c6=p.physical_summary(out,pt=pt);r={'identity':list(ident),'counts':c,'opportunities':o,'b':b,'C6':c6};actual.append(r)
  for name,observed in [('counts',s['lag_counts']),('opportunities',s['opportunities']),('b',s['b_fraction']),('C6',s['C6_fraction'])]:
   if r[name]!=observed:discrepancies.append([ident,'score_'+name])
  for name in ('counts','opportunities','b','C6'):
   if r[name]!=x[name]:discrepancies.append([ident,'prediction_'+name])
  lag+=len(c);fractions+=2
 return {'discrepancies':discrepancies,'characters':chars,'doubles':doubles,'lags':lag,'fractions':fractions,'summary':p.aggregate(pred)},actual

def load_inputs(pred):
 # Called only after prediction seal. Score has no source_trial/key_trial fields;
 # join on every shared identity field: id, trial, language and full book tuple.
 needed={tuple(x['identity']) for x in pred};packets=[]
 for line in (p.G/'main_v2_packets.jsonl').open():
  x=json.loads(line)
  if p.identity(x) in needed:packets.append(x)
 scores=[json.loads(line) for line in (p.G/'main_v2_scores.jsonl').open()]
 return packets,scores

def main():
 ap=argparse.ArgumentParser();ap.add_argument('sealed');ap.add_argument('destination');a=ap.parse_args();p.pin();sealed=pathlib.Path(a.sealed);out=pathlib.Path(a.destination);out.mkdir(parents=True,exist_ok=True)
 pred=json.loads((sealed/'predictions.json').read_text());packets,scores=load_inputs(pred);report,actual=evaluate(pred,packets,scores);p.dump(out/'physical.json',actual);p.dump(out/'validation.json',report);print(json.dumps(report));assert not report['discrepancies'] and not report['doubles']
if __name__=='__main__':main()
