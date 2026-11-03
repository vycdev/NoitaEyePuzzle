from lfn981_common import *
def main():
 clock('stage4_shape_before');price('STAGE4',1,30,2400,scope='FN_LONG: one non-search shape receipt;0owner-gate cells and0Eye cells');d=read(R/'LADDER.json');assert d['label']=='FN_LONG'
 shortest=min(s['rung']for s in d['summary']if s['short_recoveries']>=3)
 rows=[r for r in d['rows']if r['rung']==shortest]
 calls=[json.loads(x)for x in(R/'CALLS.jsonl').read_text().splitlines()]
 ri=[2,1.5,1,.5,0].index(shortest);costs=[next(s['wall_seconds']for s in calls if s['name']==f'ladder{ri}_{i}_wrong')for i in range(4)]
 write(R/'SHAPE981.json',dict(label='FN_LONG',shortest_tested_multiplier=shortest,crib_lengths_per_body=[int(n*shortest)for n in OPEN],body_order=['E1','W1','E2','W2','E3','W3','E4','W4','E5'],known_positions=sum(int(n*shortest)for n in OPEN),recoveries=sum(r['short']['recovery']for r in rows),plants=4,cap_seconds=60,wrong_guess_seconds=costs,max_wrong_guess_seconds=max(costs),conservative_two_max_seconds=2*max(costs),scope='Shortest tested uniform multiplier; no individual-body minimality or arbitrary-form-menu speed guarantee. Timing covers4 natural wrong openings with this whole shape, not944partial templates. No gate or Eye access authorized.'))
 write(R/'GATE_EYE_DECISION.json',dict(gate='NOT_ELIGIBLE_FN_LONG',eye='NOT_RUN',reason='Shared-opening-only recovery prerequisite failed; shortest tested recovering rung longer than1x. Owner gate unchanged.',eye_values_read=False,eye_packet_hash_only=True))
 clock('stage4_shape_checkpoint',rung=shortest)
if __name__=='__main__':main()
