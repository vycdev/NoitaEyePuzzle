import json,pathlib,subprocess
p=pathlib.Path(__file__).parent;data=json.loads((p/'generated/census/table.json').read_text());rows=[]
for f in data['keys']:
 n,a,lf=f['n'],f['a'],f['lf'];c=f['cipher'];e=f['edges'];w=f['words'];inp=f'{n} {a} {lf} 0 2 {len(e)}\n'+''.join(f'{len(b)} '+' '.join(map(str,b))+'\n' for b in c)+''.join(' '.join(map(str,x))+'\n' for x in e)+''.join(' '.join(map(str,x))+'\n' for x in w)
 z=list(map(int,subprocess.check_output([str(p/'generated/same_text')],text=True,input=inp).split()));orbit=__import__('math').factorial(n)//(n-a) if lf else __import__('math').factorial(n);assert z[2]>=orbit and z[2]%orbit==0
 rows.append({'seed':f['seed'],'n':n,'a':a,'reader':lf,'same_plaintext_keys':z[2],'coordinate_orbit':orbit,'other_coordinate_classes':z[2]//orbit-1})
print(json.dumps(rows,indent=2))
