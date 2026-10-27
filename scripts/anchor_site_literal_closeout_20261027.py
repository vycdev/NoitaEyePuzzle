"""Independent menu accounting, forward replay, selected reading and closeout."""
from collections import Counter,defaultdict
import json
from pathlib import Path
import struct
import sys
import anchor_site_literal_20261027 as F

PHASES=['v2','extension']
FIELDS=['packet','deck','d','s','phase','a','b','cut_scale','m','frame']

def forward(p,k,tokens,marker):
    cards=p['canonical_decks'][k['deck']]['cards']
    h=(k['phase']-(k['cut_scale']*marker if k['frame']==2 else 0))%83
    slots=[(cards.index(c)+h)%83 for c in range(83)];out=[]
    for j in tokens:
        c=slots.index(k['d']*j%83);out.append(c)
        slots=[(v+k['s'])%83 for v in slots]
        at=slots[c];z=(k['a']*j+k['b'])%83
        slots=[z if v==at else at if v==z else v for v in slots]
    return out

def menu_check(folder):
    menu=F.read(folder/'MENU.json');seen=set();frames=Counter();counts=Counter()
    for shard in range(4):
        path=folder/'generated'/f'menu_{shard}.bin';assert F.pin(path)==menu['files'][shard]
        with path.open('rb') as f:
            while True:
                raw=f.read(16)
                if not raw:break
                assert len(raw)==16
                deck,d,s,n=struct.unpack('<4i',raw);key=(deck,d,s)
                assert key not in seen;seen.add(key)
                assert 1<=d<83 and 1<=s<83
                block=f.read(n*5);assert len(block)==n*5
                common=set();cut=set()
                for h,a,b,g,mask in struct.iter_unpack('5B',block):
                    assert max(h,a,b)<83 and 1<=g<83 and mask in (3,4,7)
                    if mask&3:
                        assert (h,a,b) not in common;common.add((h,a,b))
                        frames[0]+=1;frames[1]+=1
                    if mask&4:
                        assert (h,a,b,g) not in cut;cut.add((h,a,b,g));frames[2]+=1
                    counts['rows']+=1
    assert len(seen)==menu['groups']
    assert counts['rows']==menu['canonical_geometry']
    assert sum(frames.values())==menu['geometry_frame_pairs']
    assert sum(frames.values())*2==menu['numeric_settings']
    assert menu['numeric_settings']*26==menu['canonical_named_settings']
    for stage,packets in [('controls',8),('eyes',9)]:
        summary=F.read(folder/f'{stage.upper()}_SUMMARY.json');hist=Counter()
        for p,m,frame,length,n in summary['histogram']:hist[p,m,frame]+=n
        for p in range(packets):
            for m in [27,30]:
                for frame in range(3):assert hist[p,m,frame]==frames[frame]
        assert summary['totals']['numeric_settings']==menu['numeric_settings']
        assert summary['totals']['message_trials']==menu['numeric_settings']*packets
        assert sum(hist.values())==summary['totals']['message_trials']
    return dict(status='PASS',groups=len(seen),rows=counts['rows'],frame_counts=dict(frames),
                numeric_settings=menu['numeric_settings'],named_settings=menu['canonical_named_settings'])

