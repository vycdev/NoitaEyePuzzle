"""Frozen v5 puzzle-text scoring entry point. Never fits or repairs candidates.

Use: python scripts/sj1042_judge.py --alphabet 27 --input candidate.json
JSON is a string, a list of body strings, or {"text": [...]}. Inputs are exact
lowercase A27/A30 symbols. A failed/unvalidated arm cannot certify readability.
"""
from sj1042_common import *
from sj1042_model import load
import argparse
class Judge:
    def __init__(self,A):
        self.A=A;self.freeze=read(R/f'FREEZE_A{A}_1042.json')
        for p in self.freeze['code']:
            local=ROOT/'scripts'/Path(p['path']).name
            assert not p.get('missing') and sha(local)==p['sha256'],'Frozen judge code changed: '+str(local)
        asset=self.freeze['model']
        assert sha(asset['path'])==asset['sha256'],'Frozen judge model changed'
        self.model=load(A,asset['path'])
    def evaluate(self,texts):
        from sj1042_fit import score
        if isinstance(texts,dict):texts=texts['text']
        if isinstance(texts,str):texts=[texts]
        if not isinstance(texts,list) or not all(isinstance(s,str) for s in texts):raise ValueError('Expected body string or list of body strings')
        if not all(set(s)<=set(ABC[self.A]) for s in texts):raise ValueError('Input must use exact lowercase declared alphabet; no repair or punctuation stripping')
        length=sum(map(len,texts));N=min([110,300,1027],key=lambda x:abs(x-length))
        row=dict(length=N,features=self.model.features(texts),closed_tokens=sum(len([w for w in s.split(' ')[1:-1] if w]) for s in texts))
        raw=score(row,self.freeze['rule'])
        validation=R/f'HELDOUT_A{self.A}_1042.json'
        validated=self.freeze['pilot_pass'] and validation.is_file() and read(validation)['status']=='PASS'
        retained=R/'RETAINED1042.json'
        wired=retained.is_file() and read(retained).get('adoption_eligible',{}).get(str(self.A),False)
        supported=length==1027
        status='VALIDATED' if validated and wired and supported else ('LOW_POWER' if not self.freeze['pilot_pass'] else 'UNVALIDATED')
        return dict(A=self.A,characters=length,bodies=len(texts),reference_length=N,
          exact_reference_length=length in [110,300,1027],features=row['features'],
          diagnostic_acceptance=raw['accepted'],contrast_score=raw['score'],decoder_salad_tail_rank=raw['decoder_salad_tail_rank'],
          status=status,accepted=bool(raw['accepted']) if status=='VALIDATED' else None,
          null_clause_pass=bool(not raw['accepted']) if status=='VALIDATED' else None,
          certification_eligible=status=='VALIDATED',freeze_sha256=sha(R/f'FREEZE_A{self.A}_1042.json'),
          limit='Empirical synthetic decoder-relative rule;110/300and unmatched lengths are report only. Body framing transfer is checked separately on retained synthetic emissions.')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--alphabet',type=int,choices=[27,30],required=True)
    p.add_argument('--input',type=Path,required=True);args=p.parse_args()
    print(json.dumps(Judge(args.alphabet).evaluate(read(args.input)),indent=2,ensure_ascii=False))
if __name__=='__main__':main()
