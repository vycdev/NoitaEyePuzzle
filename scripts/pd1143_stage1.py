"""Serial staged execution; each called operation owns its checkpoint."""
from pd1143_common import *
def main():
    commands=[['controls'],['freshness'],['campaign','protocol'],['campaign','generate','pilot'],['campaign','run','pilot'],['campaign','grade','pilot'],['campaign','generate','gate'],['campaign','run','gate'],['campaign','grade','gate']]
    for name,*args in commands:
        clock('stage1_before_'+name+'_'+'_'.join(args))
        subprocess.run([sys.executable,'-B',str(ROOT/f'scripts/pd1143_{name}.py'),*args],check=True,cwd=ROOT)
    clock('stage1_all_complete')
    checkpoint('stage1 seven deferred pilots and every earned owner gate complete')
if __name__=='__main__':main()
