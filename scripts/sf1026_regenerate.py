"""Reproduce frozen controls in a CLEAN generated directory, never repair them.

This utility was not executed in the original run. It deliberately reproduces
the recorded inequality-fault failure and does not start pilots or Eye work.
Clock fields and output hashes naturally differ on a new replay.
"""
from sf1026_common import *
def main():
 assert not list((G/'outputs').glob('*')),'Use only a clean task-generated directory; preserve historical outputs.'
 pins=read(R/'PINS1026.json')
 for row in pins['files']:
  if 'owned'not in row:continue
  p=Path(row['path']);p=p if p.is_absolute()else ROOT/p;dst=ROOT/row['owned'];assert sha(p)==row['sha256'],p;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
 # The reduced table and full-size exposed controls are immutable dependencies.
 src=OG/'tables/reduced_A4.actions';shutil.copy2(src,G/'tables/reduced_A4.actions')
 ip=G/'inputs/REPLAY1024.in';shutil.copy2(OG/'inputs/C_EN0.in',ip);execute('REPLAY1024',ip,27,engine='pinned_S',cap=10)
 import urllib.request
 for b in read(R/'RESERVATIONS1026.json')['fresh_books']:
  p=G/'books'/f'pg{b["book"]}.txt';p.write_bytes(urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{b["book"]}/pg{b["book"]}.txt',timeout=30).read());assert sha(p)==b['raw_sha256']
  raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and end
  text=unicodedata.normalize('NFC',raw[a.end():end.start()].lower());text=''.join(c for c in re.sub(r'\s+',' ',text)if c in ABC[b['A']]).strip();assert hashlib.sha256(text.encode()).hexdigest()==b['normalized_sha256'];(ROOT/b['path']).write_text(text)
 # Historical metadata snapshots and Git/catalogue logs are provenance, not
 # numerical inputs. Their recorded hashes stay historical, never rewritten.
 oldmenu=read(R/'MENUS1026.json');from sf1026_menu import main as menu
 menu();newmenu=read(R/'MENUS1026.json');assert oldmenu['menus']==newmenu['menus']
 from sf1026_controls import main as controls
 controls();c=read(R/'CONTROLS1026.json');assert not c['passed']and'fault not caught'in c['failure']
 print('Reproduced recorded control failure. No pilot/gate/Eye work permitted.',flush=True)
if __name__=='__main__':main()
