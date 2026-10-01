"""Enumerative repeat-free83-symbol channel followed by radix82 byte packing.

The numeric triangle alphabet provides83 ordered symbols. Deleting the previous
symbol leaves82 choices: d=c-[c>previous]. This is a reversible representation
layer, not a free fitted table. Test two fixed orders and frozen byte framings.
"""
from __future__ import annotations

import argparse
import bz2
import hashlib
import json
import lzma
from pathlib import Path
import zlib

ROOT = Path(__file__).resolve().parents[1]
NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
BASE = 82
OUTPUT_CAP = 1048576


def radix_digits(value, width=None):
    digits = []
    while value:
        value, d = divmod(value, BASE)
        digits.append(d)
    digits = list(reversed(digits)) or [0]
    if width is not None:
        if len(digits) > width:
            raise ValueError("integer exceeds declared radix width")
        digits = [0] * (width - len(digits)) + digits
    return digits


def radix_value(digits):
    value = 0
    for d in digits:
        if not 0 <= d < BASE:
            raise ValueError("digit is outside radix82")
        value = value * BASE + d
    return value


def channel_encode(digits, seed):
    previous, result = seed, []
    for d in digits:
        c = d + (d >= previous)
        assert 0 <= c < 83 and c != previous
        result.append(c)
        previous = c
    return result


def channel_decode(cipher, seed):
    previous, result = seed, []
    for c in cipher:
        if c == previous:
            raise ValueError("immediate repeat is forbidden by rank deletion")
        result.append(c - (c > previous))
        previous = c
    assert channel_encode(result, seed) == list(cipher)
    return result


def variants(values, order, direction, policy):
    transform = (lambda c: c) if order == "numeric" else (lambda c: 82 - c)
    transformed = list(map(transform, values))
    body = transformed if policy == "whole_first_seed" else transformed[1:]
    working = body if direction == "forward" else list(reversed(body))
    if policy in ("whole_first_seed", "body_first_seed"):
        choices = [(working[0], working[1:])]
    elif policy == "marker_external_seed":
        choices = [(transformed[0], working)]
    elif policy == "unknown_external_seed":
        # Only two seed-order classes can affect the first digit. All later
        # state is observed ciphertext, so this exhausts unknown seeds.
        first = working[0]
        choices = []
        if first > 0:
            choices.append((0, working))
        if first < 82:
            choices.append((first + 1, working))
    else:
        raise ValueError(policy)
    result = []
    for seed, payload in choices:
        try:
            digits = channel_decode(payload, seed)
        except ValueError:
            continue
        metadata = {"order": order, "direction": direction, "seed_policy": policy,
                    "seed": seed, "marker_transformed": transformed[0], "digit_count": len(digits)}
        assert reconstruct(digits, metadata) == list(values)
        result.append((digits, metadata))
    return result


def reconstruct(digits, metadata):
    encoded = channel_encode(digits, metadata["seed"])
    if metadata["seed_policy"] in ("whole_first_seed", "body_first_seed"):
        encoded = [metadata["seed"]] + encoded
    if metadata["direction"] == "reverse":
        encoded.reverse()
    if metadata["seed_policy"] != "whole_first_seed":
        encoded = [metadata["marker_transformed"]] + encoded
    if metadata["order"] == "complement":
        encoded = [82 - c for c in encoded]
    return encoded


def byte_capacity(digits):
    return ((BASE ** digits - 1).bit_length() + 7) // 8


def segments(length, setting):
    if setting["kind"] == "whole_integer":
        return [(length, None)]
    width, bytes_per_block, phase = setting["radix_digits_per_block"], setting["bytes_per_block"], setting["phase"]
    if phase > length:
        return []
    result = []
    if phase:
        result.append((phase, byte_capacity(phase)))
    remaining = length - phase
    while remaining >= width:
        result.append((width, bytes_per_block))
        remaining -= width
    if remaining:
        result.append((remaining, byte_capacity(remaining)))
    return result


