"""Operational native-audit fix; frozen models, seeds and scoring unchanged."""
import json, subprocess, sys
import marathon9_run as R

def native(packet, score):
    S,H=packet['S'],packet['H']
    def invoke(skip_relations=False):
        data=[f'{len(S)} {len(H)}']+[' '.join(map(str,[len(s)]+s)) for s in S]
        for h in H:data.append(' '.join(map(str,[h['i'],h['j'],h['start'],h['end'],h['offset'],1 if skip_relations else int(R.C.exact_ae(h)),len(h['arrows'])]+[z for xy in h['arrows'] for z in xy])))
        p=subprocess.run([str(R.GEN/'marathon9_counter'),'3','2000000000','8','above'],input='\n'.join(data)+'\n',text=True,capture_output=True,env=R.C.env(),timeout=5)
        q=json.loads(p.stdout);assert q['status'] in ['ok','ABOVE'],q
        return q
    original=invoke();q=original
    if original['status']=='ABOVE' and original['closures']==0:
        # Only the relation-skip flags change. These flags are not consulted
        # anywhere in the unchanged native closure DFS.
        q=invoke(True)
    assert min(q['closures'],69)==min(score['closures'],69),(q,score)
    assert min(original['relations'],119)==min(score['noncommuting'],119)
    if original['status']=='ok':assert original['relations']==score['noncommuting']
    return dict(**q,second_closure_only_call=q is not original,original_relations=original['relations'],original_status=original['status'],all_card_thresholds_match=True)

R.native=native
old_generate=R.generate
def generate(label,*args):
    p=R.GEN/(label+'_packets.jsonl')
    return R.rows(p) if p.exists() else old_generate(label,*args)
R.generate=generate
old_score=R.score_packets
R.score_packets=lambda label,ps:old_score(label+'_completed',ps)
if __name__=='__main__':
    {'pilot':R.pilot,'main':R.main_cohorts}[sys.argv[1]]()
