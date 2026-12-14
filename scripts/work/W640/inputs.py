"""Reproduce the anonymous openings without loading historical answers."""
from pathlib import Path
from unittest.mock import patch
from time import process_time
import json
import trial, project, link

out=Path('results/work/W640')
def save(name,value):
    (out/name).write_text(json.dumps(value,separators=(',',':'))+'\n')

def main():
    start=process_time()
    sc=trial.sc
    rd=trial.read
    scores=rd(trial.R/'scores.json')
    h=rd(trial.R/'horizons.json')['rows']
    frame=rd(trial.packets.FRAME)['geometry']['frame']
    assert trial.digest(frame)==scores['frame']
    tapes={}
    def capture(path,data):
        if path.name=='inputs.json':
            assert data==rd(trial.R/'inputs.json')
        else:
            assert path.name=='packet.json'
            tapes[data['ticket']]=data
    with patch.object(sc,'write',capture),patch.object(Path,'mkdir',lambda *a,**k:None):
        _,hidden=sc.admission(frame,trial.awake()+300)
    grids=[]
    for i in range(1,13):
        r=scores['rows'][str(i)]
        pair=r['pair']
        ticket=f'{sc.seed(sc.NS+f"/cohort/{i}/ticket/plant"):064x}'[:16]
        p=hidden[ticket]
        assert p['ticket']==pair
        text=p['crib']
        wire=[row[:36] for row in p['glyphs']]
        assert tapes[pair]==trial.clip(text,wire,pair)
        assert len(text)==len(wire)==9 and all(len(x)==36 for x in text+wire)
        if i in (2,9):
            c=rd(link.OUT/('control.json' if i==2 else 'inputs.json'))
            assert text==c['text'] and [x[:30] for x in wire]==c['wire']
        moves=[r['generator']]
        for f in h[str(i)]['fails']:
            m=r['generator'][:]
            for j,x in f['delta']: m[j]=x
            moves.append(m)
        assert all(m in moves for m in r['offers'])
        assert r['offers'][r['rank']-1]==moves[0]
        for m in r['offers']:
            assert sorted(m)==list(range(83)) and 8<=sum(i!=x for i,x in enumerate(m))<=16
        grids.append(dict(crib=text,glyphs=wire))
    save('grids.json',grids)
    print('Matched all',len(tapes),'CPU',process_time()-start)
if __name__=='__main__': main()
