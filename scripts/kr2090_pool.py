"""Prepare the pinned declaration recipes and describe streamed reset orders."""
from collections import Counter
from functools import cache
import json

import kf2088_menu as recipe
import kf2088_run as history

ROOT = history.ROOT
OUT = ROOT/'results/keydeckrest_2090_20261129'
WORK = OUT/'generated'
INPUT = WORK/'recipes'


@cache
def word_lists():
    archive = history.read(recipe.ARCHIVE/'MENU_FREEZE.json')
    return recipe.word_sources(archive['inputs']['restored'])


def prepare(limit):
    archived_build = history.read(history.OUT/'MENU_BUILD.json')
    for spec in archived_build['source_pins']:
        history.verify(spec)
    words, frequent = word_lists()
    INPUT.mkdir(parents=True, exist_ok=True)
    origins = {}
    unsupported = Counter()
    art, numeric_replay = recipe.art_rows()
    _, archived = recipe.old_menu.open_menu()
    for row in archived:
        if row['source'][0] == 'environmental-numeric':
            assert numeric_replay[json.dumps(row['source'])] == bytes.fromhex(row['rank'])
    with (INPUT/'fixed.bin').open('wb') as stream:
        for i, row in enumerate(archived):
            stream.write(recipe.RECORD.pack(i, bytes.fromhex(row['rank'])))
        for i, (origin, deck) in enumerate(recipe.fixed_shuffle_rows()):
            order = recipe.STRIDE+i
            origins[order] = origin
            stream.write(recipe.RECORD.pack(order, history.old.rank_map(deck)))
        for i, origin in enumerate(recipe.developer_rows()):
            order = 2*recipe.STRIDE+i
            deck = recipe.old_menu.recast(origin[-1], origin[-2])
            if deck is None:
                unsupported[origin[0]] += 1
                continue
            origins[order] = origin
            stream.write(recipe.RECORD.pack(order, history.old.rank_map(deck)))
        for i, (frequency, origin, values) in enumerate(art):
            order = 3*recipe.STRIDE+i
            deck = (recipe.old_menu.deck_from_values(values, origin[-1]) if values is not None else
                    recipe.old_menu.recast(origin[-1], origin[-2]))
            if deck is None:
                unsupported[origin[0]] += 1
                continue
            origins[order] = [*origin, {'recorded_view_frequency': frequency}]
            stream.write(recipe.RECORD.pack(order, history.old.rank_map(deck)))
    assert dict(unsupported) == archived_build['unsupported_fixed_recipes']
    for group, entries in words.items():
        recipe.write_words(INPUT/f'words-{group}.tsv', (row[1] for row in entries))
    for i, entries in enumerate(frequent):
        recipe.write_words(INPUT/f'pair-{i}.tsv', entries)
    history.write(INPUT/'origins.json', origins)
    history.tick(limit)
    return [history.pin(INPUT/name) for name in (
        'fixed.bin', 'origins.json', 'words-4.tsv', 'words-5.tsv', 'words-7.tsv',
        'pair-0.tsv', 'pair-1.tsv')]


def pair_indices(index):
    ordinal, lang = divmod(index, 2)
    low, high = 0, 9999
    def preceding(total):
        if total <= 5000:
            return total*(total+1)//2
        remaining = 9999-total
        return 25_000_000-remaining*(remaining+1)//2
    while high-low > 1:
        mid = (high+low)//2
        if preceding(mid) <= ordinal:
            low = mid
        else:
            high = mid
    a = max(0, low-4999) + ordinal-preceding(low)
    return lang, a, low-a


def describe(order, origins, words, frequent):
    group, index = divmod(order, recipe.STRIDE)
    if group <= 3:
        return origins[str(order)]
    if group == 6:
        lang, a, b = pair_indices(index)
        return [recipe.GROUPS[5], ('en', 'fi')[lang], [a, b], 'numericmix',
                frequent[lang][a]+frequent[lang][b]]
    word_index, mode = divmod(index, recipe.WORD_STRIDE)
    lang, word, frequency = words[group][word_index]
    return [recipe.GROUPS[group-1], lang, recipe.MODES[mode], word, frequency]


if __name__ == '__main__':
    history.environment(WORK/'tmp')
    start = history.read(OUT/'START.json')
    limit = start['awake']+start['stage0_seconds']
    history.tick(limit)
    pins = prepare(limit)
    history.write(WORK/'INPUT_PINS.json', dict(pins=pins, cpu_seconds=history.cpu()))
