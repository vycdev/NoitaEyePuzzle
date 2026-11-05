"""Future-only nonoverlapping M69-09 suffix, with the authenticated1072nulls."""
from tp1078_common import *
from tp1078_census import m69_engine, verify_frozen
import argparse
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--begin',type=int,required=True);ap.add_argument('--end',type=int,default=2**32);ap.add_argument('--seconds',type=float,default=158000);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--preflight',action='store_true');a=ap.parse_args()
    verify_frozen();prev=read(R/'EYE1078_M69-09.json');assert prev['label']=='EYE_PARTIAL'and not prev['legal_keys'];assert a.begin==prev['combined_range'][1]and a.end==2**32 and a.begin<a.end
    assert sha(ROOT/prev['output']['path'])==prev['output']['sha256']and read(G/'eye09/SEAL.json')['sha256']==prev['output']['sha256']
    null=read(CP/'NULLS1072_M69-09.json');push=read(CP/'NULL_PUSH1072.json');assert null['status']=='NULL_EMPTY'
    rel='results/copy_premise_1072_20261105/NULLS1072_M69-09.json';assert subprocess.check_output(['git','show',push['commit']+':'+rel])==(CP/'NULLS1072_M69-09.json').read_bytes()
    for row in null['rows']:
        for k in ['input','output']:assert sha(row[k]['path'])==row[k]['sha256']
    out=(ROOT/a.out).resolve();assert out.is_relative_to(G.resolve())and not out.exists();assert 0<a.seconds<158400
    if a.preflight:print(canon(dict(status='PREFLIGHT_PASS_NO_ENGINE',range=[a.begin,a.end],nulls_reused=4,out=str(out))),flush=True);return
    ct=read(G/'inputs/EYE_INPUT1078.json')['ciphertext'];E=m69_engine();helper=definitions(ROOT/'scripts/m69r1064_resume.py',{'enumerate_once'})['enumerate_once']
    z=helper(E['Engine'](),8,ct,a.begin,a.end,a.seconds,out);print(canon(read(out/'FINISH.json')),flush=True)
    if z['hits']:print('LEGAL_PUZZLE_KEY_SEALED: push seal before independent physical decoding and frozenA27v3review; no solved claim.',flush=True)
if __name__=='__main__':main()
