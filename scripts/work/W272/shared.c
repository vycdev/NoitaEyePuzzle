/* Exact shared-reset continuation over independently traced slot and card states. */
#include <assert.h>
#include <stdint.h>
#include <string.h>

enum { CARDS = 83, PANELS = 9, HOLD = 16, SAT = 1, UNSAT = 0, UNKNOWN = -1 };
typedef uint8_t byte;
typedef int8_t tag;
typedef __uint128_t mask;

struct State {
    tag decks[PANELS][CARDS];
    int next[PANELS];
};

struct Query {
    int size, panels, held, depth, readers, route, cap, work;
    int reads[CARDS], plain[CARDS], hint[CARDS];
    int banned_panel, banned_cell, banned_p;
    const byte *wire;
    tag initial[CARDS], slot_for[CARDS];
    mask used;
    byte text[PANELS][HOLD];
};

static void transport(tag *deck, int rank, int depth, tag card) {
    if (rank < depth) {
        memmove(deck + rank, deck + rank + 1, depth - rank);
    } else {
        memmove(deck + depth + 1, deck + depth, rank - depth);
    }
    deck[depth] = card;
}

static void literal(tag *deck, int rank, int depth, int size, tag card) {
    for (int i = rank; i + 1 < size; i++) {
        deck[i] = deck[i + 1];
    }
    for (int i = size - 1; i > depth; i--) {
        deck[i] = deck[i - 1];
    }
    deck[depth] = card;
}

static void prepare_slots(struct Query *q, struct State *state, const byte *known, const byte *wire, int width) {
    for (int panel = 0; panel < q->panels; panel++) {
        tag *deck = state->decks[panel];
        for (int i = 0; i < q->size; i++) {
            deck[i] = (tag)i;
        }
        for (int cell = 0; cell < width; cell++, known++, wire++) {
            int rank = q->reads[*known];
            tag slot = deck[rank], glyph = (tag)*wire;
            assert((q->slot_for[(int)glyph] < 0 && q->initial[(int)slot] < 0) ||
                   (q->slot_for[(int)glyph] == slot && q->initial[(int)slot] == glyph));
            q->slot_for[(int)glyph] = slot;
            q->initial[(int)slot] = glyph;
            q->used |= (mask)1 << slot;
            transport(deck, rank, q->depth, slot);
        }
    }
}

static void prepare_cards(struct Query *q, struct State *state, const byte *known, const byte *wire, int width) {
    byte named[CARDS] = {0};
    for (int panel = 0; panel < q->panels; panel++) {
        tag deck[CARDS];
        memcpy(deck, q->initial, q->size);
        for (int cell = 0; cell < width; cell++) {
            int at = panel * width + cell;
            int rank = q->reads[known[at]];
            tag card = deck[rank], glyph = (tag)wire[at];
            if (card < 0) {
                assert(!named[(int)glyph]);
                named[(int)glyph] = 1;
                q->initial[-card - 1] = glyph;
            } else {
                assert(card == glyph);
            }
            literal(deck, rank, q->depth, q->size, glyph);
        }
    }
    for (int panel = 0; panel < q->panels; panel++) {
        tag *deck = state->decks[panel];
        memcpy(deck, q->initial, q->size);
        for (int cell = 0; cell < width; cell++) {
            int at = panel * width + cell;
            int rank = q->reads[known[at]];
            assert(deck[rank] == wire[at]);
            literal(deck, rank, q->depth, q->size, deck[rank]);
        }
    }
}

static int onebit(mask domain) {
    uint64_t lower = (uint64_t)domain;
    return lower ? __builtin_ctzll(lower) : 64 + __builtin_ctzll((uint64_t)(domain >> 64));
}

static int countbits(mask domain) {
    return __builtin_popcountll((uint64_t)domain) + __builtin_popcountll((uint64_t)(domain >> 64));
}

static int augment(const mask *options, int glyph, int *owners, mask *used) {
    mask available = options[glyph] & ~*used;
    while (available) {
        int slot = onebit(available);
        mask bit = (mask)1 << slot;
        *used |= bit;
        if (owners[slot] < 0 || augment(options, owners[slot], owners, used)) {
            owners[slot] = glyph;
            return 1;
        }
        available &= ~*used;
    }
    return 0;
}

static int match_heads(const mask *options, const int *glyphs, int heads) {
    int owners[CARDS];
    for (int i = 0; i < CARDS; i++) {
        owners[i] = -1;
    }
    for (int i = 0; i < heads; i++) {
        mask used = 0;
        if (!augment(options, glyphs[i], owners, &used)) {
            return 0;
        }
    }
    return 1;
}

static int is_valid(const struct Query *q, int panel, int cell, int p) {
    return p >= 0 && (panel != q->banned_panel || cell != q->banned_cell || p != q->banned_p);
}

static int next_known(const struct Query *q, const tag *deck, tag glyph) {
    tag sought = q->route == 0 ? q->slot_for[(int)glyph] : glyph;
    if (sought < 0) {
        return -1;
    }
    for (int rank = 0; rank < q->size; rank++) {
        if (deck[rank] == sought) {
            return rank;
        }
    }
    return -1;
}

static mask next_options(const struct Query *q, const tag *deck, int panel, int cell) {
    mask options = 0;
    for (int p = 0; p < q->readers; p++) {
        if (!is_valid(q, panel, cell, p)) {
            continue;
        }
        tag card = deck[q->reads[p]];
        if (q->route == 0) {
            options |= (mask)1 << card;
        } else if (card < 0) {
            options |= (mask)1 << (-card - 1);
        }
    }
    return q->route == 0 ? options & ~q->used : options;
}

