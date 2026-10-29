from common import *
def main():
    try:os.nice(10);priority='own nice+10'
    except OSError as e:priority='own nice+10 denied; inherited priority: '+str(e)
    save('PRIORITY.json',dict(priority=priority,workers=1,threads=1))
    for p in read('THEORY_FREEZE_AMENDED.json')['pins']:assert pin(p['path'])==p
    for mode in ['covariance','probabilities']:
        clock('0 before '+mode)
        with (GEN/(mode+'_complete.log')).open('x') as f:
            subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'theory_check.cjs'),mode],cwd=ROOT,env=env(),stdout=f,stderr=f,check=True,timeout=3000)
        clock('0 '+mode+' checkpoint')
    z=read('COVARIANCE.json')
    save('TOY_GATE.json',dict(status='PASS',advanced=[a for a in ARMS if a!='LF4'],reference_covariance='LF4 diagnostic conflicts retained; reference not eligible for selection',cells=sum(len(r['cells']) for r in z['arms']),local_cells=sum(c['local_cells'] for r in z['arms'] if r['id']!='LF4' for c in r['cells']),local_mismatches=sum(c['local_bank_mismatches'] for r in z['arms'] if r['id']!='LF4' for c in r['cells']),symmetry_weighted_visited_templates=sum(c['visited_template_cells'] for r in z['arms'] if r['id']!='LF4' for c in r['cells']),visited_conflicts=sum(c['visited_template_conflicts'] for r in z['arms'] if r['id']!='LF4' for c in r['cells']),scope='Signature-identical gates reuse exact results. Covariance logical claims cover each listed arm/cell; executed signatures counted separately.'))
    clock('0 complete checkpoint')
if __name__=='__main__':main()
