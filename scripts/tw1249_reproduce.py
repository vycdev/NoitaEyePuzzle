"""Regenerate only1249synthetic packets, without searches, ledger edits or pushes.

Use --fetch-sources to restore missing public normalized bodies. Frozen body
hashes must match; downloaded parser metadata need not be byte-identical.
"""
from tw1249_campaign import *
def restore():
 import urllib.request,urllib.parse,html
 versions=read(R/'REPRODUCE1249.json')['Finnish_revisions'];fetched=[]
 for b in read(R/'SOURCES1249.json')['books']:
  bp=ROOT/b['body']['path']
  if bp.exists():assert pin(bp)==b['body'];continue
  if b['language']=='EN':url=b['url']
  else:
   rev=versions[b['book']]['revision'];url='https://fi.wikisource.org/w/api.php?'+urllib.parse.urlencode(dict(action='parse',oldid=rev,prop='text',format='json',formatversion=2))
  raw=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle/1249 frozen source replay'}),timeout=25).read();rp=G/'replay_sources'/Path(b['raw']['path']).name;rp.parent.mkdir(parents=True,exist_ok=True);rp.write_bytes(raw)
  if b['language']=='EN':
   s=raw.decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi;ps=[p for p in re.split(r'\n\s*\n',s[lo.end():hi.start()]) if len(p)>180 and len(p.split())>30]
  else:
   h=json.loads(raw)['parse']['text'];ps=[html.unescape(re.sub('<[^>]+>','',v)) for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];ps=[p for p in ps if len(p)>180 and len(p.split())>25]
  body='\n\n'.join(ps).encode();assert sha(body)==b['body']['sha256'],'PUBLIC_BODY_CHANGED: '+b['title'];bp.parent.mkdir(parents=True,exist_ok=True);bp.write_bytes(body);fetched.append(dict(book=b['book'],url=url,raw=pin(rp),body=pin(bp)))
 return fetched
def main():
 fetched=restore() if '--fetch-sources' in sys.argv else [];rows=[]
 for cp in sorted(R.glob('INPUTS_*.json')):
  cohort=read(cp);packets=[]
  for c in cohort['cases']:
   if c['type']!='plant':continue
   p,a=model.plant(c['language'],c['seed'],kind='S3');hidden=set(read(R/'PROTOCOL1249.json')['unknown_order'][:cohort['k']])
   if cohort['phase']=='Tpilot':p.update(crib=a['plaintext'],fixed_actions={'0':a['T'][0]},cap=cohort['cap'])
   else:p.update(crib=a['plaintext'],fixed_q=a['q'],fixed_actions={str(j):rr for j,rr in enumerate(a['T']) if j not in hidden},cap=cohort['cap'],fold_words=True,engine='matrix')
   ip=G/'replay/inputs'/(c['tag']+'.json');ap=G/'replay/answers'/(c['tag']+'.json');write(ip,p);write(ap,a);assert pin(ip)['sha256']==c['input']['sha256'];assert pin(ap)['sha256']==c['answer']['sha256'];packets.append(p);rows.append(dict(tag=c['tag'],input_hash_matches=True,answer_hash_matches=True))
  for j,c in enumerate(x for x in cohort['cases'] if x['type']=='null'):
   cert=read(ROOT/c['certificate']['path']);p,got=model.matched_null(packets[(0,2)[j]],cert['seed']);assert got==cert;ip=G/'replay/inputs'/(c['tag']+'.json');write(ip,p);assert pin(ip)['sha256']==c['input']['sha256'];rows.append(dict(tag=c['tag'],input_hash_matches=True,null_certificate_matches=True))
 dump('PACKET_REPLAY1249',dict(utc=utc(),status='PASS',rows=rows,fetched=fetched,no_searches=True,no_answer_files_read=True));print('PASS',len(rows),'packet inputs; planted answer hashes and null certificates match',flush=True)
if __name__=='__main__':main()
