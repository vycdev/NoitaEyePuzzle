"""Independent941 full-text v3 reconstruction; no production scorer imports."""
from a27_speed946_common import *
def require(test,field,*args):
 assert test,(field,args)
def equal(actual,expected,field):
 assert actual==expected,(field,actual,expected)
class Readability:
    """All selected v3 terms reconstructed directly from the frozen T books/LM."""
    def __init__(self, root):
        import numpy as np
        folder = root / 'results/a27_speed_20261102'
        books = folder / 'generated/books'
        texts = [(books / f'text{x}.txt').read_text().split() for x in (11, 84)]
        self.unigram = collections.Counter(w for words in texts for w in words)
        self.bigram = collections.Counter(pair for words in texts for pair in zip(words, words[1:]))
        self.N = sum(self.unigram.values())
        self.V = len(self.unigram)
        self.lp = np.load(books / 'lm27.npy')
        self.base = read(folder / 'generated/CALIBRATION.json')['rules']['27']
        self.rule = read(folder / 'READABILITY_FREEZE.json')['rules']['27']

    def features(self, packet):
        equal([len(b) for b in packet], L, 'readability.lengths')
        grams, costs = [], []
        exact_score = 0.0
        exact_uni = 0.0
        oov = pairs = ascending = repeats = triplets = 0
        ratios = {str(a): [] for a in (1., 10., 100.)}
        abc = 'abcdefghijklmnopqrstuvwxyz '
        denominator = self.N + .1 * (self.V + 1)
        for body in packet:
            body_indices = []
            require(all(type(v) is int and 0 <= v < 27 for v in body), 'readability.alphabet')
            for j in range(len(body) - 3):
                index = 0
                for v in body[j:j + 4]:
                    index = 27 * index + v
                grams.append(float(self.lp[index]))
                body_indices.append(index)
            exact_score += float(self.lp[body_indices].sum())
            words = [w for w in ''.join(abc[v] for v in body).split(' ')[1:-1] if w]
            triples = list(zip(words, words[1:], words[2:]))
            triplets += len(triples)
            repeats += len(triples) - len(set(triples))
            for w in words:
                cost = math.log(denominator / (self.unigram[w] + .1))
                costs.append(cost)
                exact_uni += cost
                oov += len(w) if not self.unigram[w] else 0
            for u, v in zip(words, words[1:]):
                pairs += 1
                ascending += u <= v
                prob = (self.unigram[v] + .1) / denominator
                for alpha in (1., 10., 100.):
                    ratios[str(alpha)].append(math.log((self.bigram[u, v] + alpha * prob) /
                                                       (self.unigram[u] + alpha) / prob))
        return dict(score=exact_score, unigram_cost=exact_uni, oov_chars=oov,
                    pair_count=pairs, repeat_trigram_fraction=repeats / max(1, triplets),
                    ascending_pair_fraction=ascending / max(1, pairs),
                    llr={a: sequential(values) / max(1, pairs) for a, values in ratios.items()})

    def accepts(self, features):
        f, b, r = features, self.base, self.rule
        return (f['score'] >= b['ngram_floor'] and
                f['unigram_cost'] + 2 * f['oov_chars'] <= b['word_ceiling'] and
                f['llr'][str(r['alpha'])] >= r['llr_floor'] and
                f['repeat_trigram_fraction'] <= r['repeat_ceiling'] and
                f['ascending_pair_fraction'] <= r['ascending_ceiling'])


def sequential(values):
 total=0.0
 for value in values:total+=value
 return total
