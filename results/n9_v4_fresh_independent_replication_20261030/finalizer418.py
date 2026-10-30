"""Deterministic eight-plant/four-null decision and canonical report payload."""
import hashlib
import json

PLANTS = list(range(418100000, 418100008))
NULLS = list(range(418101000, 418101004))

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()

def finalize(plants, nulls):
    if [x.get('tag') for x in plants] != PLANTS or [x.get('tag') for x in nulls] != NULLS:
        raise ValueError('missing, duplicate or misordered packets')
    for row in plants:
        if row.get('status') == 'COMPLETE':
            d, n = row['distance'], row['length']
            if type(d) is not int or type(n) is not int or n != 476 or not 0 <= d <= n:
                raise ValueError('malformed plant grade')
            if type(row['certified']) is not bool:
                raise ValueError('malformed certificate flag')
            if not (row['certified'] and 50*d <= n) and row.get('classification') not in ('DISCOVERY', 'NOISE', 'UNRESOLVED', 'INFORMATION', 'STABLE-INFORMATION'):
                raise ValueError('missing or malformed miss classification')
        elif row.get('status') not in ('NOT_RUN', 'TIMEOUT'):
            raise ValueError('unknown plant status')
    for row in nulls:
        if row.get('status') not in ('COMPLETE', 'NOT_RUN', 'TIMEOUT'):
            raise ValueError('unknown null status')
        if row['status'] == 'COMPLETE' and type(row.get('accepted')) is not bool:
            raise ValueError('malformed null decision')
    success = sum(r['status'] == 'COMPLETE' and r['certified'] and 50*r['distance'] <= r['length'] for r in plants)
    misses = sum(r.get('classification') in ('DISCOVERY', 'NOISE', 'UNRESOLVED') for r in plants if r['status'] == 'COMPLETE' and not (r['certified'] and 50*r['distance'] <= r['length']))
    all_done = all(r['status'] == 'COMPLETE' for r in plants + nulls)
    accepted = sum(r.get('accepted') is True for r in nulls if r['status'] == 'COMPLETE')
    verdict = ('REPLICATES' if success >= 6 and misses <= 1 and accepted == 0 else 'DOES_NOT_REPLICATE') if all_done else 'INCOMPLETE'
    return dict(verdict=verdict, successes=success, plants=8, diagnostic_misses=misses,
                null_accepted=accepted, null_completed=sum(r['status'] == 'COMPLETE' for r in nulls),
                criterion='at least 6/8 certified at 98%; at most one DISCOVERY/NOISE/UNRESOLVED miss; 0/4 accepted nulls, all completed',
                plants_rows=plants, null_rows=nulls)

def seal(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def verify(value, expected):
    if seal(value) != expected:
        raise ValueError('science product seal mismatch')
    return True
