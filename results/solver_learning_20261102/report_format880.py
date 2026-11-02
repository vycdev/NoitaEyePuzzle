from pathlib import Path
D=Path(__file__).resolve().parent;p=D/'finish880.py';s=p.read_text()
insert='''def chars(r):
 if r['complete']:return f"{r['correct']}/{r['total']}"
 return f"{r['traced_correct']}/{r['traced']} traced; no complete text"
def wt(r,key='first_witness_seconds'):
 v=r.get(key,-1)
 return f">{r.get('cap_s')} (censored)" if v<0 else f"{v:.6f}"
'''
s=s.replace('def run():',insert+'def run():',1)
s=s.replace('f"{r[\'correct\']}/{r[\'total\']}"','chars(r)')
s=s.replace("r['actions'],r['first_witness_seconds']","r['actions'],wt(r)")
s=s.replace("r['first_witness_seconds'],r['pass']","wt(r),r['pass']")
s=s.replace('f"{r[\'first_witness_seconds\']} / {r[\'second_plaintext_seconds\']}"',"wt(r)+' / '+wt(r,'second_plaintext_seconds')")
s=s.replace("if r['complete']:return chars(r)","if r['complete']:return f\"{r['correct']}/{r['total']}\"")
p.write_text(s)
with (D/'ENGINEERING_LOG.md').open('a') as f:f.write('\n5. Report formatting distinguishes partial-trace character accuracy from completed recovery and labels missing first/second witness times as censored. Stored grades and all numeric values are unchanged.\n')
