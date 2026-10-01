"""Meaningful checks for decoding, geometry, null boundaries and algebra."""
from __future__ import annotations

import hashlib
import json
import random
import re
import sys
import unittest
from collections import Counter
from pathlib import Path
from itertools import permutations
import struct

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, decode_engine, load, triangles
from corpus import parse_constants, extract_decompilation
from construction import greedy_pack, crc32_bzip2, prefix_trie_counts
from cipher_models import circular_cover, controls, plaintext_memory
from deck_model import actions, encrypt, decrypt
from structure import equality_pattern, lag_counts, markov_no_repeat, stats
from wheel_constraints import audit, equations, control, find_windows, PATTERNS
from headers import unrank, compose, inverse, group, inverse_cyclic_bwt, forward_cyclic_bwt, landmarks
from game_assets import wak_index
from nonlinear_feedback import controls as nonlinear_controls
from deck_orbit_bound import controls as orbit_controls
from mechanism_probe import controls as manifest_controls
from holdswap_search import verify_graph_certificates, eye_specs, spec_pairs


class CorpusTests(unittest.TestCase):
    def test_archived_source_hashes(self):
        manifest = json.loads((ROOT / "data/raw/manifest.json").read_text("utf-8"))
        for source in manifest["sources"]:
            if "sha256" in source:
                self.assertEqual(hashlib.sha256((ROOT / "data/raw" / source["file"]).read_bytes()).hexdigest(), source["sha256"], source["file"])

    def test_synthetic_integer_roundtrip(self):
        rng = random.Random(20261001)
        strings = ["".join(str(rng.randrange(6)) for _ in range(12)) for _ in range(9)]
        lines = []
        for i, text in enumerate(strings):
            n = 0
            for c in text:
                n = 7 * n + int(c) + 1
            n *= 7
            if i:
                lines.append("$num++;")
            lines.append(f"$message[$num][] = [ 0x{n & 0xffffffff:x}, 0x{n >> 32:x} ];")
        self.assertEqual(decode_engine("\n".join(lines)), dict(zip(NAMES, strings)))

    def test_corpus_dimensions_and_alphabet(self):
        data = load()
        self.assertEqual([len(data[n]["values"]) for n in NAMES], [99, 103, 118, 102, 137, 124, 119, 120, 114])
        self.assertEqual({v for m in data.values() for v in m["values"]}, set(range(83)))
        self.assertEqual(sum(len(m["glyphs"]) for m in data.values()), 3108)

    def test_triangle_geometry_and_partial_pair(self):
        self.assertEqual([t["value"] for t in triangles([[2, 0, 1], [0, 3, 2]])], [50, 66])
        self.assertEqual([t["value"] for t in triangles([[2, 0], [0]])], [50])
        with self.assertRaises(ValueError):
            triangles([[2, 0, 1], [0]])

    def test_each_eye_used_once(self):
        for message in load().values():
            coords = [tuple(c) for t in message["trigrams"] for c in t["coordinates"]]
            self.assertEqual(len(coords), len(set(coords)))
            self.assertEqual(set(coords), {(r, c) for r, row in enumerate(message["rows"]) for c in range(len(row))})

    def test_all_storage_boundaries_are_greedy(self):
        constants = parse_constants((ROOT / "data/raw/xkeeper_noita_eyes.php").read_text("utf-8"))
        self.assertEqual(sum(map(len, constants)), 150)
        for message, pairs in zip(load().values(), constants):
            self.assertEqual(greedy_pack(message["rendered_stream"]), pairs)

    def test_decompiled_constants_correspond(self):
        code = extract_decompilation()
        lows = Counter(int(x, 16) for x in re.findall(r"local_50\._0_4_ = (0x[0-9a-f]+);", code))
        pairs = parse_constants((ROOT / "data/raw/xkeeper_noita_eyes.php").read_text("utf-8"))
        self.assertEqual(lows, Counter(lo for group in pairs for lo, hi in group))

    def test_crc_clue_variant_and_byte_order(self):
        self.assertEqual(crc32_bzip2(b"123456789"), 0xfc891918)
        digest = crc32_bzip2(b"lumikki")
        self.assertEqual(digest, 0x7486f6ac)
        self.assertEqual(digest.to_bytes(4, "big"), (0xacf68674).to_bytes(4, "little"))

    def test_marker_stripped_trie(self):
        tree = prefix_trie_counts([m["values"][1:] for m in load().values()])
        self.assertEqual(sum(tree.values()), 918)
        self.assertEqual(sum(v * n for v, n in tree.items()), 37774)


