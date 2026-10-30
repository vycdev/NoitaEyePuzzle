"""Read-only geometry and copied-source pin check; no search or plant generation."""
from run435 import geometry, pincheck
print({'geometry': geometry(), 'pins_match': all(x['match'] for x in pincheck().values())})
