"""Exact whole-body placement for a relaxation of a partial variable-unit key.

Every assigned label emits its literal string. Each occurrence of an unassigned
label independently emits any 1..max_width characters. Relaxing unassigned
equality can admit false positives but cannot discard a full shared-key witness.
There is no file access here.
"""

class PlacementGate:
    def __init__(self, bodies, sources, max_width=3):
        if type(max_width) is not int or not 1 <= max_width <= 3:
            raise ValueError('width')
        if not isinstance(bodies, (list, tuple)) or not bodies or len(bodies) != len(sources):
            raise ValueError('body/source dimensions')
        if any(not isinstance(b, (list,tuple)) or not b or any(type(c) is not int or c < 0 for c in b) for b in bodies):
            raise ValueError('bodies')
        if any(not isinstance(s, str) for s in sources):
            raise ValueError('sources')
        self.bodies = [tuple(b) for b in bodies]
        self.sources = list(sources)
        self.width = max_width
        self.masks = {}
        self.cached = [{} for _ in bodies]
        self.labels = [tuple(sorted(set(b))) for b in bodies]
        self.metrics = {'calls':0, 'body_evaluations':0, 'cache_hits':0, 'mask_builds':0, 'rejections':0}

    def occurrences(self, text, unit):
        key = (text, unit)
        if key not in self.masks:
            # Bytearray construction avoids repeated growing bigint ORs.
            bits = bytearray((len(text)+8)//8)
            pos = text.find(unit)
            while pos >= 0:
                bits[pos//8] |= 1 << (pos%8)
                pos = text.find(unit, pos+1)
            self.masks[key] = int.from_bytes(bits, 'little')
            self.metrics['mask_builds'] += 1
        return self.masks[key]

    def start_mask(self, bi, assigned):
        """Return every source start admitting the relaxed complete body."""
        if any(not isinstance(v,str) or not 1 <= len(v) <= self.width for v in assigned.values()):
            return 0
        relevant = tuple((c, assigned[c]) for c in self.labels[bi] if c in assigned)
        if relevant in self.cached[bi]:
            self.metrics['cache_hits'] += 1
            return self.cached[bi][relevant]
        self.metrics['body_evaluations'] += 1
        text = self.sources[bi]
        # A zero-token suffix may end at any boundary, including len(text).
        live = (1 << (len(text)+1))-1
        for label in reversed(self.bodies[bi]):
            if label in assigned:
                unit = assigned[label]
                live = self.occurrences(text,unit) & (live >> len(unit))
            else:
                following = 0
                for width in range(1,self.width+1):
                    following |= live >> width
                live = following
            if not live:
                break
        self.cached[bi][relevant] = live
        return live

    def allowed(self, assigned):
        self.metrics['calls'] += 1
        # Whole-key validation precedes all motif-projected cache lookups.
        if any(not isinstance(v,str) or not 1 <= len(v) <= self.width for v in assigned.values()):
            self.metrics['rejections'] += 1
            return False
        for bi in range(len(self.bodies)):
            if not self.start_mask(bi,assigned):
                self.metrics['rejections'] += 1
                return False
        return True
