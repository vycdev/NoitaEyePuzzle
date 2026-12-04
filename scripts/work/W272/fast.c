/* Independent physical binding replay and two bounded one-body continuations. */
#include <assert.h>
#include <stdint.h>
#include <string.h>

enum { CARDS = 83, MAX_HOLD = 16, UNSAT = 0, SAT = 1, UNKNOWN = -1 };
typedef uint8_t byte;
typedef int8_t tag;

struct Action {
    int size, depth;
    int read[CARDS], plain[CARDS];
};

static struct Action action(const byte *setting, int size, int readers) {
    struct Action a = {.size = size, .depth = setting[2]};
    for (int i = 0; i < size; i++) {
        a.plain[i] = -1;
    }
    for (int p = 0; p < readers; p++) {
        int rank = (setting[0] * p + setting[1]) % size;
        a.read[p] = rank;
        a.plain[rank] = p;
    }
    return a;
}

static void physical_move(tag *deck, int rank, int depth, int size, tag card) {
    for (int i = rank; i + 1 < size; i++) {
        deck[i] = deck[i + 1];
    }
    for (int i = size - 1; i > depth; i--) {
        deck[i] = deck[i - 1];
    }
    deck[depth] = card;
}

static void slot_move(tag *deck, int rank, int depth, tag slot) {
    if (rank < depth) {
        memmove(deck + rank, deck + rank + 1, depth - rank);
    } else {
        memmove(deck + depth + 1, deck + depth, rank - depth);
    }
    deck[depth] = slot;
}

static void unnamed(tag *initial, int size) {
    for (int i = 0; i < size; i++) {
        initial[i] = (tag)(-i - 1);
    }
}

static int bind_physical(const byte *crib, const byte *wire, int width,
                         const struct Action *a, tag *initial, byte *named) {
    tag deck[CARDS];
    memcpy(deck, initial, a->size);
    for (int i = 0; i < width; i++) {
        int rank = a->read[crib[i]];
        tag card = deck[rank];
        byte glyph = wire[i];
        if (card < 0) {
            if (named[glyph]) {
                return 0;
            }
            initial[-card - 1] = (tag)glyph;
            named[glyph] = 1;
        } else if (card != glyph) {
            return 0;
        }
        physical_move(deck, rank, a->depth, a->size, (tag)glyph);
    }
    return 1;
}

static void complete_deck(const tag *initial, int size, byte *out) {
    byte used[CARDS] = {0};
    for (int i = 0; i < size; i++) {
        if (initial[i] >= 0) {
            assert(!used[(int)initial[i]]);
            used[(int)initial[i]] = 1;
        }
    }
    int free_glyph = 0;
    for (int i = 0; i < size; i++) {
        if (initial[i] >= 0) {
            out[i] = (byte)initial[i];
        } else {
            while (used[free_glyph]) {
                free_glyph++;
            }
            assert(free_glyph < size);
            out[i] = (byte)free_glyph++;
        }
    }
}

static int replay(const byte *crib, const byte *wire, int width, const struct Action *a, const byte *initial) {
    tag deck[CARDS];
    memcpy(deck, initial, a->size);
    for (int i = 0; i < width; i++) {
        int rank = a->read[crib[i]];
        tag glyph = deck[rank];
        if (glyph != wire[i]) {
            return 0;
        }
        slot_move(deck, rank, a->depth, glyph);
    }
    return 1;
}

static int replay_binding(const byte *crib, const byte *wire, int width, int panels, const struct Action *a) {
    byte named[CARDS] = {0}, checked[CARDS];
    tag initial[CARDS];
    unnamed(initial, a->size);
    for (int p = 0; p < panels; p++) {
        if (!bind_physical(crib + p * width, wire + p * width, width, a, initial, named)) {
            return 0;
        }
    }
    complete_deck(initial, a->size, checked);
    for (int p = 0; p < panels; p++) {
        if (!replay(crib + p * width, wire + p * width, width, a, checked)) {
            return 0;
        }
    }
    return 1;
}

int audit_bindings(const byte *bank, const byte *wire, const byte *settings, const int *pairs,
                   int count, int size, int readers, int panels, int width, int separate) {
    for (int i = 0; i < count; i++) {
        const byte *crib = bank + pairs[2 * i] * panels * width;
        struct Action a = action(settings + 3 * pairs[2 * i + 1], size, readers);
        if (separate) {
            for (int p = 0; p < panels; p++) {
                if (!replay_binding(crib + p * width, wire + p * width, width, 1, &a)) {
                    return i;
                }
            }
        } else if (!replay_binding(crib, wire, width, panels, &a)) {
            return i;
        }
    }
    return count;
}

struct Query {
    struct Action a;
    const byte *held;
    int length, banned_cell, banned_p, cap, nodes;
    tag initial[CARDS], slot_for[CARDS];
    byte row[MAX_HOLD];
};

