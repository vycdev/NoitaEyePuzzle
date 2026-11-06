"""Serial remaining stages; every dependency/checkpoint is fully awaited."""
from pd1143_common import *
def main():
    commands=[('stage3','drive_controls'),('stage3','drive_core'),('stage3','drive_campaign','protocol'),('stage3','drive_campaign','generate','pilot'),('stage3','drive_campaign','run','pilot'),('stage3','drive_campaign','grade','pilot'),('stage4','drive_campaign','generate','gate'),('stage4','drive_campaign','run','gate'),('stage4','drive_campaign','grade','gate'),('stage5','finaleye','freeze'),('stage5','finaleye','import_once'),('stage5','finaleye','run'),('stage5','finaleye','grade'),('stage6','finish','replay'),('stage6','finish','preserve'),('stage6','report')]
    for stage,name,*args in commands:
        clock(stage+'_serial_before_'+name+'_'+'_'.join(args))
        subprocess.run([sys.executable,'-B',str(ROOT/f'scripts/pd1143_{name}.py'),*args],check=True,cwd=ROOT)
        if name=='finaleye' and args==['grade'] and read(R/'EYE_VERDICTS1143.json')['readable_text']:
            return  # The plainly written readable result was already committed.
    clock('stage6_all_work_complete')
    checkpoint('stage6 final timing and complete authorized delivery')
if __name__=='__main__':main()
