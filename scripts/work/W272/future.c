/* Extend the frozen common-reset solver with necessary future rank domains. */
#include "shared.c"

struct Future {
    struct Query query;
    mask palette;
    mask outer[CARDS];
};

static mask rank_interval(int left, int right, int size) {
    if (left < 0) {
        left = 0;
    }
    if (right >= size) {
        right = size - 1;
    }
    if (left > right) {
        return 0;
    }
    return (((mask)1 << (right + 1)) - 1) ^ (((mask)1 << left) - 1);
}

static mask reachable(const struct Future *f, int rank, mask before, int unknown,
                      mask free_ranks, int candidate_is_free) {
    const struct Query *q = &f->query;
    int total = countbits(before) + unknown;
    if (rank == q->depth) {
        return rank_interval(rank - total, rank + total, q->size);
    }
    int min_shift = 0;
    int max_shift = total;
    if (q->route == 0) {
        mask outer = f->outer[rank];
        int fixed_shift = countbits(before & outer);
        int free_outer = countbits(free_ranks & outer);
        int free_elsewhere = countbits(free_ranks) - free_outer - candidate_is_free;
        min_shift = fixed_shift + (unknown > free_elsewhere ? unknown - free_elsewhere : 0);
        max_shift = fixed_shift + (unknown < free_outer ? unknown : free_outer);
    }
    if (rank < q->depth) {
        return rank_interval(rank - max_shift, rank - min_shift, q->size);
    }
    return rank_interval(rank + min_shift, rank + max_shift, q->size);
}

static int advance_known(struct Query *q, struct State *state, int panel) {
    tag *deck = state->decks[panel];
    int cell = state->next[panel];
    for (; cell < q->held; cell++) {
        tag glyph = (tag)q->wire[panel * q->held + cell];
        int rank = next_known(q, deck, glyph);
        if (rank < 0) {
            break;
        }
        int p = q->plain[rank];
        if (!is_valid(q, panel, cell, p)) {
            return 0;
        }
        q->text[panel][cell] = (byte)p;
        if (q->route == 0) {
            transport(deck, rank, q->depth, deck[rank]);
        } else {
            literal(deck, rank, q->depth, q->size, glyph);
        }
    }
    state->next[panel] = cell;
    return 1;
}

static int future_domains(const struct Future *f, const struct State *state, int panel,
                          mask *domains, int *glyphs, int *count) {
    const struct Query *q = &f->query;
    const tag *deck = state->decks[panel];
    int rank_of[CARDS], slot_at[CARDS];
    mask free_ranks = 0;
    for (int i = 0; i < q->size; i++) {
        rank_of[i] = -1;
    }
    for (int rank = 0; rank < q->size; rank++) {
        tag card = deck[rank];
        int glyph = q->route == 0 ? q->initial[(int)card] : card;
        if (glyph >= 0) {
            rank_of[glyph] = rank;
        } else {
            slot_at[rank] = q->route == 0 ? card : -card - 1;
            free_ranks |= (mask)1 << rank;
        }
    }
    mask seen = 0, before = 0;
    int unknown = 0;
    for (int cell = state->next[panel]; cell < q->held; cell++) {
        int glyph = q->wire[panel * q->held + cell];
        mask glyph_bit = (mask)1 << glyph;
        if (seen & glyph_bit) {
            continue;
        }
        seen |= glyph_bit;
        mask palette = f->palette;
        if (panel == q->banned_panel && cell == q->banned_cell) {
            palette &= ~((mask)1 << q->reads[q->banned_p]);
        }
        int rank = rank_of[glyph];
        if (rank >= 0) {
            if (!(reachable(f, rank, before, unknown, free_ranks, 0) & palette)) {
                return 0;
            }
            before |= (mask)1 << rank;
            continue;
        }
        mask options = 0, ranks = free_ranks;
        while (ranks) {
            rank = onebit(ranks);
            ranks &= ranks - 1;
            mask slot = (mask)1 << slot_at[rank];
            if ((!domains[glyph] || (domains[glyph] & slot)) &&
                (reachable(f, rank, before, unknown, free_ranks, 1) & palette)) {
                options |= slot;
            }
        }
        if (!options) {
            return 0;
        }
        if (!domains[glyph]) {
            glyphs[(*count)++] = glyph;
        }
        domains[glyph] = options;
        unknown++;
    }
    return 1;
}

