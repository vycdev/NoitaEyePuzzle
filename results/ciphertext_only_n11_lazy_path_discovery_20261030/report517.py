"""Serialized comparison/selection used in tiny rehearsal and actual reports."""
from fractions import Fraction as Q
import common517 as c
c.install();c.history()
from solver270 import aligned_distance
from solver_single349 import ball_center

def distribution(packet,classes,fibres):
    weights={tuple(r['plaintext']):Q(r['source'])*Q(f['mass']) for r,f in zip(classes,fibres)}
    assert len(classes)==len(fibres) and all(f['complete'] for f in fibres)
    z=sum(weights.values());post={t:w/z for t,w in weights.items()} if z else {}
    radius=sum(packet['params']['lengths'])//50;a=packet['params']['a']
    balls={t:sum(w for u,w in post.items() if aligned_distance(t,u,a)<=radius) for t in post}
    centres=sorted(t for t in balls if balls[t]==max(balls.values())) if balls else []
    selected=ball_center(weights,a,radius) if weights else None
    rank={t:1+sum(w2>w for w2 in weights.values()) for t,w in weights.items()}
    encode=lambda d:{','.join(map(str,t)):str(w) for t,w in d.items()}
    return dict(weights=encode(weights),posterior=encode(post),ball_mass=encode(balls),
        centres=centres,selected=selected,ranks={','.join(map(str,t)):r for t,r in rank.items()})

def grade(packet,result,answer):
    truth=c.canon(x for row in answer['plaintext'] for x in row)
    classes={tuple(r['plaintext']):r for r in result['classes']}
    found=truth in classes
    dist=result.get('distribution');rank=None;inball=False
    if dist:
        rank=dist['ranks'].get(','.join(map(str,truth)))
        if dist['selected'] is not None:
            inball=aligned_distance(truth,dist['selected'],packet['params']['a'])<=sum(packet['params']['lengths'])//50
    return dict(tag=packet['tag'],positive_classes=len(classes),planted_class_discovered=found,
        catalogue_complete=result['complete'],posterior_complete=result.get('posterior_complete',False),
        planted_posterior_rank=rank,planted_in_98_ball=inball,
        success=(rank==1 and result.get('posterior_complete',False)) or inball,selection_scope=('full' if result.get('posterior_complete') else 'discovered subset') if dist else 'no completed exact posterior')

def pilot_summary(rows):
    seconds=sum(x['stats']['solver_seconds'] for x in rows)
    rate=sum(x['positive_classes'] for x in rows)/seconds if seconds else 0
    planted=sum(x['planted_class_discovered'] for x in rows)
    completed=sum(x['catalogue_complete'] for x in rows)
    power=planted>=1 or completed>=1 or rate>=56.7
    return dict(status='POWER_PASS' if power else 'NO_DISCOVERY_GAIN',planted_found=planted,
        of=len(rows),complete_catalogues=completed,positive_classes=sum(x['positive_classes'] for x in rows),
        positive_classes_per_native_second=rate,native_seconds=seconds,rows=rows)
