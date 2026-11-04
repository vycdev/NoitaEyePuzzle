"""Frozen natural-source boundaries and three exact text representations."""
from m72_1002_common import *
from m72_1002_tree import kalevala_segments,decoy_segments

def segments(s):
 lines=(ROOT/s['path']).read_text(encoding='utf-8-sig').splitlines(keepends=True);id=s['id']
 if id.startswith('KAL_'):return kalevala_segments(ROOT/s['path'],s['language'])
 if id in ['KANTELETAR','HIAWATHA']:return decoy_segments(ROOT/s['path'],s['language'])
 end=next((i for i,x in enumerate(lines)if x.startswith('*** END OF')),len(lines))
 if id.startswith('NEWTON'):return [(1,list(enumerate(lines,1)))]
 if id in ['GENESIS','PSALMS']:
  title='The First Book of Moses: Called Genesis'if id=='GENESIS'else'The Book of Psalms';stop='The Second Book of Moses: Called Exodus'if id=='GENESIS'else'The Proverbs'
  a=[i for i,x in enumerate(lines)if x.strip()==title][-1]+1;b=next(i for i in range(a,end)if lines[i].strip()==stop)
  out=[];current=[];chapter=None
  for i in range(a,b):
   m=re.match(r'^(\d+):(\d+)\s',lines[i])
   if m and int(m[1])!=chapter:
    if current:out.append((chapter,current))
    chapter=int(m[1]);current=[]
   if chapter is not None:current.append((i+1,lines[i]))
  if current:out.append((chapter,current))
  return out
 if id=='MILTON':heads=[i for i,x in enumerate(lines)if re.fullmatch(r'\s*BOOK [IVX]+\.\s*',x)]
 elif id=='AENEID':heads=[i for i,x in enumerate(lines)if re.fullmatch(r'\s*BOOK\s+[IVX]+\s*',x)and i>66]
 elif id=='GITA':heads=[i for i,x in enumerate(lines)if re.fullmatch(r'\s*CHAPTER [IVX]+\s*',x)]
 elif id=='DHAMMAPADA':heads=[i for i,x in enumerate(lines)if re.match(r'^Chapter [IVX]+\.',x)]
 elif id=='EPICTETUS':
  start=next(i for i,x in enumerate(lines)if x.strip()=='I'and i>250);heads=[i for i in range(start,end)if re.fullmatch(r'[IVXLC]+\s*',lines[i])]
 elif id=='BLAKE':heads=[i for i,x in enumerate(lines[:end])if i>=59 and x.strip()and x.strip().isupper()and not x.strip().startswith('[')]
 elif id=='EDDA':
  end=next(i for i,x in enumerate(lines)if i>1000 and x.strip()=='THE YOUNGER EDDAS OF STURLESON.')
  heads=[i for i,x in enumerate(lines[:end])if i>500 and x.strip()and x.strip().isupper()and x.strip()!='FOOTNOTES:'and not x.strip().startswith('[')]
 else:raise ValueError(id)
 assert heads,(id,'NO_SECTIONS')
 out=[]
 for k,h in enumerate(heads):
  e=heads[k+1]if k+1<len(heads)else end;a=h+1
  if id=='AENEID':
   # Arguments are prose paratext. Verse starts after the argument paragraph.
   while a<e and lines[a].strip()!='THE ARGUMENT.':a+=1
   a+=1
   while a<e and not lines[a].strip():a+=1
   while a<e and lines[a].strip():a+=1
  if id=='GITA':
   # Speaker labels remain a source feature, but are not permitted line starts.
   pass
  if id=='EDDA':
   e=next((i for i in range(a,e)if lines[i].strip()=='FOOTNOTES:'),e)
  out.append((k+1,[(i+1,lines[i])for i in range(a,e)if not lines[i].lstrip().startswith('[Illustration')]))
 return out

def normalized_map(raw,A,rep):
 # NFC and lower preserve this source's raw offset after line concatenation;
 # offset mapping is explicitly built over the resulting NFC lowercase string.
 raw=unicodedata.normalize('NFC',raw.lower());out=[];mapping=[];inwhite=False
 for c in raw:
  mapping.append(len(out))
  if rep=='R1'and c.isspace():
   if not inwhite:out.append(' ')
   inwhite=True
  else:
   inwhite=False
   if c in ALPH[A]and(rep!='R2'or c!=' '):out.append(c)
 mapping.append(len(out));text=''.join(out)
 lead=len(text)-len(text.lstrip(' '))if rep=='R1'else 0
 if rep=='R1':text=text.strip(' ')
 return raw,text,[max(0,min(len(text),x-lead))for x in mapping]

def windows(s,A,rep):
 rows=[];audit=[]
 for section,lines in segments(s):
  raw=''.join(x for _,x in lines);raw,text,mapping=normalized_map(raw,A,rep);starts=[];offset=0
  if s['kind']=='verse':
   for lineno,line in lines:
    line=unicodedata.normalize('NFC',line.lower());lead=len(line)-len(line.lstrip())
    if line.strip()and not line.strip().isnumeric()and not (s['id']=='GITA'and re.fullmatch(r'\s*(?:arjuna|krishna)\.?\s*',line)):
     starts.append((offset+lead,lineno,'verse_line'))
    offset+=len(line)
  else:
   candidates={0}
   candidates.update(m.end()for m in re.finditer(r'[.!?][\s"”’\)\]]+',raw))
   candidates.update(m.end()for m in re.finditer(r'(?m)^\s*\d+(?::\d+)?\.?(?:[ \t]+)',raw))
   candidates.update(m.end()for m in re.finditer(r'\n[ \t]*\n\s*',raw))
   offsets=[];z=0
   for lineid,line in lines:offsets.append((z,lineid));z+=len(unicodedata.normalize('NFC',line.lower()))
   import bisect
   for pos in sorted(candidates):
    lineno=offsets[max(0,bisect.bisect_right([p for p,_ in offsets],pos)-1)][1]if offsets else 0
    starts.append((pos,lineno,'sentence_or_number'))
  seen=set()
  for pos,line,kind in starts:
   off=mapping[min(pos,len(mapping)-1)]
   while off<len(text)and text[off]==' ':off+=1
   if off in seen or off>=len(text):continue
   seen.add(off)
   # Integer IDs are globally ordered source positions, including multiple
   # sentence starts on the same physical line.
   rows.append(dict(line=len(rows)+1,source_line=line,runo=section,offset=off,text=text[off:off+max(L)+1],start_kind=kind))
  audit.append(dict(section=section,lines=len(lines),characters=len(text),normalized_sha256=hashlib.sha256(text.encode()).hexdigest()))
 return rows,audit
