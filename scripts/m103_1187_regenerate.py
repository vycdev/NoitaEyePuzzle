"""Regenerate only the four pinned public source books, never fresh reservations."""
from m103_1187_common import *
import urllib.request

def main():
 for row in read(R/'SOURCES1187.json')['books']:
  raw=urllib.request.urlopen(row['url'],timeout=30).read();assert hashlib.sha256(raw).hexdigest()==row['raw']['sha256'],('Publicsourceversionchanged',row['book']);rp=ROOT/row['raw']['path'];rp.parent.mkdir(parents=True,exist_ok=True);rp.write_bytes(raw);s=raw.decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z;body=re.sub('[^'+row['alphabet'][:-1]+']+',' ',s[a.end():z.start()].lower()).strip();p=ROOT/row['normalized']['path'];p.write_text(body);assert pin(p)['sha256']==row['normalized']['sha256']
 print('Four pinned public books regenerated and authenticated; reservations unchanged.')
if __name__=='__main__':main()
