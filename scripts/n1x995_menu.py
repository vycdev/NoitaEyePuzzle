"""Opening menus only. Preserve shorter944 guesses; never fill unknown prose."""
from n1x995_common import *
MENU944=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/form_templates_20261102/generated/MENU.json')
def menus():
 idx=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json');real=[];decoy=[];seen=set()
 for origin,rows in [('980',[json.loads(s)for s in(ROOT/idx['A27_real']['path']).read_text().splitlines()]),('944',read(MENU944)['alphabets']['27'])]:
  for e in rows:
   prefixes=[(p or'')[:n]for p,n in zip(e['prefixes'],OPEN)];sig=tuple(prefixes)
   if sig in seen:continue
   seen.add(sig);real.append(dict(id=origin+':'+str(e['id']),prefixes=prefixes,origin=origin))
 for e in[json.loads(s)for s in(ROOT/idx['A27_decoy']['path']).read_text().splitlines()]:
  prefixes=[(p or'')[:n]for p,n in zip(e['prefixes'],OPEN)];sig=tuple(prefixes)
  if sig in seen:continue
  seen.add(sig);decoy.append(dict(id='decoy:'+str(e['id']),prefixes=prefixes,origin='decoy'))
 return real,decoy
def crib(e):return[[ABC.index(c)for c in p]for p in e['prefixes']]
def main():
 real,decoy=menus();write(G/'OPENING_MENU995.json',dict(real=real,decoy=decoy));counts=collections.Counter(e['origin']for e in real)
 write(R/'MENU995.json',dict(real_entries=len(real),decoy_entries=len(decoy),by_origin=dict(counts),complete151=sum(sum(map(len,e['prefixes']))==151 for e in real),shorter=sum(sum(map(len,e['prefixes']))<151 for e in real),known_letters=dict(collections.Counter(sum(map(len,e['prefixes']))for e in real)),menu_sha256=sha(G/'OPENING_MENU995.json'),menu944_sha256=sha(MENU944),menu980_index_sha256=sha(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json'),order='980deduplicatedA27then944naturalmenu,then deduplicated980decoys; no artificial2000entry truncation',eye_values_read=False))
 pins=read(R/'PINS995.json');p=MENU944
 if str(p)not in[x['path']for x in pins['rows']]:pins['rows'].append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size));write(R/'PINS995.json',pins)
if __name__=='__main__':main()
