from common750 import *
# Controller main_stage was written before pilot and has no rare-count/power abort.
# The sealed powered flag remains false and has priority in every later verdict.
save('MAIN_CONTINUATION.json',dict(status='DESCRIPTIVE_UNDER_UNPOWERED',pilot_power=pin(P/'PILOT_POWER.json'),controller=pin(P/'main750.py'),policy='Complete explicitly requested Stage4 synthetic measures under the pre-pilot controller. No rare-count abort. No post-pilot budget increase, gate relaxation, label override or scoreboard credit; powered flag remains false in sealed ledger. The insufficient-power label remains first-match binding.',whole_rule_power80_reachable=load(P/'PILOT_POWER.json')['reachable']))
