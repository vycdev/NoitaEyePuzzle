from common717 import *
def main():
    clock('stage2_freeze_before')
    books=load(OLD/'INPUTS.json')['books'];checks=[]
    for x in books:
        p=ROOT/x['copy']['path'];q=pin(p);assert q==x['copy'];checks.append(q)
    manifest=load(OLD/'GENERATED_MANIFEST.json');sealed=[]
    for q in manifest['files']:
        if q['path'].endswith(('main_jobs.json','main_packets.jsonl','main_rows.jsonl')):
            assert pin(ROOT/q['path'])==q;sealed.append(q)
    code=[pin(p) for p in (D/'reused705').rglob('*') if p.is_file()]
    save('INPUTS.json',dict(books=checks,sealed705=sealed,reused_code=code,standard_loader='scripts/related_text_models_20261025.cjs NAMES=east1,west1,...; values.slice(1)',own_read_guard_change='Copied base705.cjs permits own task closure and705 generated/public read-only; no705 file changed.',priority='nice requests were denied by sandbox; command still ran. No system/other-process changes. Single numerical worker and explicit thread caps remain enforced.'))
    save('PROTOCOL.json',dict(step=717,namespace=717000000,posthoc=True,exposed=['all task-published constants','705 main P5/K0 joints801/945,corners0/64,E0/2,J82/61,S280/78,early.265734/.118679','P5 nullJ92 and nearby K0nullJ65','685 and709 support theorem','frozen gap table2..12, gap2count5'],source_rescale='none',arms=load(D/'MENU.json'),pilot=dict(base=717100000,n=256,null_n=64),main=dict(base=717200000,min_n=2048,max_n=8192,null_n=512),selection='Kills first, then mechanism exact paired sign p<.01 drop versus P5_BASE; retain at most2 by corners then J5 then menu order.',corner='Pinned661 five floors,S2in45..95,early<=6/144,late>=8/144',E='corner and R>=363,J>=111,M>=252',mask='first49 aligned E1/W1 ticks exactly24=,4!=,4=,4!=,13=; suffix unconstrained',finalizer_order=['FAILED_CONTROL','FACTORY_FAULT','NO_ELIGIBLE_ARM','KILLED','NO_MECHANISM','NULL_REACHES','UNPOWERED_COHORT','CODED_CANDIDATE','CODED_PARTIAL','MAP_TRADEOFF','NONE'],tests='exact one-sided McNemar for corner binaries; exact paired sign for occupancy decrease; groups are units; own-null tests only512 matched pairs; pooled positive rule, language splits reported',planning=dict(arm_corner=.08,K0_corner=.03,null_corner=.03,arm_E=.0025,K0_E=.001),validation='16 distinct8EN8FI blocks with all arms;8 truly seed-regenerated; physical all originals; independent coverage; empty-directory canonical table rebuild; every adapter rehearsed beforepilot',repair_budget=dict(crashes=2,logic=1,formatting=3),nominal_only='log2(83!)+A*m*log2(C(83,2)) plus reader/code/shared-S descriptions; seeded constructive prior is nonuniform and correlated, no effective key-entropy or inferred Eye bits.'))
    seal('STAGE2_SEAL.json');clock('stage2_checkpoint')
if __name__=='__main__':main()
