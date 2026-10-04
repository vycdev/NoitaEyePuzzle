"""SOURCE DRAFT: pure first-eight input for a fixed-B multiplier certificate.

No input opening, CLI, stage admission, import-time numerical work, or graph
construction occurs here. A future separately admitted driver must consume its
own exclusive STARTED before obtaining or supplying the raw byte envelope.
The whole-envelope hash includes actual ninth raw bytes; only header plus the
first eight LF-terminated physical records enter UTF8/CSV/integer decoding.
"""
import csv
import hashlib
import io

PARENT_SOURCE = 'scratch/actual_eye_pair_boolean_independent.py'
PARENT_SOURCE_SHA256 = '1c3f2434392124982397d33e8ba8b675064ae286783f694270e41a9b445607e6'
RETAINED_PARENT_FUNCTIONS = ('require', 'sha', 'actual_prefix')
RAW = 'data/raw/ngraham_trigrams.csv'
RAW_SHA = '2388d9ba8e62a144f12a6fd9eb3a8ca5fcb94f709a57c9256be73c3cd1d05cd4'
RAW_BYTES = 3714
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4')
CSV_NAMES = ('East 1', 'West 1', 'East 2', 'West 2', 'East 3', 'West 3', 'East 4', 'West 4')
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119)
N = 83
BODY_EVENTS = 914
POSTFIRST_EDGES = 906
MESSAGE_RESETS = 8
EDGE_FIELDS = ('message_ordinal', 'message_name', 'previous_event_index',
               'current_event_index', 'previous_label', 'current_label')
SCOPE = {
    'caller_requires_fresh_exclusive_STARTED_before_input_IO': True,
    'this_adapter_opens_or_reads_no_file': True,
    'whole_envelope_hash_includes_actual_ninth_raw_bytes': True,
    'actual_ninth_UTF8_CSV_integer_decode': False,
    'first_marker_retained_as_text_and_omitted_from_body': True,
    'separate_common_reset_per_body_no_marker_emission': True,
    'edges_only_i_1_through_L_minus_1': True,
    'cross_message_or_wraparound_edges': False,
    'codebook_rank_or_plaintext_assignment': False,
    'all_nine_Eye_messages_solved': False,
}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(blob):
    require(type(blob) is bytes, 'owned immutable bytes')
    return hashlib.sha256(blob).hexdigest()


def actual_prefix(blob):
    """Physical byte isolation before any UTF8/CSV/integer decoding."""
    require(type(blob) is bytes and len(blob) == RAW_BYTES and sha(blob) == RAW_SHA,
            'fixed complete raw envelope, includes opaque ninth raw bytes')
    end = 0
    for _ in range(9):
        at = blob.find(b'\n', end)
        require(at >= end, 'header plus eight complete physical LF records')
        end = at + 1
    prefix = blob[:end]
    require(end < len(blob), 'unselected raw suffix remains opaque')
    selected = prefix.decode('utf-8', errors='strict')
    rows = list(csv.reader(io.StringIO(selected, newline=''), strict=True))
    require(len(rows) == 9 and rows[0][:2] == ['#', 'Pos'], 'selected header and eight record identities')
    cipher, records = {}, []
    for ordinal, (row, raw_name, name, length) in enumerate(zip(rows[1:], CSV_NAMES, NAMES, LENGTHS)):
        require(len(row) >= 3 and row[0] == str(ordinal) and row[1] == raw_name,
                'explicit first-eight row ID/name/order')
        values = list(row[2:])
        while values and values[-1] == '':
            values.pop()
        require(len(values) == length + 1 and all(type(v) is str and v.isascii() and v.isdecimal() and
                (v == '0' or not v.startswith('0')) for v in values),
                'one marker plus exact body count; no interior blanks/sign/space/fraction')
        marker = values[0]
        numbers = [int(v) for v in values[1:]]
        require(all(0 <= value < N for value in numbers), 'selected numeral labels within full deck')
        body = numbers
        require(len(body) == length and all(a != b for a, b in zip(body, body[1:])), 'strip one marker and body premise')
        cipher[name] = body
        records.append({'ordinal': ordinal, 'record_name': raw_name, 'name': name,
                        'first_marker_as_text': marker, 'body_length': length})
    require(sum(map(len, cipher.values())) == 914, 'exact first-eight event total')
    return cipher, {'prefix_byte_length': len(prefix), 'prefix_sha256': sha(prefix),
                    'decoded_records': 9, 'records': records,
                    'whole_envelope_bytes': RAW_BYTES, 'whole_envelope_sha256': RAW_SHA,
                    'whole_envelope_includes_actual_ninth_raw_bytes': True,
                    'actual_ninth_UTF8_CSV_integer_decode': False}


def first_eight_edge_input(blob):
    """Pure projection; callers must already have consumed their new stage marker.

    Body event zero is the first observed emission after the textual marker.
    Edge rows preserve every consecutive body pair, including multiplicity,
    in canonical message order. No adjacency edge crosses a message reset.
    This input projection neither chooses nor applies a fixed-B action clock.
    """
    cipher, receipt = actual_prefix(blob)
    bodies = tuple((name, tuple(cipher[name])) for name in NAMES)
    edges = tuple((ordinal, name, index-1, index, body[index-1], body[index])
                  for ordinal, (name, body) in enumerate(bodies)
                  for index in range(1, len(body)))
    require(sum(len(body) for _, body in bodies) == BODY_EVENTS,
            'all admitted body events retained')
    require(len(edges) == POSTFIRST_EDGES == BODY_EVENTS-MESSAGE_RESETS,
            'only post-first within-body edges; no reset/crop/extra event')
    return {'schema': 'multiplier-edge-first-eight-input-draft-v1',
            'body_rows': bodies, 'edge_fields': EDGE_FIELDS, 'edges': edges,
            'input_receipt': receipt, 'scope': dict(SCOPE)}
