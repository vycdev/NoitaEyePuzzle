/* Shared side paths followed by a constrained, exact initial-slot search. */
#include "bridge_core.c"

enum { LEFT_SIDE, RIGHT_SIDE, UNDECIDED = -1 };

struct PanelPath {
    tag outside[2][CARDS], pivot;
    int number[2], cursor, visited_free[2];
    mask visited_fixed;
};

struct SideState {
    struct PanelPath panel[PANELS];
    mask domain[CARDS];
};

struct Bridge {
    const byte *crib, *first, *following, *setting, *lengths;
    int size, readers, panels, width, reverse, cap, work;
    int depth, reads[CARDS], inverse[CARDS], to_original[CARDS];
    int bounds[CARDS], start[PANELS + 1], observed[CARDS], observed_count;
    mask palette, side_slot[2], free, outer[CARDS];
    byte *key, *plaintext;
    int leaves, inner_unknown;
    uint64_t inner_nodes;
};

static int side_at(const struct Bridge *b, int rank) {
    return rank < b->depth ? LEFT_SIDE : RIGHT_SIDE;
}

static int next_glyph(const struct Bridge *b, int panel, int cell) {
    return cell < b->width ? b->first[panel * b->width + cell]
                          : b->following[b->start[panel] + cell - b->width];
}

static int known_rank(const struct Bridge *b, int panel, int cell) {
    return cell < b->width ? b->reads[b->crib[panel * b->width + cell]] : -1;
}

static int anchor(struct Bridge *b, struct SideState *state) {
    int original_for[CARDS], glyph_for[CARDS];
    for (int i = 0; i < b->size; i++) {
        original_for[i] = glyph_for[i] = b->bounds[i] = -1;
    }
    for (int panel = 0; panel < b->panels; panel++) {
        tag deck[CARDS];
        for (int j = 0; j < b->size; j++) {
            deck[j] = (tag)j;
        }
        if (b->first[panel * b->width] != b->first[0] || known_rank(b, panel, 0) != known_rank(b, 0, 0)) {
            return 0;
        }
        for (int cell = 0; cell < b->width; cell++) {
            int glyph = next_glyph(b, panel, cell), rank = known_rank(b, panel, cell);
            int slot = deck[rank];
            if ((original_for[glyph] >= 0 && original_for[glyph] != slot) ||
                (glyph_for[slot] >= 0 && glyph_for[slot] != glyph)) {
                return 0;
            }
            original_for[glyph] = slot;
            glyph_for[slot] = glyph;
            literal(deck, rank, b->depth, b->size, (tag)slot);
            if (panel == 0 && cell == 0) {
                for (int j = 0; j < b->size; j++) {
                    b->to_original[j] = deck[j];
                }
            }
        }
    }
    b->side_slot[LEFT_SIDE] = ranks_between(0, b->depth - 1, b->size);
    b->side_slot[RIGHT_SIDE] = ranks_between(b->depth + 1, b->size - 1, b->size);
    for (int at = 0; at < b->size; at++) {
        int glyph = glyph_for[b->to_original[at]];
        if (glyph >= 0) {
            b->bounds[glyph] = at;
            state->domain[glyph] = bit(at);
        } else {
            b->free |= bit(at);
        }
        b->outer[at] = at < b->depth ? ranks_between(0, at - 1, b->size)
                                      : ranks_between(at + 1, b->size - 1, b->size);
    }
    mask observed = 0;
    for (int panel = 0; panel < b->panels; panel++) {
        state->panel[panel].pivot = (tag)b->first[0];
        state->panel[panel].cursor = 1;
        for (int cell = 0; cell < b->width + b->lengths[panel]; cell++) {
            observed |= bit(next_glyph(b, panel, cell));
        }
    }
    for (int glyph = 0; glyph < b->size; glyph++) {
        if (b->bounds[glyph] < 0) {
            state->domain[glyph] = b->free;
        }
        if (observed & bit(glyph)) {
            b->observed[b->observed_count++] = glyph;
        }
    }
    return 1;
}

static mask possible_first(const struct Bridge *b, const struct PanelPath *p,
                           mask domain, int glyph, int required) {
    mask readable = required < 0 ? b->palette : bit(required);
    mask viable = 0;
    while (domain) {
        int slot = onebit(domain);
        domain &= domain - 1;
        if (slot == b->depth) {
            continue;
        }
        int side = side_at(b, slot);
        int used = countbits(p->visited_fixed & b->outer[slot]);
        int open_outside = countbits(b->free & b->outer[slot]);
        int open_inside = countbits(b->free & b->side_slot[side]) - open_outside - (b->bounds[glyph] < 0);
        int before = p->visited_free[side];
        int low = used + (before > open_inside ? before - open_inside : 0);
        int high = used + (before < open_outside ? before : open_outside);
        mask range = side == LEFT_SIDE ? ranks_between(slot - high, slot - low, b->size)
                                       : ranks_between(slot + low, slot + high, b->size);
        if (range & readable) {
            viable |= bit(slot);
        }
    }
    return viable;
}

static void exposure(struct PanelPath *p, int side, int index, tag glyph) {
    if (index == -1) {
        index = p->number[side]++;
    }
    memmove(p->outside[side] + 1, p->outside[side], index);
    p->outside[side][0] = p->pivot;
    p->pivot = glyph;
    p->cursor++;
}

