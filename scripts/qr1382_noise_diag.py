"""Reproduce retained exploratory bank-envelope diagnostics (not extra tests)."""
from qr1382_common import *
import numpy as np
from collections import defaultdict
noise=np.load(BULK/'noise.npy');offset=np.array([r['offset'] for r in json.loads((OUT/'noise_rows.json').read_text())]);offset-=offset.min()
values=defaultdict(list)
for i in range(1404):
    channel,row=divmod(i,468)
    for x,v in enumerate(noise[row,:,channel]):
        if v and abs(v)<255:values[int(offset[i]+x)].append(int(v))
median=np.array([np.median(values[k]) if k in values else np.nan for k in range(max(values)+1)])
envelope=np.array([np.sign(np.median(values[k]))*min(abs(v) for v in values[k]) if k in values else np.nan for k in range(max(values)+1)])
np.save(BULK/'latent_median.npy',median);np.save(BULK/'latent_envelope.npy',envelope)
