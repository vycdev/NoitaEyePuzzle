/* Exact one-panel continuation after collapsing unread ranks on each side. */
#include "../W272/shared.c"

enum { LEFT = 0, RIGHT = 1 };

struct Abstract {
    tag outside[2][CARDS], pivot;
    int exposed[2], unread[2];
};

struct SideQuery {
    struct Query core;
    const byte *wire, *reference;
    int length, last_target;
    byte row[HOLD], ranks[HOLD];
};

static int new_difference(const struct SideQuery *query, int cell, int letter) {
    return query->reference && query->reference[cell] != UINT8_MAX && query->reference[cell] != letter;
}

/* Either readable representative has the same future side state. If one
 * differs at this target, that representative covers both possibilities. */
static int first_rank(const struct SideQuery *query, int begin, int end, int cell) {
    int fallback = -1;
    for (int rank = begin; rank < end; rank++) {
        int letter = query->core.plain[rank];
        if (letter < 0) {
            continue;
        }
        if (new_difference(query, cell, letter)) {
            return rank;
        }
        if (fallback < 0) {
            fallback = rank;
        }
    }
    return fallback;
}

static void expose(struct Abstract *state, int side, int read, tag glyph) {
    tag *outside = state->outside[side];
    if (read < 0) {
        read = state->exposed[side]++;
        state->unread[side]--;
    }
    memmove(outside + 1, outside, read);
    outside[0] = state->pivot;
    state->pivot = glyph;
}

static int abstract_query(struct SideQuery *query, struct Abstract *state, int start, int different) {
    struct Query *q = &query->core;
    if (++q->work > q->cap) {
        return UNKNOWN;
    }
    for (int cell = start; cell < query->length; cell++) {
        if (!different && cell > query->last_target) {
            return UNSAT;
        }
        tag glyph = (tag)query->wire[cell];
        if (glyph == state->pivot) {
            return UNSAT;
        }
        int side = LEFT, index = -1;
        for (int s = LEFT; s <= RIGHT; s++) {
            tag *found = memchr(state->outside[s], (byte)glyph, state->exposed[s]);
            if (found) {
                side = s;
                index = (int)(found - state->outside[s]);
                break;
            }
        }
        if (index >= 0) {
            int rank = q->depth + (side == LEFT ? -1 - index : 1 + index);
            int letter = q->plain[rank];
            if (letter < 0) {
                return UNSAT;
            }
            query->ranks[cell] = (byte)rank;
            query->row[cell] = (byte)letter;
            different |= new_difference(query, cell, letter);
            expose(state, side, index, glyph);
            continue;
        }
        for (int s = LEFT; s <= RIGHT; s++) {
            int begin = s == LEFT ? 0 : q->size - state->unread[RIGHT];
            int end = s == LEFT ? state->unread[LEFT] : q->size;
            int rank = first_rank(query, begin, end, cell);
            if (rank < 0) {
                continue;
            }
            struct Abstract child = *state;
            int letter = q->plain[rank];
            query->ranks[cell] = (byte)rank;
            query->row[cell] = (byte)letter;
            expose(&child, s, -1, glyph);
            int status = abstract_query(query, &child, cell + 1, different || new_difference(query, cell, letter));
            if (status != UNSAT) {
                return status;
            }
        }
        return UNSAT;
    }
    return different ? SAT : UNSAT;
}

