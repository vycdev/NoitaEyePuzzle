"""Reproduce the step 2088 public score and all ten frozen-menu settings."""
from heapq import nsmallest
from unittest.mock import patch

from kr2090_pool import OUT, WORK
import kf2088_run as history


def replay():
    history.environment(WORK/'tmp')
    frozen = history.read(history.OUT/'PROTOCOL.json')
    for key in ('menu', 'packed'):
        history.verify(frozen[key])
    ranks = history.PACKED.read_bytes()
    reference = history.read(history.OUT/'STAGE2.json')
    history.old.compile_library(history.SCORE, WORK/'score.dylib')
    bodies, eye_pin = history.old.historical.load_eyes()
    assert eye_pin == reference['eye_input']
    glyphs = history.old.observations(bodies)
    with patch.object(history, 'WORK', WORK):
        maxima, table = history.scan(glyphs, ranks, history.IDENTITY, history.awake()+90,
                                      table=True)
    assert maxima == [(132,)]
    indices = nsmallest(10, range(len(table)), key=lambda i: (-table[i], i))
    origins = [history.json.loads(row)['source'] for row in history.MENU.read_text().splitlines()]
    for setting, row in zip(indices, reference['top10'], strict=True):
        deck, advance = divmod(setting, history.ADVANCES)
        rank = ranks[deck*history.N:(deck+1)*history.N]
        assert (deck, advance+1, table[setting]) == (
            row['deck_index'], row['advance'], row['coverage'])
        assert list(rank) == row['rank'] and origins[deck] == row['source']
        assert history.old.reset(rank, advance+1) == row['reset']
    print('132/179, all ten settings and reset orders matched', flush=True)


if __name__ == '__main__':
    replay()
