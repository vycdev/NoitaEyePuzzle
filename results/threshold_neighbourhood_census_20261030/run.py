import json,time,sys
import census as c

def main():
 mode=sys.argv[1];start=time.monotonic();c.checkpoint(mode+'-start');raw,closed=c.load();groups=raw[:4] if mode=='pilot' else raw
 rows=c.make_rows(groups,closed);path=c.G/(mode+'.jsonl');c.export(path,rows)
 seal={'utc':c.now(),'sha256':c.filehash(path),'bytes':path.stat().st_size,'rows':len(rows),'groups':[g['trial'] for g in groups]}
 (c.G/(mode+'_seal.json')).write_text(c.canon(seal)+'\n')
 a=c.build(path,rows,c.G/(mode+'_report'));b=c.build(path,json.loads(json.dumps(rows)),c.G/(mode+'_clean'))
 assert a==b and (c.G/(mode+'_report/report.md')).read_bytes()==(c.G/(mode+'_clean/report.md')).read_bytes()
 if mode=='main':
  for g in groups:c.physical(g)
 elapsed=time.monotonic()-start;c.checkpoint(mode+'-complete',seconds=elapsed,rows=len(rows),originals=len(groups)*2,nulls=len(groups)*2,rebuild=True)
 print(c.canon({'mode':mode,'seconds':elapsed,'rows':len(rows),'seal':seal}))
if __name__=='__main__':main()
