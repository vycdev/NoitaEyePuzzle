"""Reconstruct selected public inputs without requiring the ignored ranked bank."""
from pathlib import Path
from hashlib import sha256
import json, random
import tc1481_packets as packets
import tc1481_stages as stages
from rm1478_run import surface
from rm1478_pilot import crib_projection
from rm1478_core import pin
import rm1478_sources as sources

OUT = Path('results/work/W492')
WORK = Path('generated/work_W492')
T = 'results/tiedcrib_1481_20261119/'
def selected():
    old = packets.read(packets.OLD+'/PILOT.json')
    rows = packets.read(T+'PILOT.json')['rows']
    local = {(r['case'],r['category'],r['sha256']) for r in old['rows']
             if r['arm']=='L1249' and r['verdict']=='SAT'}
    for case in old['cases']:
        choices = {}
        for g in ['true','wrong','shuffle']:
            choices[g] = min((r for r in rows if r['case']==case['case'] and r['group']==g
                              and r['arm']=='T2' and r['verdict']=='TIMEOUT'
                              and (r['case'],g,r['sha256']) in local), key=lambda r:r['index'])
        yield case,choices

# Located by digest on the 1478 unit and offset projections. Replaying only
# these public static records suffices. No candidate rank recomputation needed.
RECORDS = [
    ('oct2020','scripts/gun/gun_actions.lua','string@235117',0),
    ('current','scripts/gun/gun_actions_unlimited.lua','string@37776',0),
    ('oct2020','entities/projectiles/bomb_holy.xml','node4:load_this_entity',2),
    ('current','entities/projectiles/bomb_holy_giga.xml','node4:load_this_entity',2),
    ('current','scripts/items/orb_07_trap.lua','string@1465',0),
    ('oct2020','scripts/gun/gun_actions.lua','string@118766',0),
    ('oct2020','scripts/gun/gun_actions.lua','string@176426',0),
    ('current','ragdolls/meatmaggot/filenames.txt','body',2),
]

def candidates(selected_rows):
    from historical_wak_source import read_index
    import struct
    found={}
    for build,meta in packets.read(packets.REPEAT+'/SOURCES.json')['builds'].items():
        path=Path(meta['archive']['path'])
        assert pin(path)==meta['archive']
        with path.open('rb') as f:
            count=struct.unpack('<4I',f.read(16))[1]
            f.seek(0)
            _,index=read_index(f,path.stat().st_size,count)
            for (b,file,loc,mode),(case,q) in zip(RECORDS,selected_rows,strict=True):
                if b!=build: continue
                name='data/'+file
                ent=index[name]
                f.seek(ent['offset'])
                body=sources.decode(f.read(ent['bytes']))
                text=next(v for key,_,v in sources.game_values(name,body) if key==loc)
                total,units=surface(dict(units=list(sources.split_units(text))),mode)
                n=case['length']
                phrases=[x for _,x in units if len(x)==n]
                phrases.extend(total[s:s+n] for _,s in case['placements'])
                digest=q['wrong']['sha256']
                ph=next(p for x in phrases if (p:=crib_projection(x)) and
                        sha256(p.encode()).hexdigest()==digest)
                found[digest]=(ph,b+':'+name,loc,mode)
    return found

def main():
    packets.WORK=WORK
    books=packets.read(packets.OLD+'/SOURCES.json')['books']
    books=[b for lang in ('en','fi') for b in books if b['language']==lang]
    rng=random.Random(packets.PILOT_SEED)
    shuffle=random.Random(packets.SHUFFLE_SEED)
    jobs={}
    info={}
    selected_rows=list(selected())
    wrong=candidates(selected_rows)
    for (case,q),b in zip(selected_rows,books,strict=True):
        c=packets.prose_draw(packets.geometry()[case['window']],packets.old_source_text(b),rng,shuffle)
        for k in ['ciphertext_sha256','placements','window','length']: assert case[k]==c[k]
        for g,r in q.items():
            label=case['case']+'_'+g
            phrase={'true':c['true'],'wrong':wrong[q['wrong']['sha256']][0],
                    'shuffle':c['shuffled'][q['shuffle']['index']]}[g]
            assert sha256(phrase.encode()).hexdigest()==r['sha256']
            jobs[label]=stages.payload(c['ciphertext'],c['placements'],phrase,'T2',[])
            info[label]={k:r[k] for k in ['index','sha256','window','offsets','length']}
            info[label]['cipher']=c['ciphertext_sha256']
            if g=='wrong': info[label]['origin']=wrong[r['sha256']][1:]
    (WORK/'jobs.json').write_text(json.dumps(jobs))
    (OUT/'inputs.json').write_text(json.dumps(info,indent=2)+'\n')

if __name__=='__main__':
    main()
