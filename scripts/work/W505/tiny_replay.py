"""Recover the returned D oracle counts discarded by E's original logging wrapper."""
from collections import Counter
from unittest.mock import patch
import maps
from filter import filtered
from screen import R,read,write,utc

stats=Counter()
original=maps.test


def trial(packet,event):
    with patch.object(maps,'maps',lambda p,e:filtered(p,e,stats)):
        return original(packet,event)


with patch.object(maps,'test',trial):
    oracle=maps.tiny()
assert oracle==read(R/'maps_tiny.json')
assert stats==read(R/'filter_tiny.json')['stats']
write(R/'filter_tiny_replay.json',dict(utc=utc(),stats=stats,oracle=oracle))
