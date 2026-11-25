"""Exact L1249 catalogue sizes and separate held-out source estimates."""
from collections import Counter
from math import comb, factorial, log2

from ls1748_data import LENGTHS, TOTAL, book, encode, readers

SIZES = (7, 9, 11, 13, 17, 21, 27, 43, 57, 83)


def bank_sizes(n, sites):
    holes = set(range(n)) - set(sites)
    fixed = 1 + 2 * comb(n - 1, 3) + 3 * comb(n - 1, 4)
    moved_to_one_site = n - 2 + comb(n - 2, 2)
    counts = [1]
    for site in sites[1:]:
        already_in_hole = (site - 1) % n in holes
        counts.append(fixed * already_in_hole + (len(holes) - already_in_hole) * moved_to_one_site)
    return counts


def redundancy(language, a):
    corpus = book(language)
    train = encode(corpus[:len(corpus)//6], a)
    held = encode(corpus[len(corpus)//6:len(corpus)//4], a)
    triples = Counter(zip(train, train[1:], train[2:]))
    pairs = Counter(zip(train[:-1], train[1:-1]))
    loss = -sum(count * log2((triples[i, j, k] + 0.5) / (pairs[i, j] + 0.5 * a))
                for (i, j, k), count in Counter(zip(held, held[1:], held[2:])).items())
    return dict(held_out_token_count=len(held), cross_entropy_bits=loss / (len(held) - 2),
                redundancy_over_1027_bits=max(0, log2(a) - loss / (len(held) - 2)) * TOTAL)


def budget(n):
    sites = readers(n)
    a = len(sites)
    names = log2(factorial(n))
    counts = bank_sizes(n, sites)
    rows = sum(map(log2, counts))
    uniform = sum(length * log2(n / a) for length in LENGTHS)
    no_double = sum(log2(n / a) + (length - 1) * log2((n - 1) / a) for length in LENGTHS)
    return dict(cards=n, readers=sites, legal_rows=counts, name_bits=names, row_bits=rows,
                key_bits=names + rows, iid_legality_bits=uniform,
                iid_legality_surplus=uniform - names - rows, no_double_legality_bits=no_double,
                no_double_surplus=no_double - names - rows,
                language={lang: redundancy(lang, a) for lang in ('en', 'fi')})
