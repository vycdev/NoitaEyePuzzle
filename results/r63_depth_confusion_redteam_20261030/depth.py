"""Frozen depth independently expressed; no historical depth implementation imported."""
import math
import numpy as np

def number(x):
    return float('nan') if x is None else float('inf') if x == 'INF' else float(x)

def literal(target, rows):
    if len(rows) < 3:
        return None
    def outside(x, population):
        total = 0
        for j, value in enumerate(x):
            if math.isnan(value):
                total += 1
                continue
            values = sorted(row[j] for row in population if not math.isnan(row[j]))
            if values:
                low = values[math.ceil(len(values)*0.025)-1]
                high = values[math.ceil(len(values)*0.975)-1]
                total += value < low or value > high
        return total
    observed = outside(target, rows)
    counts = [outside(row, rows[:i]+rows[i+1:]) for i,row in enumerate(rows)]
    return observed, (sum(c > observed for c in counts) + sum(c == observed for c in counts)/2)/len(counts), counts

class Population:
    def __init__(self, rows):
        self.ids = [r[0] for r in rows]
        assert len(set(self.ids)) == len(self.ids)
        self.matrix = np.array([r[1] for r in rows], dtype=float).reshape(-1,16)
        self.cache = {}

    def prepare(self, source):
        excluded = self.ids.index(source) if source in self.ids else -1
        if excluded in self.cache:
            return self.cache[excluded]
        x = np.concatenate((self.matrix[:excluded],self.matrix[excluded+1:])) if excluded >= 0 else self.matrix
        n = len(x)
        if n < 3:
            return None
        lo = np.full(16,np.nan); hi = lo.copy(); counts = np.zeros(n,dtype=np.int16)
        for j in range(16):
            column = x[:,j]; valid = ~np.isnan(column); sorted_values = np.sort(column[valid]); m = len(sorted_values)
            counts += ~valid
            if not m:
                continue
            lo[j] = sorted_values[math.ceil(.025*m)-1]; hi[j] = sorted_values[math.ceil(.975*m)-1]
            if m > 1:
                indices = np.flatnonzero(valid)
                ranks = np.searchsorted(sorted_values,column[indices],side='right')-1
                l = math.ceil(.025*(m-1))-1; h = math.ceil(.975*(m-1))-1
                low = sorted_values[l+(ranks<=l)]; high = sorted_values[h+(ranks<=h)]
                counts[indices] += (column[indices]<low) | (column[indices]>high)
        result=(x,lo,hi,counts); self.cache[excluded]=result
        return result

    def score(self, source, target):
        prepared=self.prepare(source)
        if prepared is None:
            return None
        x,lo,hi,counts=prepared; target=np.asarray(target); n=len(x)
        outside=int(np.sum(np.isnan(target) | (~np.isnan(lo) & ((target<lo)|(target>hi)))))
        tied=int(np.sum(counts==outside)); larger=int(np.sum(counts>outside))
        return {'n':n,'outside':outside,'p':(larger+tied/2)/n,'equal':tied,
                'calibration':np.bincount(counts,minlength=17).tolist(),
                'ref_missing':int(np.isnan(x).sum()),'ref_inf':int(np.isinf(x).sum()),
                'target_missing':int(np.isnan(target).sum()),'target_inf':int(np.isinf(target).sum())}
