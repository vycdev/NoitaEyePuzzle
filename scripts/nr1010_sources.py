"""Raw-book regeneration of the frozen source starts, without counter imports.

The nine later-source boundary recipes were read as the explicit extraction
specification (m72_1002_extract.py). No original counter or solver is imported.
The four verse collections are reconstructed from their printed headings.
"""
import bisect
import re
import unicodedata
from collections import Counter
from nr1010_common import *
from nr1010_tree import normalize,alphabet

def sourcepath(s):
    return (LANE3 if '/generated/' in s['path'] else ROOT)/s['path']

def sections(s):
    lines=sourcepath(s).read_text(encoding='utf-8-sig').splitlines(keepends=True);id=s['id']
    end=next((i for i,l in enumerate(lines) if l.startswith('*** END OF')),len(lines))
    def selection(a,b):return [(i+1,lines[i]) for i in range(a,b)]
    if id=='KAL_FI':
        heads=[i for i,l in enumerate(lines[:end]) if re.fullmatch(r'\s*[^\d\n]+ runo\s*',l,re.I)]
        assert len(heads)==50
        return [(j+1,selection(h+1,heads[j+1] if j+1<len(heads) else end)) for j,h in enumerate(heads)]
    if id=='KAL_EN':
        heads=[i for i,l in enumerate(lines[:end]) if re.fullmatch(r'\s*RUNE [IVXLC]+\.\s*',l)]
        assert len(heads)==50;end=next(i for i in range(heads[-1],end) if lines[i].strip()=='THE END')
        return [(j+1,selection(h+2,heads[j+1] if j+1<len(heads) else end)) for j,h in enumerate(heads)]
    if id=='HIAWATHA':
        heads=[i for i,l in enumerate(lines[:end]) if i>200 and re.fullmatch(r'\s*[IVXLC]+\s*',l)]
        assert len(heads)==22;end=next(i for i in range(heads[-1],end) if lines[i].strip()=='VOCABULARY')
        return [(j+1,selection(h+2,heads[j+1] if j+1<len(heads) else end)) for j,h in enumerate(heads)]
    if id=='KANTELETAR':
        end=max(i for i,l in enumerate(lines) if l.strip()=='VAIKEAMPAIN SANAIN LUETTELU')
        heads=[i for i,l in enumerate(lines[:end]) if i>3300 and re.match(r'^\s+\d+\.\s+\S',l)]
        assert len(heads)==652
        return [(j+1,[(i+1,lines[i]) for i in range(h+1,heads[j+1] if j+1<len(heads) else end)
               if lines[i].startswith(' '*10) and not re.match(r'^\s*(?:[IVXL]+\.|\d+\.)',lines[i])]) for j,h in enumerate(heads)]
    if id.startswith('NEWTON'):return [(1,selection(0,len(lines)))]
    if id in ('GENESIS','PSALMS'):
        starttitle='The First Book of Moses: Called Genesis' if id=='GENESIS' else 'The Book of Psalms'
        endtitle='The Second Book of Moses: Called Exodus' if id=='GENESIS' else 'The Proverbs'
        begin=max(i for i,l in enumerate(lines) if l.strip()==starttitle)+1
        end=next(i for i in range(begin,end) if lines[i].strip()==endtitle)
        heads=[];chapters=[]
        for i in range(begin,end):
            m=re.match(r'^(\d+):\d+\s',lines[i])
            if m and (not chapters or int(m[1])!=chapters[-1]):heads.append(i);chapters.append(int(m[1]))
        return [(chapters[j],selection(h,heads[j+1] if j+1<len(heads) else end)) for j,h in enumerate(heads)]
    patterns={'MILTON':r'\s*BOOK [IVX]+\.\s*','AENEID':r'\s*BOOK\s+[IVX]+\s*',
              'GITA':r'\s*CHAPTER [IVX]+\s*','DHAMMAPADA':r'Chapter [IVX]+\.[^\n]*\s*',
              'EPICTETUS':r'[IVXLC]+\s*'}
    if id=='EDDA':end=next(i for i,l in enumerate(lines) if i>1000 and l.strip()=='THE YOUNGER EDDAS OF STURLESON.')
    if id in ('EDDA','BLAKE'):
        minimum=500 if id=='EDDA' else 58
        heads=[i for i,l in enumerate(lines[:end]) if i>minimum and l.strip() and l.strip().isupper()
          and not l.strip().startswith('[') and (id!='EDDA' or l.strip()!='FOOTNOTES:')]
    else:
        minimum=66 if id=='AENEID' else (next(i for i,l in enumerate(lines) if i>250 and l.strip()=='I')-1 if id=='EPICTETUS' else -1)
        heads=[i for i,l in enumerate(lines[:end]) if i>minimum and re.fullmatch(patterns[id],l)]
    out=[]
    for j,h in enumerate(heads):
        a=h+1;b=heads[j+1] if j+1<len(heads) else end
        if id=='AENEID':
            a=next(i for i in range(a,b) if lines[i].strip()=='THE ARGUMENT.')+1
            while a<b and not lines[a].strip():a+=1
            while a<b and lines[a].strip():a+=1
        if id=='EDDA':b=next((i for i in range(a,b) if lines[i].strip()=='FOOTNOTES:'),b)
        out.append((j+1,[(i+1,lines[i]) for i in range(a,b) if not lines[i].lstrip().startswith('[Illustration')]))
    return out

