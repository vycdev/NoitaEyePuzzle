import sys
sys.dont_write_bytecode = True
from engine914 import *

def main():
 clock('STAGE2_VALIDATION_BEFORE');t=time.monotonic();assert json.loads((P/'DISCORDANCE.json').read_text())['gate_pass'];freeze=json.loads((P/'FREEZE.json').read_text());assert sha(P/'TRANSPORT.md')==freeze['transport_sha256'];assert sha(P/'engine914.py')==freeze['engine_sha256'];ctrl=json.loads((P/'CONTROLS.json').read_text());assert ctrl['status']=='PASS'
 books=Books();out={}
 for cell,n in [('validation_RW',1024),('validation_C1',512)]:
  clock('VALIDATION_CELL_BEFORE',cell=cell,n=n);ps=tp=fp=fn=0;covered=total=0;folder=G/cell;folder.mkdir(exist_ok=False)
  with(folder/'packets.jsonl').open('w')as f:
   for i in range(n):
    pt,_,meta=sources(cell,i,'validation_fresh',books,False);k=key(f'914|validation|{cell}|{i}',meta['A'],'I_ARC');ct,_=encode(pt,k);got,ws=cipher_map(ct,meta['frontiers']);pred,pw=forecast(pt,meta['frontiers']);actual={tuple(w)for w in merge(ws)};expect={tuple(w)for w in pw};ps+=got['MAPW']==pred['MAPW'];tp+=len(actual&expect);fp+=len(expect-actual);fn+=len(actual-expect)
    for a,b,s,e,d in actual:
     total+=1;covered+=any(x==a and y==b and dd==d and max(s,lo)<min(e,hi)for x,y,lo,hi,dd in pw)
    f.write(canonical(dict(index=i,pt=pt,key=k,ct=ct,meta=meta,measured=got,windows=ws,forecast=pred,forecast_windows=pw))+'\n')
    if i%256==255:clock('VALIDATION_PROGRESS',cell=cell,n=i+1)
  den=tp+fp+fn;out[cell]=dict(n=n,packet_agreement=dict(k=ps,n=n,rate=ps/n,exact95=interval(ps,n)),passage_agreement=dict(TP=tp,FP=fp,FN=fn,n=den,rate=tp/den if den else 1.,exact95=interval(tp,den)if den else[1.,1.],metric='exact merged-window Jaccard'),measured_passages_with_forecast_overlap=dict(k=covered,n=total,rate=covered/total if total else 1.),passes=ps/n>=.99 and(den==0 or tp/den>=.98));save('VALIDATION.json',dict(status='RUNNING',sets=out));clock('VALIDATION_CELL_CHECKPOINT',cell=cell,result=out[cell])
 label='TRANSPORT_EXACT'if all(x['passes']for x in out.values())else'TRANSPORT_PARTIAL';save('VALIDATION.json',dict(status='COMPLETE',label=label,sets=out,forecast_frozen_commit=freeze['commit'],controls=ctrl,clustering_note='Packet binomial intervals conditional on this source/key mixture. Passage CP intervals are descriptive because passages cluster within packets.',seconds=charge('fresh_validation',t)));clock('STAGE2_CHECKPOINT',label=label)
if __name__=='__main__':main()
