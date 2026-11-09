"""Improve the owned prose without changing frozen scientific receipts."""
from m107_1211_common import *


def clean(text):
    for old, new in (
        ('post49', 'post-49'), ('pre49', 'pre-49'),
        ('publicpost-49', 'public post-49'), ('EN/FIjoint', 'EN/FI joint '),
        ('K506/6', 'K50 6/6'), ('AFtuples', 'AF tuples'),
        ('outerAF', 'outer AF'), ('full-filterSAT', 'full-filter SAT'),
        ('completeUNSAT', 'complete UNSAT'), ('FreshRpilots', 'Fresh R pilots'),
        ('matchednulls', 'matched nulls'), ('sealedparents', 'sealed parents'),
        ('modP', 'mod P'), ('perbody', 'per body'),
        ('A27v3is', 'A27v3 is'), ('in0..6', 'in 0..6'),
        ('pinnedA27', 'pinned A27'),
    ):
        text = text.replace(old, new)

    def token(match):
        word = match.group()
        # Scientific identifiers and source filenames retain their exact spelling.
        if '_' in word or re.fullmatch(r'[A-Z][A-Z0-9/-]*', word):
            return word
        word = re.sub(r'(?<=[a-z])(?=\d)', ' ', word)
        return re.sub(r'(?<=\d)(?=[A-Za-z])', ' ', word)

    parts = re.split(r'(`[^`]*`)', text)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r'[A-Za-z0-9_.,!+>=/-]+', token, parts[i])
    text = ''.join(parts)
    for old, new in (
        ('All 200 ordinary', 'All 200 ordinary'),
        ('shared 83-glyph', 'shared naming of 83 glyphs'),
        ('and 83!names', 'and 83! names'),
        ('mod P`', 'mod P`'),
        ('v[b]in ', 'v[b] in '), ('6 per body', '6 per body'),
        ('k 12/k 36 with', 'k=12 or k=36 with'),
        ('one 7-menu suffix detent/body', 'one seven-value suffix detent per body'),
        ('2 EN+2 FI)and 4', '2 EN + 2 FI) and 4'),
        ('4 fresh plants(', '4 fresh plants ('),
        ('up 60 seconds', 'up to a multiple of 60 seconds'),
        ('3,600 second Rcall', '3,600-second R call'),
        ('1,800 second exact', '1,800-second exact'),
        ('an Rcall', 'an R call'), ('full-packet 3,600', 'full-packet 3,600'),
        ('First 49 emissions', 'The first 49 emissions'),
        ('|\n**QUADRATIC_STAIR gate', '|\n\n**QUADRATIC_STAIR gate'),
        ('A27 v 3 is', 'A27v3 is'),
        ('>= 3/4 at>= 1,007/1,027 with', 'at least 3/4 at 1,007/1,027 or better, with'),
    ):
        text = text.replace(old, new)
    text = re.sub(r'(\d{4}-\d\d-\d\d) T', r'\1T', text)
    for old, new in (
        ('The The first 49 emissions', 'The first 49 emissions'),
        ('one shared naming of 83 glyphs naming', 'one shared naming of 83 glyphs'),
        ('every first 49 constraint', 'every constraint from the first 49 cells'),
        ('complete 16 tuple menus', 'complete menus of 16 tuples'),
        ('rule,320 more checks', 'rule, adding 320 more checks'),
        ('`(t-ALIGN[b]+offset[b]+2*v[b])mod P`', '`(t-ALIGN[b]+offset[b]+2*v[b]) mod P`'),
        ('every t>=49', 'every `t>=49`'),
        ("base's exact all 9 first 49 blocks", "base's exact first 49 cells of all nine bodies"),
        ('moduloP', 'modulo P'),
        ('bits:6,533,760', 'bits: 6,533,760'),
        ('tuples,1,024', 'tuples, 1,024'),
        ('80 digit decimal', 'decimal values with 80 digits'),
        ('nulls,112 total', 'nulls, 112 total'),
        (';1,027/1,027', '; 1,027/1,027'),
        (';2 proved', '; 2 proved'), (';6 ciphertext', '; 6 ciphertext'),
        (';2 state', '; 2 state'),
        ('Owner success is>=3/4 at>=1,007/1,027 with',
         'Owner success requires at least 3/4 plants with at least 1,007/1,027 correct characters, with'),
        ('3,600 secondRcall', '3,600-second R call'),
        ('1,800 secondexact', '1,800-second exact'),
        ('14378 cells', '14,378 cells'),
        ('GiB)and', 'GiB) and'),
        ('relaxations,200', 'relaxations, 200'),
        ('domains;3', 'domains; 3'),
        ('body.2,520', 'body. 2,520'),
        ('clock;32.639482', 'clock; 32.639482'),
        ('bits;224', 'bits; 224'),
        (';K50 ', '; K50 '),
        (';Eligible', '; Eligible'), (';UNSAT', '; UNSAT'),
        ('pilots,12', 'pilots, 12'),
        ('49,4 plants', '49, 4 plants'),
        ('PASS;4/4', 'PASS; 4/4'),
    ):
        text = text.replace(old, new)
    return text


def main():
    clock('final_editorial_scope_check')
    paths = [ROOT/'notes/MARATHON107_20261108.md', ROOT/'notes/pending/step1211_IDEAS_ROWS.md']
    before = [pin(p) for p in paths]
    for p in paths:
        value = clean(p.read_text())
        if p.name == 'MARATHON107_20261108.md':
            anchor = 'FREEZE1211 is pushed before any new-model Eye decode.'
            addition = (
                'A freeze-index timestamp merge failed before either actual decoder launch. '
                'The correction changes only that metadata writer; '
                '[DECODER_CONTINUITY1211](../results/marathon107_1211_20261108/DECODER_CONTINUITY1211.json) '
                'checks that every other decoder, model, gate and input pin is unchanged. '
                'The failed attempt and original freezes remain preserved. Both corrected freeze records '
                'were pushed before their one-time actual calls. No output was regraded or rerun.\n\n'
            )
            if 'A freeze-index timestamp merge failed' not in value:
                assert anchor in value
                value = value.replace(anchor, addition + anchor)
        p.write_text(value)
    dump('EDITORIAL1211', dict(utc=utc(),before=before,after=[pin(p)for p in paths],
        scope='Prose spacing, table separation and explicit metadata-only freeze correction. No scientific model, raw result or frozen decoder changed.'))


if __name__ == '__main__':
    main()