class ContinuedSolveTests(unittest.TestCase):
    def test_factoradic_against_brute_permutations(self):
        for rank, p in enumerate(permutations(range(6))):
            self.assertEqual(unrank(rank), p)
            self.assertEqual(compose(p, inverse(p)), tuple(range(6)))
        self.assertEqual(len(group([unrank(50), unrank(80), unrank(36)])), 8)
        with self.assertRaises(ValueError):
            unrank(720)

    def test_cyclic_bwt_independent_rotation_roundtrip(self):
        rng = random.Random(13583)
        for n in range(1, 30):
            seq = [rng.randrange(5) for _ in range(n)]
            last, row = forward_cyclic_bwt(seq)
            recovered, lf, cycles = inverse_cyclic_bwt(last, row)
            self.assertEqual(recovered, seq)
        recovered, lf, cycles = inverse_cyclic_bwt([3, 0, 0, 1, 1, 3, 4, 2, 2])
        self.assertEqual(recovered, [0, 0, 1, 1, 2, 3, 2, 4, 3])
        self.assertEqual(cycles, 1)

    def test_simple_loop_selector_qualification(self):
        result = landmarks(load())
        self.assertTrue(result["one_clean_record_each"])
        self.assertEqual(result["anchors"], [75, 81, 48])
        self.assertEqual(result["differences"], result["headers"])
        self.assertEqual(len(result["records"]["west4"]["all_gap11_pairs"]), 2)
        self.assertEqual(result["records"]["east4"]["exactly_two_occurrences"], [])
        self.assertTrue(result["phase_signatures"]["phase1_first17_equal"])
        self.assertTrue(result["phase_signatures"]["phase2_first30_equal"])

    def test_wak_reader_synthetic_and_bounds(self):
        name, payload = b"data/a.txt", b"bounded-test"
        first = 16 + 12 + len(name)
        archive = struct.pack("<4I", 0, 1, first, 0) + struct.pack("<3I", first, len(payload), len(name)) + name + payload
        self.assertEqual(wak_index(archive), {"data/a.txt": (first, len(payload))})
        with self.assertRaises(ValueError):
            wak_index(archive[:-1])
        with self.assertRaises(ValueError):
            wak_index(b"short")

    def test_arbitrary_feedback_positive_controls(self):
        result = nonlinear_controls()
        self.assertTrue(result["arbitrary_nonlinear_table_passes"])
        self.assertTrue(result["mixed_label_control_passes"])
        self.assertTrue(result["field101_raw_and_mixed_controls_pass"])

    def test_feedback_certificates_refer_to_actual_corpus(self):
        data = load()
        result = json.loads((ROOT / "results/nonlinear_feedback.json").read_text("utf-8"))
        checked = 0
        for record in result["correspondence_audits"] + result["entry_reset_sensitivity"]:
            cert = record["audit"].get("certificate")
            if not cert:
                continue
            mixed, lag, modulus = record["mixed_ciphertext_coordinates"], record["lag"], record["modulus"]
            nvars = 166 if mixed else 83
            combined = [0] * (nvars + 1)
            for term in cert["terms"]:
                source = term["source"]
                an, ai = source["reference"]
                bn, bi = source["other"]
                a, b = data[an]["values"], data[bn]["values"]
                ap, bp, ac, bc = a[ai - lag], b[bi - lag], a[ai], b[bi]
                self.assertEqual(source["previous_symbols"], [ap, bp])
                self.assertEqual(source["current_symbols"], [ac, bc])
                row = [0] * (nvars + 1)
                if mixed:
                    for index, coefficient in [(ac, 1), (bc, -1), (83 + ap, -1), (83 + bp, 1)]:
                        row[index] = (row[index] + coefficient) % modulus
                else:
                    row[ap] += 1
                    row[bp] -= 1
                    row[-1] = ac - bc
                row = [v % modulus for v in row]
                self.assertEqual(row, term["equation"])
                combined = [(s + term["multiplier"] * v) % modulus for s, v in zip(combined, row)]
            self.assertEqual(combined, cert["linear_combination"])
            if record["audit"]["inconsistent"]:
                self.assertEqual(combined, [0] * nvars + [1])
            else:
                self.assertEqual(sum(v != 0 for v in combined[:-1]), 2)
                self.assertEqual(combined[-1], 0)
            checked += 1
        self.assertGreater(checked, 20)


