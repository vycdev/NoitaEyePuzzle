"""Prospective genre correction before any synthetic plant exists."""
from sb1250_stage0 import *
clock('stage0_genre_correction')
old=read(R/'SOURCES1250.json');dump('SOURCES_INITIAL1250',old);dump('RESERVATIONS_INITIAL1250',read(R/'RESERVATIONS1250.json'))
a=audit();books=[b for b in old['books']if b['language']=='FI']
for bid in (75304,75307):
 assert bid not in a['numeric']
 u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'PG{bid}.txt');lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);head=s[:lo.start()];title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert norm(title)not in a['titles'];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English'
 ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()])if len(v)>200 and len(v.split())>35];assert len(ps)>35;bp=G/'books'/f'PG{bid}.json';write(bp,ps)
 books.append(dict(id='PG:'+str(bid),title=title,language='EN',url=u,body=pin(bp),raw=pin(p),paragraphs=len(ps),genre='narrative novel; manually selected by title and prose preflight',alias_check='PG ID and whole normalized title compared across every committed provider reservation; no other provider IDs in source header.'))
dump('SOURCES1250',dict(utc=utc(),books=books,correction='The initial automatic genre filter admitted Manners for the metropolis and Dyes and dyeing. Both rejected before plants; original receipts and reservations preserved. Replaced by two narrative novels.',attempts=old['attempts']))
dump('RESERVATIONS1250',dict(utc=utc(),before_any_plant=True,books=books,seeds=[1250000000000,1250009999999],audit_revision=a['revision'],metadata=a['files'],initial_reservations_preserved=True))
checkpoint('correct narrative reservations before any plant')
