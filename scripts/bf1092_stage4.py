"""Record the conditional long-job decision; never submits a slot request."""
from bf1092_common import *
def main():
    clock('stage4_before');ladder=read(R/'LADDER1092.json');r=ladder['recoveries'];lowest=ladder['lowest_recovering_rung'];lengths=read(R/'BANKFIRST1092.json')['ladder']['lengths']
    direct=r.get('P1',0)>=3
    # A capped P1 search supplies a lower bound only. There is no validated
    # runtime model here that turns such censoring into a four-hour upper price.
    curve=False
    if direct:
        reason='P1 meets the direct prerequisite; Stage4 program, checkpoint/resume tests and unsubmitted gate-first request are required before closeout.'
    elif r.get('P2',0)>=3:
        reason='P2 recovers, but available P1 caps/completions do not provide a validated four-hour-per-cube completion forecast. No credible upper price is established; no draft.'
    else:
        reason='Neither P1 nor P2 recovers at least3/4 plants; the frozen task prerequisite for a long-job draft is absent.'
    result=dict(eligible=direct or curve,P1_recoveries=r.get('P1',0),P2_recoveries=r.get('P2',0),credible_P1_four_hour_curve=curve,reason=reason,lowest_recovering_rung=lowest,demonstrated_literal_positions=sum(lengths[lowest]) if lowest in lengths else 1027,shortest_necessary_crib='UNKNOWN',eyes_menu_literal_positions=151,price_hours=None,program_built=False,draft=False,submitted=False,eye_access=False)
    write(R/'STAGE4_DISPOSITION1092.json',result);clock('stage4_checkpoint',eligible=result['eligible'],reason=reason)
    if result['eligible']:raise RuntimeError('STAGE4_BUILD_REQUIRED_BEFORE_FINISH')
if __name__=='__main__':main()
