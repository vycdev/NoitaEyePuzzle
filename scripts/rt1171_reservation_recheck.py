"""Audit the exact pre-plant safe metadata allowlist, including string-valued book IDs."""
from rt1171_common import *
inv=read(G/'reservation_inventory.json')['blobs'];fresh=read(R/'RESERVATIONS1171.json');ids=fresh['reserved_ids']
pattern=re.compile(r'(?<![A-Za-z0-9])(?:'+'|'.join(map(str,ids))+r')(?![A-Za-z0-9])')
raw=subprocess.check_output(['git','cat-file','--batch'],input=''.join(x['blob']+'\n'for x in inv).encode());pos=0;overlaps=[]
for row in inv:
 end=raw.index(b'\n',pos);head=raw[pos:end].split();size=int(head[-1]);body=raw[end+1:end+1+size];pos=end+1+size+1
 assert head[0].decode()==row['blob']and head[1]==b'blob'
 found=pattern.findall(body.decode())
 if found:overlaps.append(dict(path=row['path'],blob=row['blob'],ids=found))
assert not overlaps,overlaps
write(R/'RESERVATION_RECHECK1171.json',dict(status='PASS',scope='Exact initial pre-plant safe committed blob allowlist; forbidden task/long-job namespaces remain unopened. Independent lexical ID check also covers string-valued IDs.',metadata_blobs=len(inv),reserved_ids=ids,overlaps=overlaps,hash_overlap_prechecked=True,fresh_cases_generated=0,inventory=pin(G/'reservation_inventory.json')))