static int physical_query(struct SideQuery *query, tag *deck, int start, int different) {
    struct Query *q = &query->core;
    if (++q->work > q->cap) {
        return UNKNOWN;
    }
    for (int cell = start; cell < query->length; cell++) {
        if (!different && cell > query->last_target) {
            return UNSAT;
        }
        tag glyph = (tag)query->wire[cell];
        const tag *card = memchr(deck, (byte)glyph, q->size);
        if (card) {
            int rank = (int)(card - deck), letter = q->plain[rank];
            if (letter < 0) {
                return UNSAT;
            }
            query->row[cell] = (byte)letter;
            different |= new_difference(query, cell, letter);
            literal(deck, rank, q->depth, q->size, glyph);
            continue;
        }
        for (int side = RIGHT; side >= LEFT; side--) {
            int begin = 0, end = q->size;
            if (side == RIGHT) {
                begin = q->depth + 1;
                while (begin < end && deck[begin] >= 0) {
                    begin++;
                }
            } else {
                end = q->depth - 1;
                while (end >= begin && deck[end] >= 0) {
                    end--;
                }
                end++;
            }
            int rank = first_rank(query, begin, end, cell);
            if (rank < 0) {
                continue;
            }
            int slot = -deck[rank] - 1, letter = q->plain[rank];
            assert(slot >= 0 && q->initial[slot] < 0);
            tag child[CARDS];
            memcpy(child, deck, q->size);
            q->initial[slot] = glyph;
            query->row[cell] = (byte)letter;
            literal(child, rank, q->depth, q->size, glyph);
            int status = physical_query(query, child, cell + 1, different || new_difference(query, cell, letter));
            if (status != UNSAT) {
                return status;
            }
            q->initial[slot] = (tag)(-slot - 1);
        }
        return UNSAT;
    }
    return different ? SAT : UNSAT;
}

static int abstract_from_prefix(struct SideQuery *query, tag *tape) {
    struct Query *q = &query->core;
    struct Abstract state = {.pivot = q->initial[(int)tape[q->depth]]};
    assert(state.pivot >= 0);
    for (int side = LEFT; side <= RIGHT; side++) {
        int step = side == LEFT ? -1 : 1;
        for (int rank = q->depth + step; rank >= 0 && rank < q->size; rank += step) {
            tag glyph = q->initial[(int)tape[rank]];
            if (glyph < 0) {
                state.unread[side]++;
            } else {
                assert(!state.unread[side]);
                state.outside[side][state.exposed[side]++] = glyph;
            }
        }
    }
    int status = abstract_query(query, &state, 0, query->reference == NULL);
    if (status == SAT) {
        /* Turn the proved abstract rank path into a full legal initial deck. */
        for (int cell = 0; cell < query->length; cell++) {
            int rank = query->ranks[cell];
            tag slot = tape[rank], glyph = (tag)query->wire[cell];
            assert(q->initial[(int)slot] < 0 || q->initial[(int)slot] == glyph);
            q->initial[(int)slot] = glyph;
            transport(tape, rank, q->depth, slot);
        }
    }
    return status;
}

int continue_sides(const byte *crib, const byte *wire, const byte *following, const byte *setting,
                   const byte *reference, byte *key, byte *text, int *nodes,
                   int size, int readers, int width, int length, int cap, int route) {
    assert(width > 0 && size <= CARDS && length <= HOLD);
    struct SideQuery query = {
        .core = {.size = size, .panels = 1, .depth = setting[2], .readers = readers, .cap = cap, .route = route},
        .wire = following, .reference = reference, .length = length, .last_target = -1,
    };
    struct Query *q = &query.core;
    for (int i = 0; i < size; i++) {
        q->plain[i] = -1;
        q->slot_for[i] = -1;
        q->initial[i] = (tag)(-i - 1);
    }
    for (int p = 0; p < readers; p++) {
        int rank = (setting[0] * p + setting[1]) % size;
        q->reads[p] = rank;
        q->plain[rank] = p;
    }
    if (reference) {
        for (int i = length - 1; i >= 0; i--) {
            if (reference[i] != UINT8_MAX) {
                query.last_target = i;
                break;
            }
        }
    }
    struct State state = {0};
    int result;
    if (route == 0) {
        prepare_slots(q, &state, crib, wire, width);
        result = abstract_from_prefix(&query, state.decks[0]);
    } else {
        prepare_cards(q, &state, crib, wire, width);
        result = physical_query(&query, state.decks[0], 0, reference == NULL);
    }
    *nodes = q->work;
    if (result == SAT) {
        physical_key(q, key);
        memcpy(text, query.row, length);
    }
    return result;
}
