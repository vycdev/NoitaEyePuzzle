import analyze as a, pathlib, sys, json, subprocess, collections, time
D=a.D; stage=sys.argv[1]; n=int(sys.argv[2]); ns=int(sys.argv[3]); dest=pathlib.Path(sys.argv[4]);dest.mkdir(parents=True,exist_ok=True)
t=time.monotonic(); path=D/'generated'/(stage+'.jsonl');rows=[json.loads(x) for x in path.open()];result,draws=a.process(rows,n,ns,2000)
m=a.validate(rows,n,ns)
for f in set((i//2)%8 for i in range(n)):
 for arm in a.CAND:
  c=collections.Counter(x for i in range(n) if (i//2)%8!=f for x in a.recount(m[i,arm,False]['S']))
  assert result['spectra'][str(f)][arm]==[c[j] for j in range(1,121)]
(dest/'bootstrap.json').write_text(json.dumps(draws,separators=(',',':'))+'\n')
table=dest/'tables.json';table.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');subprocess.run([sys.executable,str(D/'report.py'),str(table),str(dest/'report.md'),'COMPLETED'],check=True)
subprocess.run(['node',str(D/'check_detector.cjs'),str(path)],check=True)
print(json.dumps({'stage':stage,'records':len(rows),'physical':n*4,'nulls':n*4,'protected_blocks':sum(len(r['H']) for r in rows if not r['null']),'all_fold_spectra_independent':True,'seconds':time.monotonic()-t}))