def audit():
    F.clock('Before independent menu accounting and all selected forward replays');F.wake()
    all_checks=[];readings=[]
    for phase in PHASES:
        folder=F.BASE_OUT/phase;p=F.read(folder/'PROTOCOL.json')
        mc=menu_check(folder);checks=Counter()
        for stage in ['controls','eyes']:
            cases=F.read(folder/'generated'/('PLANTS.json' if stage=='controls' else 'EYES.json'))
            rows=F.read(folder/'generated'/f'{stage.upper()}_READING.json')
            unique={};named=defaultdict(list)
            for r in rows:
                key=tuple(r[k] for k in FIELDS)
                unique[key]=r;named[key].append(r)
            for key,k in unique.items():
                values=cases[k['packet']]['values'];start=0 if k['frame']==1 else 1
                out=forward(p,k,k['tokens'],values[0]);assert out==values[start:start+k['length']]
                # Check the first rejected event explicitly from a fresh physical state.
                if start+k['length']<len(values):
                    h=(k['phase']-(k['cut_scale']*values[0] if k['frame']==2 else 0))%83
                    cards=p['canonical_decks'][k['deck']]['cards'];slots=[(cards.index(c)+h)%83 for c in range(83)]
                    for j in k['tokens']:
                        c=slots.index(k['d']*j%83);slots=[(v+k['s'])%83 for v in slots]
                        at=slots[c];z=(k['a']*j+k['b'])%83;slots=[z if v==at else at if v==z else v for v in slots]
                    bad=values[start+k['length']];j=slots[bad]*pow(k['d'],-1,83)%83
                    assert j>=k['m'];checks['exact_first_halts']+=1
                checks['physical_forward_replays']+=1;checks['characters']+=len(out)
                assert len(named[key])==26
            if stage=='eyes':
                # Global twenty physical prefixes, as declared. All names are read.
                selected=sorted(unique,key=lambda k:(-unique[k]['length'],-max(r['score'] for r in named[k]),k))[:20]
                mandatory={k for k,r in unique.items() if r['length']>=F.LONG or
                           r['length']==len(cases[r['packet']]['values'])-(r['frame']!=1)}
                selection=set(selected)|mandatory
                strings=defaultdict(list)
                for key in selection:
                    for r in named[key]:strings[(r['language'],r['text'])].append({x:r[x] for x in FIELDS+['alphabet_id','length','name']})
                packet=dict(phase=phase,selected_physical=len(selection),mandatory_physical=len(mandatory),
                            named_items=sum(len(named[k]) for k in selection),unique_strings=len(strings),
                            items=[dict(language=l,text=t,origins=o) for (l,t),o in sorted(strings.items())])
                F.put(folder/'generated'/'INSPECTION_PACKET.json',packet)
                with (folder/'generated'/'INSPECTION_TEXTS.txt').open('x',encoding='utf8') as f:
                    for i,r in enumerate(packet['items'],1):f.write(f'{i} {r["language"]} {r["text"]!r}\n')
                readings.append({k:v for k,v in packet.items() if k!='items'}|dict(file=F.pin(folder/'generated'/'INSPECTION_TEXTS.txt')))
        all_checks.append(dict(phase=phase,menu=mc,replay=dict(checks)))
        F.clock(f'{phase} accounting/forward replay checkpoint')
    F.put(F.BASE_OUT/'INDEPENDENT_VERIFICATION.json',dict(status='PASS',phases=all_checks,readings=readings,
        scope='Independent binary accounting of every retained menu row, each shard histogram, and forward card-position replay plus exact halt of every saved physical candidate. Not a second full Eye sweep.',
        source=F.pin(__file__),checkpoint=F.clock('All accounting/replay checks passed; text inspection pending')))
    print(json.dumps(dict(status='PASS',checks=all_checks,readings=readings)),flush=True)

def preserve():
    F.clock('Before final preservation and owned-output manifests')
    inputs={}
    for phase in ['', 'v2', 'extension']:
        for old in F.read(F.BASE_OUT/phase/'SCOPE.json')['inputs']:inputs[old['path']]=old
    for path,old in inputs.items():assert F.pin(path)==old,('Protected input changed',path)
    eye=F.pin(F.EYE);assert eye['sha256']==F.EYE_SHA
    F.put(F.BASE_OUT/'PRESERVATION.json',dict(status='PASS',files=list(inputs.values()),eye=eye,
        shared_files_untouched=['AGENTS.md','README.md','notes/IDEAS.md','data/research-map.json','research-map.html'],
        source_files=[F.pin(F.ROOT/'scripts'/p) for p in ['anchor_site_literal_20261027.py','anchor_site_literal_20261027.cpp','anchor_site_literal_audit_20261027.py','anchor_site_literal_extension_20261027.py','anchor_site_literal_closeout_20261027.py']]))
    files=[F.pin(p) for p in sorted(F.BASE_OUT.rglob('*')) if p.is_file() and 'generated' in p.relative_to(F.BASE_OUT).parts]
    F.put(F.BASE_OUT/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(r['bytes'] for r in files),
        scope='Only explicitly owned new result folder traversed; all bulk remains ignored. No private/foreign result discovery.',
        reproduction='See REPRODUCE.md. Native binaries and data tables are rebuilt, not committed. All seeds and exact public corpus hashes retained.'))
    F.clock('Preservation and generated-manifest checkpoint')

def compact():
    F.clock('Before planted-text receipt compaction')
    receipts=[]
    for phase in ['', 'v2', 'extension']:
        folder=F.BASE_OUT/phase;path=folder/'CONTROLS_SUMMARY.json'
        raw=path.read_bytes();obj=json.loads(raw)
        saved=folder/'generated'/'FULL_CONTROLS_SUMMARY.json'
        with saved.open('xb') as f:f.write(raw)
        for row in obj['maxima']:
            text=row['best'].pop('text')
            row['best']['plaintext_sha256']=F.sha(text.encode('utf8'))
            row['best']['plaintext_length']=len(text)
        obj['full_original_receipt']=F.pin(saved)
        with path.open('w',encoding='utf8',newline='\n') as f:
            json.dump(obj,f,separators=(',',':'));f.write('\n')
        receipts.append(dict(phase=phase,original=F.pin(saved),compact=F.pin(path)))
    F.put(F.BASE_OUT/'COMPACTION.json',dict(status='PASS',receipts=receipts,
        reason='Planted body strings are bulk outputs. Preserve original receipt bytes in ignored generated storage and commit plaintext hashes/lengths plus numerical verdicts.',
        checkpoint=F.clock('Planted-text compaction checkpoint')))

if __name__=='__main__':
    if sys.argv[1]=='audit':audit()
    elif sys.argv[1]=='preserve':preserve()
    elif sys.argv[1]=='compact':compact()
    else:raise ValueError(sys.argv[1])