static int future_search(struct Future *f, struct State *state) {
    struct Query *q = &f->query;
    if (++q->work > q->cap) {
        return UNKNOWN;
    }
    mask domains[CARDS] = {0}, heads = 0;
    int glyphs[CARDS], count = 0, target = -1;
    for (int i = 0; i < q->panels; i++) {
        int panel = q->route == 0 ? i : q->panels - 1 - i;
        if (!advance_known(q, state, panel)) {
            return UNSAT;
        }
        int cell = state->next[panel];
        if (cell == q->held) {
            continue;
        }
        int glyph = q->wire[panel * q->held + cell];
        heads |= (mask)1 << glyph;
        if (panel == q->banned_panel && cell <= q->banned_cell) {
            target = glyph;
        }
        if (!future_domains(f, state, panel, domains, glyphs, &count)) {
            return UNSAT;
        }
    }
    if (!count) {
        return SAT;
    }
    int next = -1, fewest = CARDS + 1, best_priority = 0;
    for (int i = 0; i < count; i++) {
        int glyph = glyphs[i], options = countbits(domains[glyph]);
        int priority = glyph == target ? 2 : (heads & ((mask)1 << glyph)) != 0;
        if (options < fewest || (options == fewest && priority > best_priority)) {
            next = glyph;
            fewest = options;
            best_priority = priority;
        }
    }
    if (fewest < count && !match_heads(domains, glyphs, count)) {
        return UNSAT;
    }
    mask pending = domains[next];
    int preferred = q->hint[next];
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
        pending &= ~((mask)1 << slot);
        struct State child = *state;
        q->initial[slot] = (tag)next;
        if (q->route == 0) {
            q->slot_for[next] = (tag)slot;
        } else {
            for (int panel = 0; panel < q->panels; panel++) {
                int rank = 0;
                while (child.decks[panel][rank] != -slot - 1) {
                    rank++;
                }
                child.decks[panel][rank] = (tag)next;
            }
        }
        int status = future_search(f, &child);
        if (status != UNSAT) {
            return status;
        }
        q->initial[slot] = (tag)(-slot - 1);
        if (q->route == 0) {
            q->slot_for[next] = -1;
        }
    }
    return UNSAT;
}

int continue_future(const byte *crib, const byte *wire, const byte *following, const byte *setting,
                    const byte *hint, byte *deck, byte *text, int *nodes, int size, int readers,
                    int panels, int width, int held, int banned_panel, int banned_cell, int banned_p,
                    int cap, int route) {
    assert(size <= CARDS && panels <= PANELS && held <= HOLD);
    struct Future f = {.query = {.size = size, .panels = panels, .held = held, .depth = setting[2], .readers = readers,
                               .route = route, .cap = cap, .wire = following, .banned_panel = banned_panel,
                               .banned_cell = banned_cell, .banned_p = banned_p}};
    struct Query *q = &f.query;
    for (int i = 0; i < size; i++) {
        q->plain[i] = -1;
        q->hint[i] = -1;
        q->slot_for[i] = -1;
        q->initial[i] = (tag)(-i - 1);
        if (i < q->depth) {
            f.outer[i] = rank_interval(0, i - 1, size);
        } else if (i > q->depth) {
            f.outer[i] = rank_interval(i + 1, size - 1, size);
        }
    }
    if (hint) {
        for (int i = 0; i < size; i++) {
            assert(hint[i] < size);
            q->hint[hint[i]] = i;
        }
    }
    for (int p = 0; p < readers; p++) {
        int rank = (setting[0] * p + setting[1]) % size;
        q->reads[p] = rank;
        q->plain[rank] = p;
        f.palette |= (mask)1 << rank;
    }
    struct State state = {0};
    if (route == 0) {
        prepare_slots(q, &state, crib, wire, width);
    } else {
        prepare_cards(q, &state, crib, wire, width);
    }
    int status = future_search(&f, &state);
    *nodes = q->work;
    if (status == SAT) {
        physical_key(q, deck);
        for (int panel = 0; panel < panels; panel++) {
            memcpy(text + panel * held, q->text[panel], held);
        }
    }
    return status;
}
