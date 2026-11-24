// Join two proposed move rows, or a move row and two exchanged reset names.
#include "rs43_1742_rows.cpp"

namespace {
constexpr int unpublished = -1;

Move unpack(const uint8_t* raw, int n) {
    Move move;
    while (move.size < 4 && raw[move.size] < n) {
        int i = move.size++;
        move.site[i] = raw[i];
        move.image[i] = raw[i+4];
    }
    return move;
}

struct Cursor {
    Deck deck;
    int at = 0, known = 0, hidden = 0;
};

struct Message {
    int begin, cut, end;
    Cursor shared;
};

class Join {
public:
    Join(int n, int a, int messages, const int* readers, const int* crib, const int* cipher,
         const int* lengths, const int* reset, const uint8_t* incumbent, int left, int right)
        : n(n), count(messages), readers(readers), crib(crib), cipher(cipher), left(left),
          right(right) {
        lookup.fill(-1);
        for (int x = 0; x < a; ++x) {
            lookup[readers[x]] = x;
            rows[x] = unpack(incumbent + 8*x, n);
        }
        for (int i = 0; i < n; ++i) {
            initial.cards[i] = reset[i];
            initial.sites[reset[i]] = i;
        }
        int begin = 0;
        for (int m = 0; m < count; ++m) {
            const int end = begin + lengths[m];
            const int cut = std::find(crib + begin, crib + end, -1) - crib;
            Cursor shared{initial, begin};
            if (right >= 0)
                run(shared, end, true);
            body[m] = {begin, cut, end, shared};
            begin = end;
        }
    }

    void set(const Move& x, const Move& y) {
        rows[left] = x;
        if (right >= 0) {
            rows[right] = y;
        } else {
            swapped = initial;
            int u = y.site[0], v = y.site[1];
            int g = swapped.cards[u], h = swapped.cards[v];
            std::swap(swapped.cards[u], swapped.cards[v]);
            std::swap(swapped.sites[g], swapped.sites[h]);
        }
    }

    int score(int focus, int goal, bool prefix_only) const {
        if (prefix_only) {
            int known = 0;
            for (int m = 0; m < count; ++m) {
                Cursor cursor = start(m, body[m].cut);
                run(cursor, body[m].cut);
                known += cursor.known;
            }
            return known;
        }
        const Message& target = body[focus];
        const int fence = target.begin + goal;
        Cursor probe = start(focus, fence);
        if (run(probe, fence) < fence) return unpublished;
        run(probe, target.end);
        int known = probe.known, hidden = probe.hidden;
        for (int m = 0; m < count; ++m) {
            if (m == focus) continue;
            Cursor cursor = start(m, body[m].end);
            run(cursor, body[m].end);
            known += cursor.known;
            hidden += cursor.hidden;
        }
        return score_base * hidden + known;
    }

private:
    Cursor start(int m, int fence) const {
        const Message& message = body[m];
        if (right < 0) return {swapped, message.begin};
        if (fence >= message.shared.at) return message.shared;
        return {initial, message.begin};
    }

    int run(Cursor& cursor, int fence, bool shared = false) const {
        for (; cursor.at < fence; ++cursor.at) {
            const int at = cursor.at;
            const int site = cursor.deck.read_site(cipher[at], n);
            const int known = crib[at];
            const int x = known >= 0 ? known : lookup[site];
            if (x < 0) break;
            if (shared && (x == left || x == right)) break;
            if (known >= 0) {
                cursor.known += site == readers[known];
            } else {
                ++cursor.hidden;
            }
            cursor.deck.advance(rows[x], n);
        }
        return cursor.at;
    }

    const int n, count;
    const int* readers;
    const int* crib;
    const int* cipher;
    const int left, right;
    Deck initial, swapped;
    std::array<int, max_cards> lookup;
    std::array<Move, max_letters> rows;
    std::array<Message, max_messages> body;
};
} // namespace

extern "C" void jr43_join(int n, int a, int messages, const int* readers, const int* crib,
                          const int* cipher, const int* lengths, const int* reset,
                          const uint8_t* incumbent, int focus, int goal, int left, int right,
                          const uint8_t* first, int m, const uint8_t* second, int k,
                          int prefix_only, int* scores) {
    Join join(n, a, messages, readers, crib, cipher, lengths, reset, incumbent, left, right);
    for (int i = 0; i < m; ++i) {
        const Move x = unpack(first + 8*i, n);
        for (int j = 0; j < k; ++j) {
            join.set(x, unpack(second + 8*j, n));
            scores[i*k+j] = join.score(focus, goal, prefix_only);
        }
    }
}