def pack(digits, setting):
    result, offset, framing = [], 0, []
    for count, nbytes in segments(len(digits), setting):
        value = radix_value(digits[offset:offset + count])
        nbytes = nbytes if nbytes is not None else max(1, (value.bit_length() + 7) // 8)
        if value >= 1 << (8 * nbytes):
            raise ValueError("radix group overflows fixed byte width")
        result.append(value.to_bytes(nbytes, setting["byte_order"]))
        framing.append([count, nbytes])
        offset += count
    assert offset == len(digits)
    output = b"".join(result)
    assert unpack(output, framing, setting["byte_order"]) == digits
    return output, framing


def unpack(payload, framing, byte_order):
    result, offset = [], 0
    for ndigits, nbytes in framing:
        value = int.from_bytes(payload[offset:offset + nbytes], byte_order)
        result.extend(radix_digits(value, ndigits))
        offset += nbytes
    assert offset == len(payload)
    return result


def packing_settings():
    result = [{"kind": "whole_integer", "byte_order": order} for order in ("big", "little")]
    # Minimum fixed radix widths for 1..4 arbitrary bytes, plus the familiar
    # four-byte/five-digit layout restricted to byte blocks representable in82^5.
    for nbytes, ndigits in ((1, 2), (2, 3), (3, 4), (4, 6), (4, 5)):
        for phase in range(ndigits):
            for order in ("big", "little"):
                result.append({"kind": "fixed_blocks", "bytes_per_block": nbytes,
                               "radix_digits_per_block": ndigits, "phase": phase,
                               "byte_order": order})
    return result


def text_kind(payload):
    if len(payload) < 20:
        return None
    try:
        decoded = payload.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if all(c.isprintable() or c in "\r\n\t" for c in decoded):
        return "ascii" if all(x < 128 for x in payload) else "utf8"
    return None


def inspect_payload(payload):
    ratio = sum(x in (9, 10, 13) or 32 <= x <= 126 for x in payload) / max(1, len(payload))
    result = {"byte_count": len(payload), "ascii_printable_ratio": round(ratio, 6),
              "text_kind": text_kind(payload), "carrier": "raw"}
    if result["text_kind"]:
        result["decoded_text"] = payload.decode("utf-8")
    candidate = None
    if payload.startswith(b"\x1f\x8b"):
        candidate = "gzip"
    elif payload.startswith(b"BZh"):
        candidate = "bzip2"
    elif payload.startswith(b"\xfd7zXZ\x00"):
        candidate = "xz"
    elif len(payload) >= 2 and payload[0] & 15 == 8 and payload[0] >> 4 <= 7 and int.from_bytes(payload[:2], "big") % 31 == 0:
        candidate = "zlib"
    if candidate:
        result["compression_header_candidate"] = candidate
        try:
            if candidate in ("gzip", "zlib"):
                decoder = zlib.decompressobj(31 if candidate == "gzip" else 15)
            elif candidate == "bzip2":
                decoder = bz2.BZ2Decompressor()
            else:
                decoder = lzma.LZMADecompressor(memlimit=64 * 1024 * 1024)
            decoded = decoder.decompress(payload, OUTPUT_CAP + 1)
            if len(decoded) <= OUTPUT_CAP and decoder.eof and not decoder.unused_data:
                result["validated_compression"] = candidate
                result["decompressed_bytes"] = len(decoded)
                if text_kind(decoded):
                    result.update({"carrier": candidate, "text_kind": text_kind(decoded),
                                   "decoded_text": decoded.decode("utf-8")})
        except (ValueError, EOFError, OSError, zlib.error, lzma.LZMAError):
            pass
    return result


def probe(seqs):
    trials, overflows, paths = 0, 0, 0
    candidates, top, header_hits = [], [], []
    for order in ("numeric", "complement"):
        for direction in ("forward", "reverse"):
            for policy in ("whole_first_seed", "body_first_seed", "marker_external_seed", "unknown_external_seed"):
                message_variants = {n: variants(values, order, direction, policy) for n, values in seqs.items()}
                for packing in packing_settings():
                    trials += 1
                    rows, complete = {}, True
                    for name, values in seqs.items():
                        available = []
                        for digits, metadata in message_variants[name]:
                            paths += 1
                            try:
                                payload, framing = pack(digits, packing)
                            except ValueError:
                                overflows += 1
                                continue
                            inspected = inspect_payload(payload)
                            reconstructed = reconstruct(unpack(payload, framing, packing["byte_order"]), metadata)
                            assert reconstructed == values
                            available.append({**inspected, "seed": metadata["seed"],
                                              "framing": framing, "payload_hex": payload.hex(),
                                              "payload_sha256": hashlib.sha256(payload).hexdigest(),
                                              "reencrypted_symbol_count": len(values)})
                            if "compression_header_candidate" in inspected:
                                header_hits.append({"message": name, "order": order, "direction": direction,
                                                    "seed_policy": policy, "packing": packing,
                                                    "header": inspected["compression_header_candidate"],
                                                    "validated": inspected.get("validated_compression")})
                        if not available:
                            complete = False
                            break
                        rows[name] = available
                    if not complete:
                        continue
                    mean_ratio = sum(max(r["ascii_printable_ratio"] for r in variants_) for variants_ in rows.values()) / len(rows)
                    top.append({"order": order, "direction": direction, "seed_policy": policy,
                                "packing": packing, "maximum_choice_mean_ascii_ratio": round(mean_ratio, 6)})
                    if all(any(r["text_kind"] for r in choices) for choices in rows.values()):
                        candidates.append({"order": order, "direction": direction, "seed_policy": policy,
                                           "packing": packing,
                                           "messages": {n: [r for r in choices if r["text_kind"]] for n, choices in rows.items()}})
    return {"message_count": len(seqs), "frozen_setting_count": trials, "payload_paths_examined": paths,
            "packing_overflow_paths": overflows, "full_message_set_text_candidates": candidates,
            "full_message_set_text_candidate_count": len(candidates),
            "compression_header_hits": header_hits,
            "top_ascii_ratios": sorted(top, key=lambda r: -r["maximum_choice_mean_ascii_ratio"])[:10]}


CONTROL_TEXT = [
    "THE FIRST EYE WATCHES THE QUIET LAKE. THIS IS A FROZEN BYTE RECOVERY CONTROL.",
    "FOLLOW THE SECOND PATH UNTIL THE STONE DOOR OPENS AND THE NIGHT BECOMES STILL.",
    "A SMALL LANTERN SHOWS THE THIRD MARK. EACH MESSAGE USES THE SAME FIXED RULE.",
    "WRITE EVERY SYMBOL IN ORDER AND KEEP THE SEED. THE FOURTH MESSAGE IS COMPLETE.",
    "COUNT THE FIVE LIGHTS ABOVE THE WATER. THE FULL BYTE PAYLOAD MUST ROUND TRIP.",
    "THE SIXTH WINDOW LOOKS TOWARD THE HILL. NO WORD OR LETTER TABLE IS SUPPLIED.",
    "READ THE SEVENTH NOTE FROM START TO END. ALL CHARACTER BYTES ARE PRESERVED.",
    "THE EIGHTH VOICE DESCRIBES A SIMPLE CHANNEL WITH EIGHTY TWO DIGIT CHOICES.",
    "THE NINTH MESSAGE IS WITHHELD FROM PARAMETER SELECTION AND DECODED IN FULL.",
]


def stored_gzip(payload):
    """A fully specified gzip member, independent of deflate compressor versions."""
    assert len(payload) < 65536
    n = len(payload)
    header = b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\xff"
    block = b"\x01" + n.to_bytes(2, "little") + (n ^ 65535).to_bytes(2, "little") + payload
    footer = zlib.crc32(payload).to_bytes(4, "little") + n.to_bytes(4, "little")
    return header + block + footer


def controls():
    records = []
    for kind in ("whole_forward", "block_forward", "whole_reverse_complement", "stored_gzip_whole_forward"):
        seqs, expected = {}, {}
        for index, name in enumerate(NAMES):
            text = CONTROL_TEXT[index]
            payload = text.encode("ascii")
            expected[name] = payload.decode("ascii")
            if kind == "stored_gzip_whole_forward":
                payload = stored_gzip(payload)
            if kind == "block_forward":
                payload += b" " * (-len(payload) % 3)
                digits = []
                for start in range(0, len(payload), 3):
                    digits.extend(radix_digits(int.from_bytes(payload[start:start + 3], "big"), 4))
            else:
                digits = radix_digits(int.from_bytes(payload, "little" if kind == "whole_reverse_complement" else "big"))
            seed = (13 * index + 7) % 83
            encoded = [seed] + channel_encode(digits, seed)
            if kind == "whole_reverse_complement":
                marker = (index + 33) % 83
                encoded = [82 - marker] + [82 - c for c in reversed(encoded)]
            seqs[name] = encoded
            if kind != "stored_gzip_whole_forward":
                expected[name] = payload.decode("ascii")
        # Select a successful setting using only eight full control plaintexts;
        # decode the ninth with those same fixed parameters and no ninth crib.
        training = probe({n: seqs[n] for n in NAMES[:-1]})
        selected = None
        for candidate in training["full_message_set_text_candidates"]:
            if all(any(r["decoded_text"] == expected[n] for r in candidate["messages"][n]) for n in NAMES[:-1]):
                selected = candidate
                break
        assert selected is not None
        recovered = []
        name = NAMES[-1]
        for digits, metadata in variants(seqs[name], selected["order"], selected["direction"], selected["seed_policy"]):
            payload, framing = pack(digits, selected["packing"])
            row = inspect_payload(payload)
            assert reconstruct(unpack(payload, framing, selected["packing"]["byte_order"]), metadata) == seqs[name]
            if row.get("decoded_text") == expected[name]:
                recovered.append(row["decoded_text"])
        assert recovered
        records.append({"kind": kind, "training_messages": 8, "withheld_messages": 1,
                        "selected_order": selected["order"], "selected_direction": selected["direction"],
                        "selected_seed_policy": selected["seed_policy"], "selected_packing": selected["packing"],
                        "full_plaintext_recovery": True, "withheld_plaintext_exact_match": True,
                        "reencrypted_symbol_count": sum(map(len, seqs.values())),
                        "plaintext_messages": expected})
    # Independent exhaustive primitive check, all83 seeds and all82 digits.
    count = 0
    for seed in range(83):
        for digit in range(82):
            c = next(x for rank, x in enumerate(q for q in range(83) if q != seed) if rank == digit)
            assert channel_encode([digit], seed) == [c]
            assert channel_decode([c], seed) == [digit]
            count += 1
    return {"primitive_explicit_deleted_alphabet_cases": count, "recovery_cases": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/triangular_decoder_probe.json")
    args = parser.parse_args()
    raw = (ROOT / "data/derived/messages.json").read_bytes()
    data = json.loads(raw)["messages"]
    seqs = {n: data[n]["values"] for n in NAMES}
    result = {"status": "BOUNDED ENUMERATIVE CHANNEL/BYTE DECODER TEST; no Eye plaintext claimed",
              "corpus_sha256": hashlib.sha256(raw).hexdigest(),
              "mechanism": "ordered83 alphabet minus previous symbol gives radix82 digit; then byte packing",
              "controls": controls(), "eye": probe(seqs),
              "limits": ["Numeric and complemented numeric orders only; no arbitrary shuffled alphabet order fitted.",
                         "Four explicit seed/marker policies, two directions, frozen radix/byte blocks and phases only.",
                         "Every tested digit is represented; block-prefix and block-tail widths are explicit framing choices.",
                         "Text candidate means fully printable UTF8, not established language or developer intent.",
                         "Unknown encryption/compression layers and other byte framings remain untested.",
                         "No decoded seed/marker semantics is inferred from a reversible payload channel."]}
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"settings": result["eye"]["frozen_setting_count"],
                      "nine_message_text_candidates": result["eye"]["full_message_set_text_candidate_count"],
                      "recovery_controls": len(result["controls"]["recovery_cases"])}), flush=True)


if __name__ == "__main__":
    main()
