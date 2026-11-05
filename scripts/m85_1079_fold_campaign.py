from m85_1079_campaign import *
def main():
 clock('stage4_fresh_fold_campaign_start');pushed(R/'FOLD_FREEZE1079.json');p=cohort('FOLDMOB','affine','pilot');entry=dict(machine='FOLDMOB',mode='affine',pilot=p['successes'],pilot_passed=p['passed'])
 if p['passed']:
  g=cohort('FOLDMOB','affine','gate');entry.update(gate=g['successes'],gate_passed=g['passed'])
  if g['passed']:
   from m85_1079_eye import eye
   entry.update(eye('FOLDMOB','affine'))
 write(R/'FOLD_STATUS1079.json',entry);clock('stage4_complete');checkpoint('finish fresh FOLDMOB repeated-prefix affine pilot gate nulls and single Eye census')
if __name__=='__main__':main()
