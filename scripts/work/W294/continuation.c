/* A disjunctive forecast query on the two W272 deck representations. */
#include "../W272/shared.c"

enum { TAIL = 112 };

struct Batch {
    struct Query core;
    const byte *reference;
    const byte *wire;
    int start[PANELS + 1], last_target[PANELS], single_target;
    int use_future;
    mask palette, outer[CARDS];
    byte decoded[PANELS * TAIL];
};

static mask bit(int i) {
    return (mask)1 << i;
}

static mask ranks_between(int lo, int hi, int size) {
    lo = lo < 0 ? 0 : lo;
    hi = hi >= size ? size - 1 : hi;
    return lo > hi ? 0 : (bit(hi + 1) - 1) ^ (bit(lo) - 1);
}

/* A waiting card moves outward at most once per preceding distinct card.
 * The slot route also counts the known preceding cards strictly outside it. */
static mask reachable(const struct Batch *batch, int rank, mask before, int unknown,
                      mask free_ranks, int free_card) {
    const struct Query *q = &batch->core;
    int total = countbits(before) + unknown;
    if (rank == q->depth) {
        return ranks_between(rank - total, rank + total, q->size);
    }
    int lo = 0, hi = total;
    if (q->route == 0) {
        mask outer = batch->outer[rank];
        int fixed = countbits(before & outer);
        int open_outer = countbits(free_ranks & outer);
        int other = countbits(free_ranks) - open_outer - free_card;
        lo = fixed + (unknown > other ? unknown - other : 0);
        hi = fixed + (unknown < open_outer ? unknown : open_outer);
    }
    return rank < q->depth ? ranks_between(rank - hi, rank - lo, q->size)
                          : ranks_between(rank + lo, rank + hi, q->size);
}

static int future_domains(const struct Batch *batch, const tag *deck, int first, int end,
                          mask *domains, int *glyphs, int *count) {
    const struct Query *q = &batch->core;
    int ranks[CARDS], slots[CARDS];
    mask free_ranks = 0;
    for (int glyph = 0; glyph < q->size; glyph++) {
        ranks[glyph] = -1;
    }
    for (int rank = 0; rank < q->size; rank++) {
        tag card = deck[rank];
        int glyph = q->route == 0 ? q->initial[(int)card] : card;
        if (glyph >= 0) {
            ranks[glyph] = rank;
        } else {
            slots[rank] = q->route == 0 ? card : -card - 1;
            free_ranks |= bit(rank);
        }
    }
    mask seen = 0, before = 0;
    int unknown = 0;
    for (int at = first; at < end; at++) {
        int glyph = batch->wire[at];
        if (seen & bit(glyph)) {
            continue;
        }
        seen |= bit(glyph);
        int rank = ranks[glyph];
        if (rank >= 0) {
            if (!(reachable(batch, rank, before, unknown, free_ranks, 0) & batch->palette)) {
                return 0;
            }
            before |= bit(rank);
            continue;
        }
        mask choices = 0, available = free_ranks;
        while (available) {
            rank = onebit(available);
            available &= available - 1;
            mask slot = bit(slots[rank]);
            if ((!domains[glyph] || (domains[glyph] & slot)) &&
                (reachable(batch, rank, before, unknown, free_ranks, 1) & batch->palette)) {
                choices |= slot;
            }
        }
        if (!choices) {
            return 0;
        }
        if (!domains[glyph]) {
            glyphs[(*count)++] = glyph;
        }
        domains[glyph] = choices;
        unknown++;
    }
    return 1;
}

