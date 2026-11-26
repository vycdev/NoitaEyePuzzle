"""Verify the readability and physical replay of the sealed pilot selections."""

from hashlib import sha256

from fm1577_common import encrypt
from ft1578_runtime import environment, read
from lr1821_rank import CARDS, menu, prepare_candidates, reference_decode
from lr1821_run import OUT, PRIOR, TAGS, WORK, checked, check_clock, checkpoint


def replay():
    clock = read(OUT / "START.json")
    end = clock["start_awake"] + clock["hard_awake_seconds"]
    seal = read(OUT / "RANK_SEAL.json")["scores"]
    archives = read(PRIOR / "INPUTS.json")["cases"]
    proposals = read(OUT / "PINS.json")["archived_proposals"]
    verdicts = {}
    for tag in TAGS:
        check_clock(end)
        rank = read(checked(seal[tag]))
        row, winner = min(rank["rows"].items(),
                          key=lambda item: (-item[1]["language"]["gain"], int(item[0])))
        case = archives[tag]
        packet, root, guess, answer = [read(checked(case[k]))
                                       for k in ("packet", "root", "guess", "answer")]
        rows = guess["T"].copy()
        if digest := winner["winners"]["language"]:
            index = int(row)
            options, bans = prepare_candidates(packet, proposals[tag])
            start = index * CARDS
            replacements = menu(tuple(rows[index]), options[index],
                                root["root_domains"][start:start+CARDS],
                                [packet["sites"][x] for x in bans[index]],
                                (packet["sites"][index] - 1) % CARDS)
            rows[index] = next(option for option in replacements if sha256(bytes(option)).hexdigest() == digest)
        suffixes, swaps = reference_decode(packet, guess["q"], rows)
        quality = winner["maxima"]["language"]
        assert swaps == quality["prefix_anchor_swaps"]
        assert [len(line) for line in suffixes] == quality["decoded_by_message"]
        cuts = [sum(x is not None for x in line) for line in packet["crib"]]
        text = [crib[:cut] + list(tail) for crib, cut, tail in zip(packet["crib"], cuts, suffixes, strict=True)]
        glyphs = encrypt(text, guess["q"], rows, packet["sites"])
        exact_messages = sum(left == right for left, right in zip(packet["ciphertext"], glyphs, strict=True))
        hidden_correct = [sum(x == y for x, y in zip(line[cut:], tail))
                          for line, cut, tail in zip(answer["plaintext"], cuts, suffixes, strict=True)]
        verdicts[tag] = dict(row=int(row) if digest else None, row_sha256=digest,
                             decoded_hidden=sum(map(len, suffixes)), hidden=rank["hidden"],
                             correct_hidden=sum(hidden_correct), prefix_anchor_swaps=swaps,
                             exactly_reencrypted_messages=exact_messages, legal_key=exact_messages == 9)
        print(tag, verdicts[tag], flush=True)
    checkpoint("PROJECTION_REPLAY", status="VERIFIED", cases=verdicts)


if __name__ == "__main__":
    environment(WORK / "tmp")
    replay()
