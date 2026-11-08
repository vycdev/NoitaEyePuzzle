"""Verification-only adapter for the profile simulator's RNG draw order.

No solver, source, model, budget, grading rule or scientific output is changed.
The frozen original verification helper remains byte-preserved.
"""
from cd1186_common import *
import cd1186_model as model
import cd1186_independent as independent
import cd1186_close as close
original_independent=independent.main
original_draw=model.draw

def profile_draw(seed,cfg):
 rng=random.Random(seed);key=dict(period=rng.choice(cfg['periods']),rank=rng.randrange(6),multiplier=rng.randrange(1,83),power=rng.choice(cfg['powers']),shift=rng.randrange(83),offsets=[0]*9)
 key['tau']=[rng.randrange(cfg['r'])for _ in range(27)]
 return key,list(range(83))
def replay_with_profile_draw():
 model.draw=profile_draw
 try:return original_independent()
 finally:model.draw=original_draw

def main():
 assert not(R/'REPLAY1186.json').exists()
 write(R/'REPLAY_ADAPTER1186.json',dict(scope='Verification-only RNG reconstruction; no rerun or regrading of scientific solver outputs.',correction='The profile simulator samples tau immediately after shift; the generic plant sampler samples body offsets first. The frozen extra crosscheck incorrectly reused plant draw for a profile seed. Reconstruct the declared profile draw order, then independently replay its first49cells. Restore the plant sampler before synthetic-input regeneration.',frozen_helper=pin(ROOT/'scripts/cd1186_independent.py'),adapter=pin(Path(__file__))))
 independent.main=replay_with_profile_draw
 close.checkpoint=lambda label:write(R/'DEFERRED_CLOSE_CHECKPOINT1186.json',dict(label=label,reason='Wait for this owned verification child to be reaped and its final memory receipt written, then seal all generated artifacts and push.'))
 close.main()
if __name__=='__main__':main()
