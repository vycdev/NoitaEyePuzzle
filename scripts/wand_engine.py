"""Headless port of the ordered draw/hand/discard subset of Noita gun.lua.

The game's spell effects and C++ scheduler are deliberately outside this model.
A cast uses the explicit Lua API sequence documented in WAND_DECK_IDEA_20261023.
The RNG dependency is a public source-derived port, not live-game validation.
"""
from __future__ import annotations
from dataclasses import dataclass
from copy import deepcopy
from noita_native_rng import NativeRng

@dataclass
class Card:
    id: str
    index: int
    type: int = 0
    mana: float = 0
    uses: int = -1
    identified: bool = True
    draws: int = 0
    custom_uses: bool = False
    permanent: bool = False

class Wand:
    def __init__(self, cards, *, shuffle=False, world_seed=1, frame=0,
                 version='october2020', reduce_uses=True):
        self.cards = deepcopy(list(cards))
        self.deck = list(self.cards)
        self.hand, self.discard = [], []
        self.shuffle, self.world_seed, self.frame = shuffle, world_seed, frame
        self.version, self.reduce_uses = version, reduce_uses
        self.first = True
        self.reloading = self.start_reload = self.got_projectiles = False
        self.playing_permanent = self.dont_draw = self.force_stop = False
        self.draw_attempts = 0
        self.mana = 0
        self.events, self.rng_log = [], []

    def order(self):
        if not self.shuffle:
            self.deck.sort(key=lambda a: a.index)
            return
        rng = NativeRng(self.world_seed, self.frame, self.frame)
        old, self.deck = self.deck, []
        for n in range(len(old), 0, -1):
            chosen = rng.draw(1, n)
            self.rng_log.append([self.frame, n, chosen])
            self.deck.append(old.pop(chosen-1))

    def refill(self):
        self.deck.extend(self.discard)
        self.discard = []

    def play(self, card):
        self.events.append([card.index, card.id])
        self.hand.append(card)
        if card.draws:
            self.draw(card.draws, True)
        if card.type in (0, 1, 4):
            self.got_projectiles = True

    def draw_one(self, instant):
        self.draw_attempts += 1
        if not self.deck:
            allowed = instant and not (self.version=='installed' and self.force_stop)
            if allowed:
                self.refill()
                self.order()
                self.start_reload = True
            else:
                self.reloading = True
                return True
        if self.deck:
            a = self.deck.pop(0)
            cost = 10 if a.mana is None else a.mana
            if cost > self.mana or a.uses == 0:
                self.discard.append(a)
                return False
            self.mana -= cost
            self.play(a)
        return True

    def draw(self, count, instant=False):
        if self.version=='installed' and self.dont_draw:
            return
        if self.playing_permanent and count==1:
            return
        for _ in range(count):
            if self.draw_one(instant) is False:
                while self.deck:
                    if self.draw_one(instant):
                        break
            if self.reloading:
                return

    def finish(self):
        for a in self.hand:
            if self.got_projectiles or a.type in (5, 6):
                if a.uses > 0 and not a.custom_uses and a.identified and self.reduce_uses:
                    a.uses -= 1
                a.identified = True
            if (a.uses != 0 or a.custom_uses) and not a.permanent:
                self.discard.append(a)
        self.hand = []
        if not self.reloading and (not self.deck or self.start_reload):
            self.refill()
            self.order()
            self.start_reload = False

    def start(self, mana, frame):
        self.frame, self.mana = frame, mana
        if self.version=='installed':
            self.dont_draw = self.force_stop = False
        if self.first:
            self.order()
            self.first = False
        self.got_projectiles = False

    def cast(self, count=1, *, mana=1000000, frame=None,
             can_reload_at_end=False):
        """_start_shot; _draw_actions_for_shot(flag); external _handle_reload.

        Every differential control compares these same explicit API calls with
        unmodified gun.lua. This does not establish the native scheduler order.
        """
        self.start(mana, self.frame if frame is None else frame)
        self.draw(count, False)
        if can_reload_at_end:
            self.finish()
        # gun.lua clears reloading at the end of _draw_actions_for_shot.
        self.reloading = False
        self.finish()

    def sample_last(self, count, *, mana=1000000, frame=None):
        """The declared W5 draw_shot(create_shot(count),true) API reading."""
        self.start(mana, self.frame if frame is None else frame)
        before = len(self.events)
        self.draw(count, True)
        self.reloading = False
        self.finish()
        return self.events[-1][0] if len(self.events)>before else None

    def snapshot(self):
        return dict(deck=[a.index for a in self.deck],hand=[a.index for a in self.hand],
                    discard=[a.index for a in self.discard],
                    uses=[a.uses for a in self.cards],
                    identified=[a.identified for a in self.cards],
                    mana=self.mana,reloading=self.reloading,start_reload=self.start_reload,
                    draw_attempts=self.draw_attempts,events=self.events,rng=self.rng_log)
