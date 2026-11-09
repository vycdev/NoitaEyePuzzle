"""Explicit entry/span framing census; no key fitting or decoded text."""
from m111_1233_common import *
def freeze():
    setup();clock('anchor_census_freeze');pushed('GEOMETRY_AUDIT1233')
    dump('ANCHOR_CENSUS_FREEZE1233',dict(utc=utc(),code=pin(Path(__file__)),inputs=read(R/'GEOMETRY_AUDIT_FREEZE1233.json')['inputs'],question='Disambiguate the supplied17/18nonliteral coordinate assertion from fullS3windows, legacy34cellcores and entrycells. The previous two-cell test gives18/18nonliteral, so no17/18claim is made from it.',menus=dict(starts=dict(core=[54,57,60,50,52,54,56,58,60],entrance=[86,89,92,50,52,54,56,58,60]),offsets=[-1,0,1],lengths=[1,2,3,4,9,34]),rule='Complete predeclared framing census; descriptive only. No selected combination receives a pvalue or independent evidence. Any revised source model must freeze after this public-geometry calibration and use fresh plants.',raw_key_or_plaintext_access=0))
    checkpoint('stage5 freeze complete anchor-framing census')
def main():
    setup();pushed('ANCHOR_CENSUS_FREEZE1233');clock('anchor_census');spec=read(R/'ANCHOR_CENSUS_FREEZE1233.json');pairs=list(itertools.combinations(range(3),2))+list(itertools.combinations(range(3,9),2));rows=[]
    for inp in spec['inputs']:
        path=ROOT/inp['path'];assert pin(path)=={k:inp[k]for k in ('path','bytes','sha256')};ct=read(path)['ct'];rr=[]
        for kind,starts in spec['menus']['starts'].items():
            for off in spec['menus']['offsets']:
                for n in spec['menus']['lengths']:
                    eq=[dict(pair=[a,b],starts=[starts[a]+off,starts[b]+off])for a,b in pairs if ct[a][starts[a]+off:starts[a]+off+n]==ct[b][starts[b]+off:starts[b]+off+n]];rr.append(dict(kind=kind,offset=off,length=n,nonliteral=18-len(eq),literal_pairs=eq))
        rows.append(dict(packet=inp['label'],menu=rr));event('ACTUAL_ACCESS1233',dict(utc=utc(),call='ANCHOR_CENSUS_FREEZE1233',label=inp['label'],source=inp['path']))
    dump('ANCHOR_CENSUS1233',dict(utc=utc(),rows=rows,posthoc_geometry_only=True));checkpoint('stage5 anchor framing census complete');print('ANCHOR17',[(r['packet'],[(x['kind'],x['offset'],x['length'],x['literal_pairs'])for x in r['menu']if x['nonliteral']==17])for r in rows],flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