static int solve(struct Batch *batch, struct State *state, int different) {
    struct Query *q = &batch->core;
    if (++q->work > q->cap) {
        return UNKNOWN;
    }
    mask domains[CARDS] = {0}, heads = 0, on_target_path = 0;
    int glyphs[CARDS], count = 0;
    for (int i = 0; i < q->panels; i++) {
        int panel = q->route == 0 ? i : q->panels - 1 - i;
        tag *deck = state->decks[panel];
        int at = state->next[panel], end = batch->start[panel + 1];
        for (; at < end; at++) {
            tag glyph = (tag)batch->wire[at];
            int rank = next_known(q, deck, glyph);
            if (rank < 0) {
                mask choices = next_options(q, deck, -1, -1);
                if (at == batch->single_target) {
                    tag card = deck[q->reads[batch->reference[at]]];
                    if (q->route == 0) {
                        choices &= ~bit(card);
                    } else if (card < 0) {
                        choices &= ~bit(-card - 1);
                    }
                }
                if (domains[(int)glyph]) {
                    choices &= domains[(int)glyph];
                } else {
                    glyphs[count++] = glyph;
                }
                if (!choices) {
                    return UNSAT;
                }
                domains[(int)glyph] = choices;
                heads |= bit(glyph);
                if (at <= batch->last_target[panel]) {
                    on_target_path |= bit(glyph);
                }
                break;
            }
            int p = q->plain[rank];
            if (p < 0 || (at == batch->single_target && batch->reference[at] == p)) {
                return UNSAT;
            }
            batch->decoded[at] = (byte)p;
            different |= batch->reference && batch->reference[at] != UINT8_MAX && batch->reference[at] != p;
            if (q->route == 0) {
                transport(deck, rank, q->depth, deck[rank]);
            } else {
                literal(deck, rank, q->depth, q->size, glyph);
            }
        }
        state->next[panel] = at;
    }
    if (!different && !on_target_path) {
        return UNSAT;
    }
    if (!count) {
        return SAT;
    }
    if (batch->use_future) {
        for (int i = 0; i < q->panels; i++) {
            int panel = q->route == 0 ? i : q->panels - 1 - i;
            int end = batch->start[panel + 1];
            if (state->next[panel] < end &&
                !future_domains(batch, state->decks[panel], state->next[panel], end, domains, glyphs, &count)) {
                return UNSAT;
            }
        }
    }
    int next = -1, fewest = CARDS + 1, best_priority = 0;
    for (int i = 0; i < count; i++) {
        int glyph = glyphs[i], options = countbits(domains[glyph]);
        int priority = (!different && (on_target_path & bit(glyph))) ? 2 : (heads & bit(glyph)) != 0;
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
        if (preferred >= 0 && (pending & bit(preferred))) {
            slot = preferred;
        } else if (q->route == 0) {
            slot = onebit(pending);
        } else {
            uint64_t upper = (uint64_t)(pending >> 64);
            slot = upper ? 127 - __builtin_clzll(upper) : 63 - __builtin_clzll((uint64_t)pending);
        }
        mask chosen = bit(slot);
        pending &= ~chosen;
        struct State child = *state;
        q->initial[slot] = (tag)next;
        if (q->route == 0) {
            q->slot_for[next] = (tag)slot;
            q->used |= chosen;
        } else {
            tag replaced = (tag)(-slot - 1);
            for (int panel = 0; panel < q->panels; panel++) {
                tag *card = memchr(child.decks[panel], (byte)replaced, q->size);
                assert(card);
                *card = (tag)next;
            }
        }
        int status = solve(batch, &child, different);
        if (status != UNSAT) {
            return status;
        }
        q->initial[slot] = (tag)(-slot - 1);
        if (q->route == 0) {
            q->slot_for[next] = -1;
            q->used &= ~chosen;
        }
    }
    return UNSAT;
}

int continue_batch(const byte *crib, const byte *wire, const byte *following, const byte *setting,
                   const byte *reference, const byte *hint, const byte *lengths, byte *key, byte *text,
                   int *nodes, int size, int readers, int panels, int width, int cap, int route, int future) {
    assert(size <= CARDS && panels <= PANELS);
    struct Batch batch = {
        .core = {.size = size, .panels = panels, .depth = setting[2], .readers = readers,
                 .cap = cap, .route = route, .banned_p = -1},
        .reference = reference, .wire = following, .use_future = future, .single_target = -1,
    };
    struct Query *q = &batch.core;
    struct State state = {0};
    int targets = 0;
    for (int panel = 0; panel < panels; panel++) {
        assert(lengths[panel] <= TAIL);
        int start = batch.start[panel];
        int end = start + lengths[panel];
        batch.start[panel + 1] = end;
        batch.last_target[panel] = -1;
        state.next[panel] = start;
        if (reference) {
            for (int at = end - 1; at >= start; at--) {
                if (reference[at] != UINT8_MAX) {
                    if (batch.last_target[panel] < 0) {
                        batch.last_target[panel] = at;
                    }
                    targets++;
                    batch.single_target = at;
                }
            }
        }
    }
    if (targets != 1) {
        batch.single_target = -1;
    }
    for (int i = 0; i < size; i++) {
        q->plain[i] = -1;
        q->hint[i] = -1;
        q->slot_for[i] = -1;
        q->initial[i] = (tag)(-i - 1);
        batch.outer[i] = i < q->depth ? ranks_between(0, i - 1, size) : ranks_between(i + 1, size - 1, size);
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
        batch.palette |= bit(rank);
    }
    if (route == 0) {
        prepare_slots(q, &state, crib, wire, width);
    } else {
        prepare_cards(q, &state, crib, wire, width);
    }
    int result = solve(&batch, &state, reference == NULL);
    *nodes = q->work;
    if (result == SAT) {
        physical_key(q, key);
        memcpy(text, batch.decoded, batch.start[panels]);
    }
    return result;
}