static int settle_order(struct Bridge *b, struct SideState *state) {
    b->leaves++;
    apply_side_domains = 1;
    for (int glyph = 0; glyph < b->size; glyph++) {
        mask domain = state->domain[glyph];
        side_allowed[glyph] = 0;
        while (domain) {
            int slot = onebit(domain);
            side_allowed[glyph] |= bit(b->to_original[slot]);
            domain &= domain - 1;
        }
    }
    int capped = 0;
    for (int attempt = 0; attempt < 2; attempt++) {
        int nodes = 0;
        int route = b->reverse ? 1 - attempt : attempt;
        int status = continue_batch(b->crib, b->first, b->following, b->setting, NULL, NULL, b->lengths,
                                    b->key, b->plaintext, &nodes, b->size, b->readers, b->panels, b->width,
                                    16384, route, 1);
        b->inner_nodes += nodes;
        if (status == SAT) {
            apply_side_domains = 0;
            return SAT;
        }
        capped |= status == UNKNOWN;
        if (out_of_time()) {
            capped = 1;
            break;
        }
    }
    apply_side_domains = 0;
    b->inner_unknown += capped;
    return capped ? UNKNOWN : UNSAT;
}

static int side_search(struct Bridge *b, struct SideState *state) {
    b->work++;
    if (b->work > b->cap || ((b->work & 127) == 1 && out_of_time())) {
        return UNKNOWN;
    }
    mask blocked = 0;
    for (int visit = 0; visit < b->panels; visit++) {
        int i = b->reverse ? b->panels - 1 - visit : visit;
        struct PanelPath *p = &state->panel[i];
        while (p->cursor < b->width + b->lengths[i]) {
            int glyph = next_glyph(b, i, p->cursor), required = known_rank(b, i, p->cursor);
            if (glyph == p->pivot) {
                return UNSAT;
            }
            int seen = 0;
            for (int side = LEFT_SIDE; side <= RIGHT_SIDE; side++) {
                tag *found = memchr(p->outside[side], (byte)glyph, p->number[side]);
                if (!found) {
                    continue;
                }
                int index = (int)(found - p->outside[side]);
                int rank = b->depth + (side == LEFT_SIDE ? -1 - index : 1 + index);
                if (b->inverse[rank] < 0 || (required >= 0 && required != rank)) {
                    return UNSAT;
                }
                exposure(p, side, index, (tag)glyph);
                seen = 1;
                break;
            }
            if (seen) {
                continue;
            }
            mask viable = possible_first(b, p, state->domain[glyph], glyph, required);
            if (!viable) {
                return UNSAT;
            }
            state->domain[glyph] = viable;
            if ((viable & b->side_slot[LEFT_SIDE]) && (viable & b->side_slot[RIGHT_SIDE])) {
                blocked |= bit(glyph);
                break;
            }
            int side = viable & b->side_slot[LEFT_SIDE] ? LEFT_SIDE : RIGHT_SIDE;
            if (b->bounds[glyph] < 0) {
                p->visited_free[side]++;
            } else {
                p->visited_fixed |= viable;
            }
            exposure(p, side, -1, (tag)glyph);
        }
    }
    if (!match_heads(state->domain, b->observed, b->observed_count)) {
        return UNSAT;
    }
    if (!blocked) {
        return settle_order(b, state);
    }
    int selected = -1, best = CARDS + 1;
    while (blocked) {
        int glyph = onebit(blocked);
        blocked &= blocked - 1;
        int n = countbits(state->domain[glyph]);
        if (n < best) {
            selected = glyph;
            best = n;
        }
    }
    int unresolved = 0;
    for (int attempt = 0; attempt < 2; attempt++) {
        int side = b->reverse ? RIGHT_SIDE - attempt : LEFT_SIDE + attempt;
        mask choices = state->domain[selected] & b->side_slot[side];
        if (!choices) {
            continue;
        }
        struct SideState child = *state;
        child.domain[selected] = choices;
        int status = side_search(b, &child);
        if (status == SAT) {
            return SAT;
        }
        unresolved |= status == UNKNOWN;
        if (b->work > b->cap || out_of_time()) {
            return UNKNOWN;
        }
    }
    return unresolved ? UNKNOWN : UNSAT;
}

int bridge_sides(const byte *crib, const byte *prefix, const byte *following, const byte *setting,
                 const byte *lengths, byte *key, byte *text, uint64_t *counts, int size,
                 int readers, int panels, int width, int cap, int reverse) {
    struct Bridge b = {.crib = crib, .first = prefix, .following = following, .setting = setting,
        .lengths = lengths, .size = size, .readers = readers, .panels = panels, .width = width,
        .reverse = reverse, .cap = cap, .depth = setting[2], .key = key, .plaintext = text};
    struct SideState state = {0};
    assert(size <= CARDS && panels <= PANELS && width > 0);
    for (int i = 0; i < size; i++) {
        b.inverse[i] = -1;
    }
    for (int p = 0; p < readers; p++) {
        int rank = (setting[0] * p + setting[1]) % size;
        b.inverse[rank] = p;
        b.reads[p] = rank;
        b.palette |= bit(rank);
    }
    for (int panel = 0; panel < panels; panel++) {
        b.start[panel + 1] = b.start[panel] + lengths[panel];
    }
    // The W313 and toy geometries have a common first read; a different
    // geometry is outside this decomposition and cannot earn an exclusion.
    if (!anchor(&b, &state)) {
        return UNKNOWN;
    }
    int answer = side_search(&b, &state);
    counts[0] = b.work;
    counts[1] = b.leaves;
    counts[2] = b.inner_nodes;
    counts[3] = b.inner_unknown;
    return answer;
}
