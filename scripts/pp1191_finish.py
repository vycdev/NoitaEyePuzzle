"""Plain-English delivery polish; no new puzzle experiments or grading."""
from pp1191_common import *
if __name__=='__main__':
 gate=read(R/'OWNER_GATE1191.json');eye=read(R/'EYE1191.json');scaling=read(R/'SCALING1191.json');h=[v for v in scaling['rows'] if v['rung']=='H'];n=sum(v['result'].get('grade',{}).get('success',False) for v in h);readable=(R/'ALERT1191.json').exists()
 fourth=('A readable Eye candidate is preserved for independent review.' if readable else 'The real-message comparison remained unresolved, and no readable Eye text appeared.')
 fifth=('Knowing every letter step allowed both practice packets to decode, so the remaining difficulty lies in the joint search for steps and symbol names.' if n==2 else 'Knowing every letter step still left at least one practice packet unresolved, so searching for the symbol names remains difficult within this budget.' if n==1 else 'Both practice searches still ran out of time when every letter step was supplied, so symbol-name recovery remains difficult within this budget.')
 summary=f'''<!-- BEGIN_DAILY_STEP1191 -->
## Daily summary — November 8, 2026, step 1191

We built a puzzle solver that connects possible clock and letter choices across every message position.
It decoded both practice packets exactly when the first twelve letters of each message were supplied, while the previous solver ran out of time.
The fresh four-message recovery check passed with {', '.join(map(str,gate['per_plant_counts']))} correct characters, and the single remaining difference was proved to give the same ciphertext under a legal key.
{fourth}
{fifth}
<!-- END_DAILY_STEP1191 -->'''
 p=ROOT/'notes/IDEAS.md';s=p.read_text();s,count=re.subn(r'<!-- BEGIN_DAILY_STEP1191 -->.*?<!-- END_DAILY_STEP1191 -->',lambda _:summary,s,flags=re.S);assert count==1;p.write_text(s)
 nexttask=('Test early MRV branching on shared naming domains in PHASEPROP, with fresh ciphertext-only synthetic plants and exact controls before any new Eye run.' if n<2 else 'Test explicit h-domain branching in PHASEPROP on fresh ciphertext-only plants, with exact controls before any new Eye run.')
 note=ROOT/'notes/PHASEPROP_20261108.md';s=note.read_text();s=re.sub(r'^NEXT:.*$',lambda _:'NEXT: '+nexttask,s,flags=re.M);extra='\nThe [C12 menu request draft](PHASEPROP_C12_MENU_DRAFT_20261108.md) includes a passed anonymous-class certificate at the actual public-phase first cells; the class indices are variable names, not proposed plaintext. [Explicit gate equivalence certificates](../results/phaseprop_1191_20261108/EQUIVALENCE1191.json) link both legal physical keys to the identical ciphertext for every recovered gate plant.\n'
 assert extra not in s;s=s.replace('\nNEXT:',extra+'\nNEXT:');s=s.replace('Every passing-encoding development row', 'C12 development and fresh-gate solves consumed seconds rather than their reserved caps. Every passing-encoding development row');note.write_text(s)
 readme=ROOT/'README.md';readme.write_text(re.sub(r'^NEXT:.*$',lambda _:'NEXT: '+nexttask,readme.read_text(),flags=re.M))
 mp=ROOT/'data/research-map.json';d=read(mp);next(v for v in d['nodes'] if v['id']=='copy-structure-admission-1163')['next']=nexttask;write(mp,d)
 subprocess.run(['git','add','--','notes/PHASEPROP_C12_MENU_DRAFT_20261108.md'],check=True)
 mapchecks();checkpoint('stage5 plain-English five-sentence summary and reviewable C12 menu draft')
