"""Powered-only full references under the frozen short-edit statistic."""
from ed1286_pilot import *
def main():
    clock('stage2_before');assert read(R/'STAGE1.json')['powered'],'STAGE2_FORBIDDEN_UNPOWERED'
    began=time.monotonic();corpus=corpora(R/'SOURCES.json');rows=[]
    for lang,law in itertools.product(('en','fi'),LAWS):
        for index in range(1000 if law=='C0nd' else 200):
            remain=2400-(time.monotonic()-began)
            if remain<15:
                dump('STAGE2',dict(status='INCOMPLETE',blocker='Stage2 40-minute limit',completed=len(rows),laws_rejected=[],largest_tested_W_not_rejected=16));return
            row=one(lang,law,index,'main',corpus,min(120,remain-5));rows.append(row)
            with (G/'MAIN_ROWS.jsonl').open('a') as out:out.write(json.dumps(row,allow_nan=False)+'\n')
            if index%50==49:clock('stage2_reference_checkpoint',language=lang,law=law,completed=index+1)
    # Eye values remain unopened; prepare both-tail distributions for Stage3.
    dump('STAGE2',dict(status='COMPLETE',rows=len(rows),laws_rejected=[],largest_tested_W_not_rejected=16,comparison='Stage3 must apply plus-one two-sided ties-included tails and16-fold Bonferroni in both languages; no Eye values read here.'))
    clock('stage2_checkpoint',references=len(rows))
if __name__=='__main__':main()
