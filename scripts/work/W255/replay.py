"""Independent direct-index encoder for the W255 literal settings."""


def direct_rank(pitches, index, stop):
    """Rank the source slot among present slots, breaking ties by source index."""
    earlier_lower = sum(pitches[j] <= pitches[index] for j in range(index))
    later_lower = sum(pitches[j] < pitches[index] for j in range(index + 1, stop))
    return earlier_lower + later_lower


def encode(text, frames, name, setting, chart, alphabet, melodies):
    """Scatter masked plaintext cells into their emission slots."""
    raw_frame, indicator = frames
    prefix = [raw_frame]
    if setting.indicator:
        prefix.append(indicator)
    encoded = prefix + [None] * len(text)
    initial = int(setting.west_b and name.startswith("west"))
    for cell, char in enumerate(text):
        block_start = cell - cell % 5
        local = cell % 5
        present = min(5, len(text) - block_start)
        notes = melodies[(initial + block_start // 5) % 2]
        emitted = local
        if setting.route:
            emitted = direct_rank(notes, local, present)
        label = chart[(alphabet.index(char) + setting.sign * notes[local]) % 83]
        absolute = len(prefix) + block_start + emitted
        assert encoded[absolute] is None
        encoded[absolute] = label
    assert None not in encoded
    return encoded
