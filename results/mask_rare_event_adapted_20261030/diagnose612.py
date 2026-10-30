"""Independent truth verification after the binding control miss; no new SMC draws."""
from bridge612 import *
def run():
    clock('failed_control_independent_truth_start');x=json.loads((P/'CONTROL_PHYSICAL.json').read_text());bs=audit();checks=[]
    for row in x['rows']:
        if row['score']['pass_control']:continue
        b=bs[row['unit']%len(bs)];op,_=b.opening(row['seed']);k=family(make_core(row['seed'],b.A),row['family']);path=packet(G/'diagnostic'/'failed.packet',b,k,op)
        z=json.loads(subprocess.run([str(G/'independent612'),str(path)],check=True,capture_output=True,text=True).stdout)
        assert z['paths']==row['exact_paths'] and abs(z['probability']-row['exact'])<=1e-12*row['exact']
        checks.append(dict(family=row['family'],group=row['group'],unit=row['unit'],exact=row['exact'],independent=z,source_and_encoder_agree=True,standard_errors=(row['score']['mean']-row['exact'])/row['score']['inner_standard_error']))
    save(P/'FAILED_CONTROL_DIAGNOSIS.json',dict(checks=checks,numerical_bug_found=False,fix_and_rerun_used=False,qualification='Independent face-to-location enumeration confirms truth. Frozen3SE control miss remains binding; no lucky seed, larger particle count or rerun is substituted.'))
    clock('failed_control_independent_truth_complete',numerical_bug_found=False)
if __name__=='__main__':run()
