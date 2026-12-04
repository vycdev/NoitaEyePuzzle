"""Map the archived east5 panel key to E5 without changing the frozen frames."""

import json

import frames


def eye_frames(ninth=False):
    first, second = frames.eye_frames(ninth=False)
    if not ninth:
        return first, second
    jpath, cpath = list(frames.PINS)[-2:]
    raw_json, raw_csv = [frames.read_pinned(frames.ROOT / path, frames.PINS[path])
                         for path in (jpath, cpath)]
    archived = json.loads(raw_json)
    archived["messages"]["E5"] = archived["messages"].pop("east5")
    header, *_ = raw_csv.splitlines()
    if header.split(b",", 1)[0] != b"message":
        raise ValueError("CSV message column is no longer first")
    rows = (b"E5," + row[len(b"east5,"):] if row.startswith(b"east5,") else row
            for row in raw_csv.splitlines(keepends=True))
    left, right = frames.ninth_frames(json.dumps(archived).encode(), b"".join(rows))
    if left != right or tuple(map(len, left[2])) != frames.LENGTHS[8:]:
        raise ValueError("Archived east5 data do not reproduce the agreed E5 frame")
    return frames.combine(first, left), frames.combine(second, right)
