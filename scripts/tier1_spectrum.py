"""A34 cheap screen: complex eye samples as a possible acoustic/IQ waveform."""
import argparse
import cmath
import hashlib
import json
from math import sqrt
from pathlib import Path
import random
from tier1_music import streams
from tier1_voxel import upper_ranks

POINTS = (0, 1, 1j, -1, -1j)


def fft(samples):
    n = 1
    while n < len(samples): n *= 2
    data = list(samples)+[0j]*(n-len(samples))
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit: j ^= bit; bit >>= 1
        j ^= bit
        if i < j: data[i], data[j] = data[j], data[i]
    width = 2
    while width <= n:
        twiddle = cmath.exp(-2j*cmath.pi/width)
        for start in range(0, n, width):
            factor = 1+0j
            for k in range(width//2):
                a = data[start+k]; b = factor*data[start+k+width//2]
                data[start+k] = a+b; data[start+k+width//2] = a-b
                factor *= twiddle
        width *= 2
    return data


def waveform_metrics(digits):
    samples = [POINTS[int(d)] for d in digits]
    mean = sum(samples)/len(samples)
    samples = [z-mean for z in samples]
    spectrum = fft(samples)
    power = [abs(z)**2 for z in spectrum[1:]]
    peak = max(power)/sum(power) if sum(power) else 0
    correlations = []
    for lag in range(1, min(32, len(samples)-1)+1):
        left, right = samples[:-lag], samples[lag:]
        numerator = abs(sum(a.conjugate()*b for a, b in zip(left, right)))
        denominator = sqrt(sum(abs(a)**2 for a in left)*sum(abs(b)**2 for b in right))
        correlations.append(numerator/denominator if denominator else 0)
    return peak, max(correlations, default=0)


def metrics(messages, labels):
    totals = {name: 0 for name in ('canonical_spectral_peak', 'physical_spectral_peak',
                                  'canonical_lag_peak', 'physical_lag_peak')}
    for name, message in messages.items():
        parts = streams({name: message}, labels)
        for frame, digits in [('canonical', parts['canonical_digits'][0]),
                              ('physical', ''.join(parts['physical_rows']))]:
            peak, lag = waveform_metrics(digits)
            totals[frame+'_spectral_peak'] += peak/len(messages)
            totals[frame+'_lag_peak'] += lag/len(messages)
    return totals


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--nulls', type=int, default=199)
    ap.add_argument('--seed', type=int, default=202610100034)
    args = ap.parse_args()
    probe = fft([cmath.exp(2j*cmath.pi*3*i/16) for i in range(16)])
    assert abs(probe[3]-16) < 1e-10 and sum(abs(x)**2 for i, x in enumerate(probe) if i != 3) < 1e-18
    example = '102234142332104342312214043214'
    a = waveform_metrics(example); b = waveform_metrics(example.translate(str.maketrans('1234','2143')))
    assert all(abs(x-y) < 1e-10 for x, y in zip(a, b))  # D4 reflection
    root = Path(__file__).resolve().parents[1]; source = root/'data/derived/messages.json'
    messages = json.loads(source.read_text(encoding='utf8'))['messages']
    actual = metrics(messages, list(range(83))); rows = [actual]; rng = random.Random(args.seed)
    for _ in range(args.nulls):
        labels = list(range(83)); rng.shuffle(labels); rows.append(metrics(messages, labels))
    ranks = {name: upper_ranks(rows, name) for name in actual}
    minima = [min(column[i] for column in ranks.values()) for i in range(len(rows))]
    exceedances = sum(rank <= minima[0] for rank in minima[1:]); p = (exceedances+1)/len(rows)
    output = root/'results/tier1_spectrum_20261010'; output.mkdir(parents=True, exist_ok=True)
    gen = output/'generated'; gen.mkdir(exist_ok=True); bulk = gen/'metric_rows.json'
    bulk.write_text(json.dumps(rows)+'\n', encoding='utf8')
    paths = [source, root/'scripts/tier1_music.py', root/'scripts/tier1_voxel.py',
             root/'data/research-map.json', root/'notes/IDEAS.md']
    result = {'idea': 'A34', 'tier': 1, 'status': 'SIGNAL' if p <= .01 else 'NOTHING',
              'hypothesis': 'Four directed eyes are quadrature complex waveform samples; centre is zero.',
              'expected': 'Unusual non-DC spectral concentration or stable lag correlation across messages.',
              'duplicate_check': 'No Fourier/spectral/acoustic/autocorrelation node in named research map; A34 untested in ledger.',
              'mapping': '0,1,i,-1,-i; allD4 rotations/reflections have identical all-bin power and absolute lag metrics and are deduplicated.',
              'framing': 'First16 canonical labels removed per body; canonical digits or retained physical cells flattened row-major, no message joins.',
              'menu': 'Allnon-DC FFT bins, power-of-two zero padding, mean subtraction; maxabsolute normalized lag1..32; equal9-body averages; four frame/metric maxima calibrated by symmetric minimum-rank.',
              'observed': actual, 'individual_add_one_tails': {name: ranks[name][0]/len(rows) for name in actual},
              'null': {'trials': args.nulls, 'seed': args.seed, 'policy': 'Common uniform83-label permutation preserves equality, shared headers, no adjacent label repeats and original lengths.', 'exceedances': exceedances, 'combined_add_one_tail': p},
              'implementation_checks': 'Known16-sample complex sinusoid FFT and D4 reflection invariance checks pass.',
              'inputs': [{'path': str(path.relative_to(root)), 'size_bytes': path.stat().st_size, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()} for path in paths],
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'generated': {'path': str(bulk.relative_to(root)), 'size_bytes': bulk.stat().st_size, 'sha256': hashlib.sha256(bulk.read_bytes()).hexdigest()},
              'regeneration': f'python scripts/tier1_spectrum.py --nulls {args.nulls} --seed {args.seed}',
              'limitations': ['No independent source supplies an acoustic decoder or sample rate.', 'The sqrt(-1) developer remark is a joke accompanied by ignorance, not a constraint.', 'No audio playback, spectrogram-selected letters or acoustic-family exclusion.']}
    (output/'RESULT.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf8', newline='\n')
    print(json.dumps({'idea': 'A34', 'status': result['status'], 'observed': actual, 'p': p}))


if __name__ == '__main__':
    main()
