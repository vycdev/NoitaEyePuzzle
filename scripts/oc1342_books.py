#!/usr/bin/env python3
"""Reserve eight public works for wrong-crib controls; no cipher input."""
import html
import json
import re
import urllib.parse
from oc1342_sources import get, OUT, ROOT, CACHE, checkpoint

PAGES = [
 ('The Return of the Soldier', 'The Return of the Soldier (West)/Chapter 1'),
 ('Lolly Willowes', 'Lolly Willowes/Part 1'),
 ('Rough-Hewn', 'Rough-Hewn/Chapter 1'),
 ('One of Ours', 'One of Ours/Book 1'),
 ("The Professor's House", "The Professor's House/The Family"),
 ('My Mortal Enemy', 'My Mortal Enemy/Part 1/Chapter 1'),
 ('The Jolly Corner', 'The Altar of the Dead, The Beast in the Jungle, The Birthplace, and Other Tales (London: Macmillan, 1922)/The Jolly Corner/Chapter 1'),
 ('The Marriages', 'The Lesson of the Master, The Marriages, The Pupil, Brooksmith, The Solution, Sir Edmund Orme (New York & London: Macmillan & Co., 1892)/The Marriages/Chapter 1'),
]

def main():
 rows=[]
 for i,(title,page) in enumerate(PAGES):
  url='https://en.wikisource.org/w/api.php?'+urllib.parse.urlencode(dict(action='parse',page=page,prop='text|links',format='json',formatversion=2))
  meta,body=get(url,'control_chapter'+str(i));j=json.loads(body)
  h=j.get('parse',{}).get('text','')
  h=re.sub(r'<(?:style|script)\b[^>]*>.*?</(?:style|script)>','',h,flags=re.S)
  ps=[html.unescape(re.sub('<[^>]+>',' ',v)) for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)]
  ps=[' '.join(p.split()) for p in ps if len(p)>150 and not any(k in p.lower() for k in ['public domain','copyright','longest-living'])]
  text='\n\n'.join(ps)
  p=CACHE/('wrong_book'+str(i)+'.txt');p.write_text(text)
  row=dict(title=title,page=page,url=url,raw_path=meta.get('path'),body_path=str(p.relative_to(ROOT)),characters=len(text),preview=text[:170],freshness='No match for these whole titles in allowed notes/scripts, except new task files; no global corpus-alias guarantee')
  rows.append(row);print(json.dumps(row),flush=True)
 (OUT/'control_books.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
 assert all(r['characters']>500 for r in rows)
 checkpoint('control_sources_complete', books=len(rows))

if __name__=='__main__':main()
