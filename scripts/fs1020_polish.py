"""Readability pass limited to this task's prose and current map additions."""
from fs1020_common import *
import re

def prose(s):
    s=s.replace('92163 ee3','92163ee3').replace('92163ee3','FRAMEHASHMARKER')
    s=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',s)
    s=re.sub(r'\b(all|both|by|with|the|after|in|before|only|across|for|plus|minus|at|every|offsets|exactly|of)(?=\d)',r'\1 ',s)
    s=re.sub(r'\bStep(?=\d)','Step ',s)
    return s.replace('FRAMEHASHMARKER','92163ee3')

def main():
    p=ROOT/'notes/FIRST_SYMBOL_FRAMING_20261104.md';p.write_text(prose(p.read_text()))
    p=ROOT/'notes/IDEAS.md';s=p.read_text();a=s.index('<!-- BEGIN_STEP1020 -->');b=s.index('<!-- END_STEP1020 -->')+len('<!-- END_STEP1020 -->');p.write_text(s[:a]+prose(s[a:b])+s[b:])
    p=ROOT/'README.md';p.write_text('''# Noita Eye Messages

**Step 1020: first-symbol roles; readable text only in synthetic tests.**

Numeric c0 deck rotations cannot match the public openings. A first-action role remains open with 30 letters, and extra leading ciphertext remains open with 27 or 30. A4 recovered 0/6 plants; LDS produced one 99.13% proven-equivalent result; ANNEAL recovered 0/6. No pilot passed, so no new gate or Eye search ran. All 3,014 older 151-letter guesses also contradict these roles' first-letter geometry. The report retains a Finnish source-book freshness qualification.

Details: [report](notes/FIRST_SYMBOL_FRAMING_20261104.md), [proofs](results/first_symbol_framing_1020_20261104/PROOFS1020.md), [recount](results/first_symbol_framing_1020_20261104/RECOUNT1020.json), [ledger](notes/IDEAS.md), [research map](research-map.html). Folded completions: [Marathon 75](notes/MARATHON75_CRIB_CUTS_20261104.md), [hybrid naming](notes/HYBRID_NAMING_20261104.md). Historical [tolerant windows](notes/TOLERANT_WINDOWS_20261104.md) and all owner rules remain preserved.

NEXT: Build c0-compatible natural opening menus and power-test them on fresh synthetic plants before another recovery gate.
''')
    p=ROOT/'data/research-map.json';d=read(p);n=next(n for n in d['nodes']if n['id']=='short-rule-free-naming-crib')
    for key in ['description','observed','limits','rule']:
        if ' Step1020'in n[key]:
            a,b=n[key].split(' Step1020',1);n[key]=a+prose(' Step1020'+b)
    p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':main()