class StatisticalTests(unittest.TestCase):
    def test_message_boundaries_are_not_transitions(self):
        self.assertEqual(lag_counts([[1, 2], [2, 3]], 1), [0])

    def test_ioc_normalization(self):
        self.assertEqual(stats([0, 0, 1, 1], 2)["ioc"], 1 / 3)
        self.assertAlmostEqual(stats([0, 0, 1, 1], 2)["normalized_ioc"], 2 / 3)

    def test_no_repeat_null(self):
        seq = markov_no_repeat(10000, random.Random(123))
        self.assertTrue(all(a != b for a, b in zip(seq, seq[1:])))
        self.assertEqual(set(seq), set(range(83)))

    def test_circular_cover_against_brute_force(self):
        self.assertEqual(circular_cover([82, 0, 1]), 3)
        rng = random.Random(831026)
        for _ in range(100):
            values = [rng.randrange(83) for _ in range(9)]
            brute = min(max((v - start) % 83 for v in values) + 1 for start in range(83))
            self.assertEqual(circular_cover(values), brute)

    def test_numeric_positive_controls(self):
        self.assertTrue(controls()["feedback_exact_roundtrip"])

    def test_plaintext_memory_control(self):
        rng = random.Random(765)
        prev = 13
        ciphertext = [17]
        for _ in range(200):
            p = rng.randrange(26)
            ciphertext.append((p + 8 * prev + 9) % 83)
            prev = p
        result = plaintext_memory([ciphertext])
        correct_beta = result["all_beta_bounds"][75]
        self.assertLessEqual(correct_beta["minimum_required_alphabet"], 26)


class AlgebraTests(unittest.TestCase):
    def test_holdswap_certificates_reconstruct_corpus_events(self):
        record = json.loads((ROOT / "results/holdswap_search.json").read_text("utf-8"))
        skip = int(record["skip_marker"])
        sequences = {n: m["values"][skip:] for n, m in load().items()}
        training = [s for s in eye_specs() if not (s[0] == "late30" and s[3] == "east5")]
        graph = record["eye_fit"]["orbit_graph"]
        self.assertTrue(verify_graph_certificates(graph, sequences, spec_pairs(training, skip)))
        self.assertEqual(len(graph["cases"]), 83)

    def test_moving_hold_cycle_bound_accepts_actual_decks(self):
        result = orbit_controls()
        self.assertEqual(result["planted_cases"], 138)
        self.assertTrue(result["actual_short_gap_coordinates_verified"])

    def test_deck_orbit_witnesses_refer_to_consecutive_repeats(self):
        record = json.loads((ROOT / "results/deck_orbit_bound.json").read_text("utf-8"))
        corpus = load()
        for policy in record["reading_policies"].values():
            offset = policy["position_offset_to_original"]
            for candidate in policy["candidates"]:
                witnesses = candidate["short_gap_witnesses"] + ([candidate["forbidden_return_witness"]]
                    if "forbidden_return_witness" in candidate else [])
                for witness in witnesses:
                    seq = corpus[witness["message"]]["values"][offset:]
                    previous, current, card = witness["previous"], witness["current"], witness["card"]
                    self.assertEqual(seq[previous], card)
                    self.assertEqual(seq[current], card)
                    self.assertNotIn(card, seq[previous + 1:current])
                    self.assertEqual(current - previous, witness["gap"])
                self.assertEqual(candidate["common_plaintext_coordinate_count_at_least"],
                                 len({w["gap"] for w in candidate["short_gap_witnesses"]}))

    def test_manifest_reader_rejects_malformed_wire_fields(self):
        self.assertEqual(manifest_controls()["malformed_inputs_rejected"], 4)

    def test_wheel_positive_and_negative_controls(self):
        self.assertTrue(control()["actual_mixed_wheel_passes"])
        row = [0] * 83
        row[2], row[5] = 1, -1
        self.assertIn([2, 5], audit([row])["forced_equal_symbol_pairs"])

    def test_collision_certificate_reconstructs_constraint(self):
        sequences = {n: m["values"] for n, m in load().items()}
        rows = equations(find_windows(sequences, PATTERNS["last_group_core"]))
        result = audit(rows)
        self.assertEqual(result["forced_equal_symbol_pairs"], [[26, 58]])
        cert = result["collision_certificate"]
        combined = [sum(m * row[i] for m, row in zip(cert["equation_multipliers_mod83"], rows)) % 83 for i in range(83)]
        expected = [0] * 83
        a, b = cert["forced_equal"]
        expected[a], expected[b] = 1, 82
        self.assertEqual(combined, expected)

    def test_deck_roundtrip_no_doubles_and_isomorphs(self):
        moves = actions()
        text = "REPEATEDPLAINTEXTDOESNOTPROVEACIRCULARWHEEL" * 3
        c = encrypt(text, moves)
        self.assertEqual(decrypt(c, moves), text)
        self.assertTrue(all(a != b for a, b in zip(c, c[1:])))
        deck = list(range(83))
        random.Random(777).shuffle(deck)
        other = encrypt(text, moves, deck)
        self.assertEqual(equality_pattern(c), equality_pattern(other))


if __name__ == "__main__":
    unittest.main()