def rebuild(s,A,R,parts):
    out=[];aud=[]
    for section,lines in parts:
        lines=[(i,unicodedata.normalize('NFC',line.lower())) for i,line in lines]
        raw=''.join(line for _,line in lines);text=normalize(raw,R,A)
        if R=='R1':
            # Regex whitespace tokens, with explicit raw-span to output mapping.
            tokens=list(re.finditer(r'\s+|\S',raw));positions=[];chunks=[];size=0
            allowed=alphabet(A)
            for token in tokens:
                positions.append((token.start(),size))
                c=token.group();c=' ' if c.isspace() else c
                c=c if c in allowed else '';chunks.append(c);size+=len(c)
            full=''.join(chunks);lead=len(full)-len(full.lstrip(' '))
            token_starts=[v[0] for v in positions]
            def offset(p):
                k=bisect.bisect_right(token_starts,p)-1
                v=positions[k][1] if k>=0 else 0
                if k>=0 and p>positions[k][0] and chunks[k]==' ':v+=1
                return max(0,min(len(text),v-lead))
        else:
            allowed=alphabet(A).rstrip() if R=='R2' else alphabet(A)
            prefix=[0]
            for c in raw:prefix.append(prefix[-1]+(c in allowed))
            def offset(p):return prefix[min(p,len(raw))]
        starts=[];linepositions=[];p=0
        for lineid,line in lines:
            linepositions.append((p,lineid))
            if s['kind']=='verse' and line.strip() and not line.strip().isnumeric() and not (s['id']=='GITA' and re.fullmatch(r'\s*(arjuna|krishna)\.?\s*',line)):
                starts.append((p+len(line)-len(line.lstrip()),lineid,'verse_line'))
            p+=len(line)
        if s['kind']!='verse':
            pts={0}
            for pat in [r'[.!?][\s"”’\)\]]+',r'(?m)^\s*\d+(?::\d+)?\.?(?:[ \t]+)',r'\n[ \t]*\n\s*']:
                pts.update(m.end() for m in re.finditer(pat,raw))
            line_starts=[v[0] for v in linepositions]
            for p in sorted(pts):
                i=max(0,bisect.bisect_right(line_starts,p)-1)
                starts.append((p,linepositions[i][1] if linepositions else 0,'sentence_or_number'))
        seen=set()
        for p,lineid,kind in starts:
            off=offset(p)
            while off<len(text) and text[off]==' ':off+=1
            if off>=len(text) or off in seen:continue
            seen.add(off)
            # Window size is immaterial beyond the longest audited crib (30).
            out.append({'line':len(out)+1,'source_line':lineid,'runo':section,'offset':off,'text':text[off:off+131],'start_kind':kind})
        aud.append({'section':section,'characters':len(text),'normalized_sha256':hashlib.sha256(text.encode()).hexdigest()})
    return out,aud

def run():
    clock('STAGE1_RAW_SOURCE_AUDIT_BEGIN');rows=[]
    for s in read(ROOT/'results'/HIST['1002']/'PROPOSALS1002.json')['sources']:
        parts=sections(s)
        for R in ['R0','R1','R2']:
            for A in [27,30]:
                name=f"{s['id']}_{R}_{A}";new,aud=rebuild(s,A,R,parts)
                old=read(hist(1002,f'windows_{name}.json'));meta=read(hist(1002,f'segments_{name}.json'))
                # Exact prefix/position census; retained historical windows are131 or shorter.
                nn=[{**v,'text':v['text'][:30]} for v in new];oo=[{**v,'text':v['text'][:30]} for v in old]
                m=[{k:v[k] for k in ('section','characters','normalized_sha256')} for v in meta]
                equal=nn==oo and aud==m
                row={'cell':name,'windows':len(new),'expected_windows':len(old),'raw_sha256':sha(sourcepath(s)),
                    'positions_and_30char_windows_equal':nn==oo,'normalized_passages_equal':aud==m,'pass':equal}
                if not equal:
                    row['first_window_difference']=next(({'rank':i,'new':x,'original':y} for i,(x,y) in enumerate(zip(nn,oo)) if x!=y),None)
                    row['first_passage_difference']=next(({'rank':i,'new':x,'original':y} for i,(x,y) in enumerate(zip(aud,m)) if x!=y),None)
                rows.append(row);print(name,equal,len(new),len(old),flush=True)
                write(OUT/'SOURCE_AUDIT1010.json',{'complete':False,'cells':rows})
    write(OUT/'SOURCE_AUDIT1010.json',{'complete':True,'cells':rows,'pass':all(r['pass'] for r in rows),
       'extraction_spec_read':'scripts/m72_1002_extract.py (boundary/normalization specification only); no counter/solver source read',
       'base_collections':'independent printed-heading recipes for50+50+652+22sections'})
    clock('STAGE1_RAW_SOURCE_AUDIT_SEALED',cells=len(rows),passed=sum(r['pass'] for r in rows))

if __name__=='__main__':run()
