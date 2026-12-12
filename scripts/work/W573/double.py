from update import run, old, OUT, json, sys, plant

rev=int(sys.argv[1])
ctrl=run(plant(),27,rev,1)
assert ctrl['best']==8
assert run(old.w539.eyes(),27,rev,1)['best']==10
result=run(old.w539.eyes(),27,rev,2)
print(rev,{k:v for k,v in result.items() if k!='positions'},flush=True)
(OUT/f'double{rev}.json').write_text(json.dumps(result)+'\n')
