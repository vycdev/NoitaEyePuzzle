"""Compact, timestamped control packets and keyword receipts for step 1349."""
import csv
import json
from pathlib import Path
import re

B = Path('generated/as1349')
R = Path('results/outside_asr_cpu_1349_20261117')

def stamp(s):
    s = int(s)
    return '%d:%02d:%02d' % (s//3600, s//60%60, s%60)

def dump(p, x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x, ensure_ascii=False, indent=2)+'\n')

def text_en():
    import sys,hashlib
    start=int(sys.argv[2])
    source=B/'transcripts'/('main_%04d_transcribe.json'%start)
    translations=B/'text_lists'/('%04d.json'%start)
    obj=json.loads(source.read_text())
    strings=json.loads(translations.read_text())
    assert len(strings)==len(obj['segments'])
    assert all(isinstance(s,str) and s for s in strings)
    dest=B/'text_en'/('main_%04d_text_en.json'%start)
    out=dict(label=dest.stem,model='executor assistant text translation of small Finnish ASR',
             task='text_translate',start=obj['start'],end=obj['end'],source=str(source),
             source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
             note='ASR, not human-verified. English translated from the Finnish ASR text, not a second audio recognition pass. [unclear] and question marks retain uncertainty; no statement is repaired into an Eye clue.',
             segments=[dict(start=s['start'],end=s['end'],text=t) for s,t in zip(obj['segments'],strings)])
    dump(dest,out)
    manifest_path=R/'text_translation_manifest.json'
    manifest=json.loads(manifest_path.read_text()) if manifest_path.exists() else {'method':out['model'],'chunks':[]}
    rows={r['start']:r for r in manifest['chunks']}
    rows[start]=dict(start=obj['start'],end=obj['end'],segments=len(strings),path=str(dest),
                     sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),source_sha256=out['source_sha256'])
    manifest['chunks']=list(sorted(rows.values(),key=lambda r:r['start']))
    manifest['covered_seconds']=sum(r['end']-r['start'] for r in manifest['chunks'])
    dump(manifest_path,manifest)

def control():
    protocol=json.loads((R/'control_protocol.json').read_text())
    ref=json.loads(Path('generated/oc1342/cache/museum_translation.json').read_text())
    ref=[r for r in ref if r.get('start_ms') is not None]
    asr=json.loads((B/'transcripts/control_en.json').read_text())['segments']
    rows=[]
    for u in protocol['units']:
        t=u['reference_anchor_seconds']
        row=dict(u)
        row['asr']=' '.join(r['text'] for r in asr if r['start']<t+8 and r['end']>t-8)
        for offset in (0,300,600):
            row['reference_'+str(offset)]=' '.join(r['text'] for r in ref if abs(r['start_ms']/1000-(t+offset))<=8)
        rows.append(row)
    dump(B/'control_packet.json',rows)
    with (B/'control_packet.md').open('w') as f:
        for r in rows:
            f.write('\n%d. %s\nASR: %s\n0: %s\n+5: %s\n+10: %s\n' % (r['sample'],stamp(r['reference_anchor_seconds']),r['asr'],r['reference_0'],r['reference_300'],r['reference_600']))

PATTERNS={
    'eye':r'\b(?:\w*silm\w*|eye(?:s)?)\b',
    'cipher':r'\b(?:salakirj\w*|salakood\w*|salakiel\w*|krypt\w*|salau\w*|cipher\w*|encrypt\w*)\b',
    'message':r'\b(?:\w*viest\w*|message\w*)\b',
    'code':r'\b(?:\w*kood\w*|code\w*|coding)\b',
    'puzzle':r'\b(?:arvoit\w*|pulm\w*|puzzl\w*|riddl\w*)\b',
    'secret':r'\b(?:\w*salais\w*|salajut\w*|salaperä\w*|secret\w*|hidden|piilo\w*|mysteer\w*|myster\w*|easter\w*|pääsiäismun\w*)\b',
    'noita':r'\bnoi(?:ta|da)\w*\b',
    'card':r'\b(?:\w*kort\w*|cards?)\b',
    'deck':r'\b(?:\w*pakk\w*|paka(?:n|s|l|t)\w*|pako(?:i|j)\w*|decks?)\b',
    'permutation':r'\bpermut\w*\b',
    'language':r'\b(?:\w*kiel\w*|languag\w*)\b',
    'alphabet':r'\b(?:aakkos\w*|alphabet\w*)\b',
}

def hits():
    rows=[]
    totals={}
    files=[B/'transcripts/control_fi.json', B/'transcripts/control_en.json']
    manifest=json.loads((R/'chunk_manifest.json').read_text()) if (R/'chunk_manifest.json').exists() else {'chunks':[],'covered_seconds':0}
    for c in manifest['chunks']:
        files.extend(Path(c[k]['path']) for k in ('transcribe','translate') if k in c)
    files.extend(sorted((B/'text_en').glob('main_*_text_en.json')))
    for p in files:
        if not p.exists():
            continue
        obj=json.loads(p.read_text())
        lang='fi' if obj['task']=='transcribe' else ('en_text' if obj['task']=='text_translate' else 'en')
        stage='control' if p.name.startswith('control') else 'main'
        key=stage+'_'+lang
        if key not in totals:
            totals[key]=dict(audio_seconds=0,hit_segments=0,terms={k:0 for k in PATTERNS})
        totals[key]['audio_seconds']+=obj['end']-obj['start']
        for s in obj['segments']:
            terms={k:re.findall(pat,s['text'],re.I) for k,pat in PATTERNS.items()}
            terms={k:v for k,v in terms.items() if v}
            if not terms:
                continue
            totals[key]['hit_segments']+=1
            for term,matches in terms.items():
                totals[key]['terms'][term]+=len(matches)
            rows.append(dict(stage=stage,language=lang,start=s['start'],end=s['end'],terms=terms,
                             text=s['text'],source=str(p)))
    for obj in totals.values():
        obj['hit_segments_per_hour']=obj['hit_segments']*3600/obj['audio_seconds']
        obj['term_occurrences_per_hour']={k:v*3600/obj['audio_seconds'] for k,v in obj['terms'].items()}
    dump(B/'all_keyword_hits.json',rows)
    dump(R/'hit_summary.json',dict(definition='Hit segment contains at least one listed keyword stem; FI and EN counted separately; Noita may also be a Finnish pronoun; extra hidden/mystery synonyms included',patterns=PATTERNS,counts=totals))
    with (R/'keyword_hits.csv').open('w') as f:
        writer=csv.writer(f)
        writer.writerow(['stage','language','start','end','keywords'])
        for r in rows:
            writer.writerow([r['stage'],r['language'],stamp(r['start']),stamp(r['end']),';'.join(r['terms'])])
    interesting=[r for r in rows if set(r['terms'])-{'noita'}]
    dump(B/'review_hits.json',interesting)
    with (B/'review_hits.md').open('w') as f:
        for i,r in enumerate(interesting):
            f.write('%d %s %s %s [%s] %s\n' % (i,r['stage'],r['language'],stamp(r['start']),','.join(r['terms']),r['text']))
    print(json.dumps(totals,ensure_ascii=False,indent=2))

if __name__=='__main__':
    import sys
    {'control':control,'hits':hits,'text_en':text_en}[sys.argv[1]]()
