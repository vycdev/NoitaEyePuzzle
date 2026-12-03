"""Forward replay of W034 with a queue of physical glyph values."""

from collections import deque


def encode(text, keyword, chart):
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
    card_for_letter = dict(zip(letters, chart))
    deck = deque(chart)
    for letter in reversed(keyword):
        card = card_for_letter[letter]
        deck.remove(card)
        deck.appendleft(card)

    ciphertext = []
    for letter in text:
        pile_one = deck.popleft()
        pile_two = deck.popleft()
        pile_three = deck.popleft()
        pile_four = [deck.popleft() for _ in range(letters.index(letter) + 1)]
        ciphertext.append(deck[0])
        deck.extend(pile_four)
        deck.extend((pile_three, pile_two, pile_one))
    return ciphertext, list(deck)
