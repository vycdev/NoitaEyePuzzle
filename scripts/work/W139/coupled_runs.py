"""Build physical witnesses for shared count matrices and shared run assignments."""

from dataclasses import dataclass
from hashlib import sha256
import json

from experiment import BANKS, CAPACITY, J_SITE, SITES, bank
from short_runs import max_run
from transport import A, B, Transports

UNSET = -1
ZERO_CARD_POSITIONS = [UNSET] * len(SITES)
BY_BANK = (*BANKS, (J_SITE,))
EXCHANGE = (*BANKS[1], *BANKS[0], J_SITE)
CENTRAL = {
    0: ((20, 20, 1), (21, 20, 0), (0, 1, 0)),
    1: ((21, 20, 0), (20, 20, 1), (0, 1, 0)),
}


class PinConflict(Exception):
    """Two required bank memberships or the bank capacities disagree."""


def pin(owners, card, bank_index):
    if owners[card] not in (UNSET, bank_index):
        raise PinConflict(("glyph", card, owners[card], bank_index))
    owners[card] = bank_index


def check_capacity(owners):
    for bank_index, limit in enumerate((CAPACITY, CAPACITY, 1)):
        demand = owners.count(bank_index)
        if demand > limit:
            raise PinConflict(("capacity", bank_index, demand, limit))


def pins_for_runs(glyphs, mask, incoming):
    runs = []
    left = 0
    for i, stop in enumerate((*mask, len(glyphs))):
        owners = ZERO_CARD_POSITIONS.copy()
        if left:
            pin(owners, glyphs[left - 1], 1)
        for offset, card in enumerate(glyphs[left:stop]):
            pin(owners, card, offset % 2)
        if i < len(mask):
            pin(owners, glyphs[stop], 2)
        if i + 1 < len(mask):
            preimage = glyphs[mask[i + 1]]
            pin(owners, preimage, incoming ^ ((stop - left) % 2))
        check_capacity(owners)
        runs.append(owners)
        left = stop + 1
    return runs


def merge_pins(runs):
    owners = ZERO_CARD_POSITIONS.copy()
    for partial in runs:
        for card, bank_index in enumerate(partial):
            if bank_index != UNSET:
                pin(owners, card, bank_index)
    check_capacity(owners)
    return owners


def independent_reset(bodies, masks, incoming):
    """Use literal parity sets and an explicit union/intersection test."""
    sets = [set(), set(), set()]
    for glyphs, mask in zip(bodies, masks):
        first = mask[0] if mask else len(glyphs)
        sets[0].update(glyphs[:first:2])
        sets[1].update(glyphs[1:first:2])
        if mask:
            sets[2].add(glyphs[first])
        if len(mask) > 1:
            sets[incoming ^ (first % 2)].add(glyphs[mask[1]])
    return (len(sets[0]) <= CAPACITY and len(sets[1]) <= CAPACITY and len(sets[2]) <= 1
            and not (sets[0] & sets[1] or sets[0] & sets[2] or sets[1] & sets[2]))


def complete_partition(owners):
    remaining = [len(sites) - owners.count(i) for i, sites in enumerate(BY_BANK)]
    fillers = iter(i for i, count in enumerate(remaining) for _ in range(count))
    return [next(fillers) if bank_index == UNSET else bank_index for bank_index in owners]


def deck_from_partition(owners):
    return [card for bank_index in range(3) for card, home in enumerate(owners) if home == bank_index]


def card_locations(deck):
    positions = ZERO_CARD_POSITIONS.copy()
    for site, card in enumerate(deck):
        positions[card] = site
    return positions


def reserve_j(before, after_pins, incoming):
    """Place an unspecified last-run J card in the required incoming bank."""
    if 2 not in after_pins:
        for site in BY_BANK[incoming]:
            card = before[site]
            if after_pins[card] == UNSET:
                after_pins[card] = 2
                break
        else:
            raise PinConflict(("terminal J", incoming))


def destination_partition(before, after_pins, matrix, incoming):
    owners = after_pins.copy()
    reserve_j(before, owners, incoming)
    remaining = [list(row) for row in matrix]
    for site, card in enumerate(before):
        dest = owners[card]
        if dest != UNSET:
            remaining[bank(site)][dest] -= 1
    if any(n < 0 for row in remaining for n in row):
        raise PinConflict(("transport capacity", remaining))
    fillers = [iter(i for i, n in enumerate(row) for _ in range(n)) for row in remaining]
    for site, card in enumerate(before):
        if owners[card] == UNSET:
            owners[card] = next(fillers[bank(site)])
    return owners


