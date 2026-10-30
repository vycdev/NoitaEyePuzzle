import json,pathlib
D=pathlib.Path('results/lf4_guard_removal_forward_20261030/generated')
for stage,base,n in [('pilot',627000000,8),('main',627100000,64)]:
 en=[];fi=[];i=base
 while len(en)<n or len(fi)<n:
  arr=en if i%9<3 else fi
  if len(arr)<n:arr.append(i)
  i+=1
 trials=[z for pair in zip(en,fi) for z in pair]
 (D/(stage+'_jobs.json')).write_text(json.dumps({'trials':trials,'stage':stage},indent=2)+'\n')
