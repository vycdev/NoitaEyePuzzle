"""Regenerate public prose sources missing only at the cache URL; frozen pilot unchanged."""
from nt1113_sources import *
def main():
 clock('stage5_public_source_retry_before');old=read(R/'NATURAL_SOURCE_FEASIBILITY1113.json');members=read(ROOT/'results/multicard_1109_20261106/MEMBERS1109.json');models=[next(m for m in members if m['name']==name)for name in ['CREVASSE_LADDER_01','CREVASSE_LADDER_00','MATRIX_EJECT_01']];rows=[];books=[]
 for prior in [r for r in old['rows']if 'error'in r]:
  b=prior['book'];attempts=[]
  for url in [f'https://www.gutenberg.org/ebooks/{b}.txt.utf-8',f'https://www.gutenberg.org/files/{b}/{b}-8.txt',f'https://www.gutenberg.org/files/{b}/{b}.txt']:
   try:
    response=urllib.request.urlopen(url,timeout=20);raw=response.read();raw.decode('utf-8-sig');(G/f'books/PG{b}.raw.txt').write_bytes(raw);rec=fetch(b);rec['url']=url;rec['redirected_url']=response.url;books.append(rec);s=(G/f'books/A27_{b}.txt').read_text();inp=str(len(models))+'\n'+'\n'.join(' '.join(map(str,u))for m in models for u in m['actions'])+'\n'+s.replace(' ','_')+'\n';scan=json.loads(subprocess.check_output([str(G/'opening_scan')],input=inp,text=True,timeout=120));rows.append(dict(book=b,prior_error=prior['error'],url=url,**scan));print('PUBLIC_SOURCE_RECOVERED',b,scan,flush=True);break
   except Exception as ex:attempts.append(dict(url=url,error=repr(ex)))
  else:rows.append(dict(book=b,attempts=attempts,status='UNAVAILABLE_AT_PUBLIC_UTF8_ENDPOINTS'))
  write(G/'source_retry_progress.json',dict(rows=rows,books=books))
 write(R/'NATURAL_SOURCE_RETRY1113.json',dict(rows=rows,books=books,used_ids=[r['book']for r in books],original_hunt_unchanged=pin(R/'NATURAL_SOURCE_FEASIBILITY1113.json'),sealed_pilot_unchanged=pin(R/'PILOT_INPUT_SEAL1113.json'),exact_mask_pair_total=sum(len(r.get('matches',[]))for r in rows),qualification='Attempted public cache404regeneration at canonical text URLs during closeout; no changes to sealed plants, search settings, results or qualifications. These additional source feasibility results cannot retroactively change the pilot.'))
 clock('stage5_public_source_retry_complete')
if __name__=='__main__':main()