def push(deck, move):
    updated = ZERO_CARD_POSITIONS.copy()
    for card, site in zip(deck, move):
        updated[site] = card
    return updated


def move_to_partition(deck, owners):
    destination = [iter(sites) for sites in BY_BANK]
    return [next(destination[owners[card]]) for card in deck]


def tally(move):
    cells = [[0] * 3 for _ in range(3)]
    for site, target in enumerate(move):
        cells[bank(site)][bank(target)] += 1
    return tuple(map(tuple, cells))


@dataclass
class Witness:
    reset: list
    reads: list
    moves: list

    def replay(self, bodies, masks, matrix, require_stationary_separator=False):
        """Decode every glyph using card locations and pin every physical move."""
        moving_moves = set()
        ordinary_moves = set()
        verified = 0
        for glyphs, mask, read_sites, moves in zip(bodies, masks, self.reads, self.moves):
            positions = card_locations(self.reset)
            assert len(glyphs) == len(read_sites) == len(moves)
            assert [i for i, site in enumerate(read_sites) if site == J_SITE] == list(mask)
            for card, read_site, move in zip(glyphs, read_sites, moves):
                assert positions[card] == read_site
                assert sorted(move) == list(SITES)
                if read_site == J_SITE:
                    assert tally(move) == matrix
                    moving_moves.add(tuple(move))
                else:
                    assert read_site in BANKS[0]
                    assert move[J_SITE] == J_SITE
                    assert all(bank(move[site]) == 1 - bank(site) for site in SITES[:-1])
                    ordinary_moves.add(tuple(move))
                positions = [move[p] for p in positions]
                verified += 1
        if require_stationary_separator:
            assert len(moving_moves) <= 1
        return dict(physical_emissions=verified, distinct_separator_moves=len(moving_moves),
                    distinct_ordinary_moves=len(ordinary_moves))

    def fingerprint(self):
        return sha256(json.dumps([self.reset, self.reads, self.moves],
                                 separators=(",", ":")).encode()).hexdigest()


def build_shared_count(bodies, masks, incoming, run_pins, reset_pins):
    """Make each projected bank path physical while sharing the initial deck."""
    assert all(max_run(mask, len(body)) <= 38 for body, mask in zip(bodies, masks))
    reset = deck_from_partition(complete_partition(reset_pins))
    matrix = CENTRAL[incoming]
    reads, moves = [], []
    for glyphs, mask, pins in zip(bodies, masks, run_pins):
        read_sites, actions = [], []
        deck = reset
        separator = 0
        for i, glyph in enumerate(glyphs):
            site = deck.index(glyph)
            if separator < len(mask) and i == mask[separator]:
                assert site == J_SITE
                separator += 1
                projected = destination_partition(deck, pins[separator], matrix, incoming)
                move = move_to_partition(deck, projected)
            else:
                assert site in BANKS[0]
                move = EXCHANGE
            read_sites.append(site)
            actions.append(move)
            deck = push(deck, move)
        reads.append(read_sites)
        moves.append(actions)
    return Witness(reset, reads, moves)


def audit_constants():
    menu = Transports(CAPACITY)
    for incoming in (0, 1):
        a = 20 + incoming
        row = (A, B)[incoming]
        actual = [list(parts) for parts in CENTRAL[incoming]]
        index = menu.bit_for_matrix(actual)
        assert any(index == bit and table[0] == a for bit, table in zip(menu.indices[row], menu.tables[row]))
    # Relative first-run clocks can force opposite banks for the same
    # reset card, even when every body independently accepts the route.
    mixed = ([0, 1, 2, 4], [3, 0, 2, 4])
    masks = ((2,), (2,))
    for incoming in (0, 1):
        individual = [pins_for_runs(glyphs, mask, incoming)[0] for glyphs, mask in zip(mixed, masks)]
        assert not independent_reset(mixed, masks, incoming)
        try:
            merge_pins(individual)
        except PinConflict as conflict:
            assert conflict.args[0][:2] == ("glyph", 0)
        else:
            raise AssertionError("contradictory reset admitted")