static int search(struct Query *q, struct State *state) {
    if (++q->work > q->cap) {
        return UNKNOWN;
    }
    mask options[CARDS] = {0};
    int glyphs[PANELS], head_count = 0, target_glyph = -1;
    for (int i = 0; i < q->panels; i++) {
        int panel = q->route == 0 ? i : q->panels - 1 - i;
        tag *deck = state->decks[panel];
        int cell = state->next[panel];
        for (; cell < q->held; cell++) {
            tag glyph = (tag)q->wire[panel * q->held + cell];
            int rank = next_known(q, deck, glyph);
            if (rank < 0) {
                mask choices = next_options(q, deck, panel, cell);
                if (options[(int)glyph]) {
                    choices &= options[(int)glyph];
                } else {
                    glyphs[head_count++] = glyph;
                }
                if (!choices) {
                    return UNSAT;
                }
                options[(int)glyph] = choices;
                if (panel == q->banned_panel && cell <= q->banned_cell) {
                    target_glyph = glyph;
                }
                break;
            }
            int p = q->plain[rank];
            if (!is_valid(q, panel, cell, p)) {
                return UNSAT;
            }
            q->text[panel][cell] = (byte)p;
            if (q->route == 0) {
                transport(deck, rank, q->depth, deck[rank]);
            } else {
                literal(deck, rank, q->depth, q->size, glyph);
            }
        }
        state->next[panel] = cell;
    }
    if (!head_count) {
        return SAT;
    }
    int glyph = -1, lowest = CARDS + 1;
    for (int i = 0; i < head_count; i++) {
        int g = glyphs[i], n = countbits(options[g]);
        if (n < lowest || (n == lowest && g == target_glyph)) {
            glyph = g;
            lowest = n;
        }
    }
    if (lowest < head_count && !match_heads(options, glyphs, head_count)) {
        return UNSAT;
    }
    mask pending = options[glyph];
    int preferred = q->hint[glyph];
    while (pending) {
        int slot;
        if (preferred >= 0 && (pending & ((mask)1 << preferred))) {
            slot = preferred;
        } else if (q->route == 0) {
            slot = onebit(pending);
        } else {
            uint64_t upper = (uint64_t)(pending >> 64);
            slot = upper ? 127 - __builtin_clzll(upper) : 63 - __builtin_clzll((uint64_t)pending);
        }
        mask bit = (mask)1 << slot;
        pending &= ~bit;
        struct State child = *state;
        q->initial[slot] = (tag)glyph;
        if (q->route == 0) {
            q->slot_for[glyph] = (tag)slot;
            q->used |= bit;
        } else {
            tag replaced = (tag)(-slot - 1);
            for (int panel = 0; panel < q->panels; panel++) {
                int rank = 0;
                while (child.decks[panel][rank] != replaced) {
                    rank++;
                }
                child.decks[panel][rank] = (tag)glyph;
            }
        }
        int status = search(q, &child);
        if (status != UNSAT) {
            return status;
        }
        q->initial[slot] = (tag)(-slot - 1);
        if (q->route == 0) {
            q->slot_for[glyph] = -1;
            q->used &= ~bit;
        }
    }
    return UNSAT;
}

static void physical_key(const struct Query *q, byte *key) {
    byte used[CARDS] = {0};
    for (int i = 0; i < q->size; i++) {
        if (q->initial[i] >= 0) {
            assert(!used[(int)q->initial[i]]);
            used[(int)q->initial[i]] = 1;
        }
    }
    int free_glyph = 0;
    for (int i = 0; i < q->size; i++) {
        if (q->initial[i] >= 0) {
            key[i] = (byte)q->initial[i];
        } else {
            while (used[free_glyph]) {
                free_glyph++;
            }
            assert(free_glyph < q->size);
            key[i] = (byte)free_glyph++;
        }
    }
}

int continue_shared(const byte *crib, const byte *wire, const byte *following, const byte *setting,
                    const byte *hint, byte *deck, byte *text, int *nodes, int size, int readers,
                    int panels, int width, int held, int banned_panel, int banned_cell, int banned_p,
                    int cap, int route) {
    assert(size <= CARDS && panels <= PANELS && held <= HOLD);
    struct Query q = {.size = size, .panels = panels, .held = held, .depth = setting[2], .readers = readers,
                      .route = route, .cap = cap, .wire = following, .banned_panel = banned_panel,
                      .banned_cell = banned_cell, .banned_p = banned_p};
    for (int i = 0; i < size; i++) {
        q.plain[i] = -1;
        q.hint[i] = -1;
        q.slot_for[i] = -1;
        q.initial[i] = (tag)(-i - 1);
    }
    if (hint) {
        for (int i = 0; i < size; i++) {
            assert(hint[i] < size);
            q.hint[hint[i]] = i;
        }
    }
    for (int p = 0; p < readers; p++) {
        int rank = (setting[0] * p + setting[1]) % size;
        q.reads[p] = rank;
        q.plain[rank] = p;
    }
    struct State state = {0};
    if (route == 0) {
        prepare_slots(&q, &state, crib, wire, width);
    } else {
        prepare_cards(&q, &state, crib, wire, width);
    }
    int result = search(&q, &state);
    *nodes = q.work;
    if (result == SAT) {
        physical_key(&q, deck);
        for (int panel = 0; panel < panels; panel++) {
            memcpy(text + panel * held, q.text[panel], held);
        }
    }
    return result;
}