static int valid(const struct Query *q, int cell, int rank) {
    int p = q->a.plain[rank];
    return p >= 0 && (cell != q->banned_cell || p != q->banned_p);
}

static int slot_search(struct Query *q, tag *deck, int start) {
    if (++q->nodes > q->cap) {
        return UNKNOWN;
    }
    for (int cell = start; cell < q->length; cell++) {
        byte glyph = q->held[cell];
        tag known = q->slot_for[glyph];
        if (known >= 0) {
            int rank = 0;
            while (deck[rank] != known) {
                rank++;
            }
            if (!valid(q, cell, rank)) {
                return UNSAT;
            }
            q->row[cell] = (byte)q->a.plain[rank];
            slot_move(deck, rank, q->a.depth, known);
            continue;
        }
        tag eligible[CARDS];
        memset(eligible, -1, q->a.size);
        for (int rank = 0; rank < q->a.size; rank++) {
            tag slot = deck[rank];
            if (q->initial[(int)slot] < 0 && valid(q, cell, rank)) {
                eligible[(int)slot] = (tag)rank;
            }
        }
        for (int slot = 0; slot < q->a.size; slot++) {
            int rank = eligible[slot];
            if (rank < 0) {
                continue;
            }
            tag next[CARDS];
            memcpy(next, deck, q->a.size);
            slot_move(next, rank, q->a.depth, (tag)slot);
            q->row[cell] = (byte)q->a.plain[rank];
            q->initial[slot] = (tag)glyph;
            q->slot_for[glyph] = (tag)slot;
            int status = slot_search(q, next, cell + 1);
            if (status != UNSAT) {
                return status;
            }
            q->initial[slot] = (tag)(-slot - 1);
            q->slot_for[glyph] = -1;
        }
        return UNSAT;
    }
    return SAT;
}

static int physical_search(struct Query *q, tag *deck, int start) {
    if (++q->nodes > q->cap) {
        return UNKNOWN;
    }
    for (int cell = start; cell < q->length; cell++) {
        tag glyph = (tag)q->held[cell];
        int rank = 0;
        while (rank < q->a.size && deck[rank] != glyph) {
            rank++;
        }
        if (rank < q->a.size) {
            if (!valid(q, cell, rank)) {
                return UNSAT;
            }
            q->row[cell] = (byte)q->a.plain[rank];
            physical_move(deck, rank, q->a.depth, q->a.size, glyph);
            continue;
        }
        for (rank = q->a.size - 1; rank >= 0; rank--) {
            tag card = deck[rank];
            if (card >= 0 || !valid(q, cell, rank)) {
                continue;
            }
            tag next[CARDS];
            memcpy(next, deck, q->a.size);
            physical_move(next, rank, q->a.depth, q->a.size, glyph);
            q->row[cell] = (byte)q->a.plain[rank];
            q->initial[-card - 1] = glyph;
            int status = physical_search(q, next, cell + 1);
            if (status != UNSAT) {
                return status;
            }
            q->initial[-card - 1] = card;
        }
        return UNSAT;
    }
    return SAT;
}

int continue_one(const byte *crib, const byte *wire, const byte *following, const byte *setting,
                 byte *deck_out, byte *row_out, int *nodes, int size, int readers,
                 int width, int length, int banned_cell, int banned_p, int cap, int route) {
    assert(size <= CARDS && length <= MAX_HOLD);
    struct Query q = {.a = action(setting, size, readers), .held = following, .length = length,
                      .banned_cell = banned_cell, .banned_p = banned_p, .cap = cap};
    memset(q.slot_for, -1, sizeof q.slot_for);
    unnamed(q.initial, size);
    tag deck[CARDS];
    int status;
    if (route == 0) {
        for (int slot = 0; slot < size; slot++) {
            deck[slot] = (tag)slot;
        }
        for (int cell = 0; cell < width; cell++) {
            int rank = q.a.read[crib[cell]];
            tag slot = deck[rank], glyph = (tag)wire[cell];
            int bound = q.initial[(int)slot];
            int known_slot = q.slot_for[(int)glyph];
            assert((bound < 0 && known_slot < 0) || (bound == glyph && known_slot == slot));
            q.slot_for[(int)glyph] = slot;
            q.initial[(int)slot] = glyph;
            slot_move(deck, rank, q.a.depth, slot);
        }
        status = slot_search(&q, deck, 0);
    } else {
        byte named[CARDS] = {0};
        int bound = bind_physical(crib, wire, width, &q.a, q.initial, named);
        assert(bound);
        memcpy(deck, q.initial, size);
        for (int cell = 0; cell < width; cell++) {
            int rank = q.a.read[crib[cell]];
            assert(deck[rank] == wire[cell]);
            physical_move(deck, rank, q.a.depth, size, deck[rank]);
        }
        status = physical_search(&q, deck, 0);
    }
    *nodes = q.nodes;
    if (status == SAT) {
        complete_deck(q.initial, size, deck_out);
        memcpy(row_out, q.row, length);
    }
    return status;
}
