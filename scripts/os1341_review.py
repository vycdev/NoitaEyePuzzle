#!/usr/bin/env python3
"""Offline source/diff packet and independent CDX checks; no Eye puzzle inputs."""
import base64
from collections import Counter, defaultdict
from datetime import datetime
import difflib
from email.utils import parsedate_to_datetime
import hashlib
from html.parser import HTMLParser
import importlib.util
import io
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("survey", ROOT / "scripts/os1341_survey.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
CUES = re.compile(r"\beye\w*|glyph|cipher|secret|encrypt|decrypt|alchem|rune|\bkey\b|shuffle|deck|known.plain", re.I)


class Reader(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.visible, self.scripts, self.comments, self.hidden, self.metadata, self.links = [], [], [], [], [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.stack.append(tag)
        if tag in ("meta", "img", "input", "br", "hr", "link", "source", "area", "base", "embed", "wbr"):
            self.stack.pop()
        if tag == "meta":
            self.metadata.append(attrs)
        if "hidden" in attrs or attrs.get("type", "").lower() == "hidden" or re.search(r"display\s*:\s*none|visibility\s*:\s*hidden", attrs.get("style", ""), re.I):
            self.hidden.append({"tag": tag, "attrs": attrs})
        for key in ("href", "src", "data-src"):
            if key in attrs:
                self.links.append(attrs[key])

    def handle_endtag(self, tag):
        if tag in self.stack:
            i = len(self.stack) - self.stack[::-1].index(tag) - 1
            self.stack = self.stack[:i]

    def handle_comment(self, data):
        self.comments.append(data)

    def handle_data(self, data):
        data = data.strip()
        if not data:
            return
        if "script" in self.stack or "style" in self.stack:
            self.scripts.append(data)
        else:
            self.visible.append(data)


def main():
    s.clock("stage3_offline_review", "start")
    manifest = json.loads((s.OUT / "snapshot_manifest.json").read_text())
    selected = json.loads((s.OUT / "snapshot_plan.json").read_text())["selected"]
    packet_dir = s.CACHE / "review"
    packet_dir.mkdir(exist_ok=True)
    reviewed, passages, contents = [], [], {}
    by_key = defaultdict(list)
    for record, planned in zip(manifest["snapshots"], selected):
        index = record["index"]
        result = {"snapshot": index + 1, "url": record["url"], "status": record.get("status"), "body": record["body"]}
        if record.get("status") != 200:
            result["review_status"] = "UNAVAILABLE_CONNECTION_ERROR"
            reviewed.append(result)
            continue
        body = (ROOT / record["body"]["path"]).read_bytes()
        assert s.pin(ROOT / record["body"]["path"]) == record["body"]
        assert len(body) < 2 * 1024 * 1024 and not record["oversize"]
        sha1 = base64.b32encode(hashlib.sha1(body).digest()).decode().rstrip("=")
        assert sha1 == planned["row"]["digest"], (index, "CDX payload digest mismatch")
        headers = {k.lower(): v for k, v in record["headers"].items()}
        stamp = parsedate_to_datetime(headers["memento-datetime"]).strftime("%Y%m%d%H%M%S")
        assert stamp == record["timestamp"]
        result.update(cdx_payload_sha1_matches=True, memento_timestamp_matches=True, content_type=headers.get("content-type"))
        if body.startswith(b"\x89PNG"):
            from PIL import Image
            image = Image.open(io.BytesIO(body))
            image.verify()
            image = Image.open(io.BytesIO(body))
            result.update(kind="image", dimensions=list(image.size), metadata={k: str(v) for k, v in image.info.items()},
                          review_status="PIXEL_REVIEW_REQUIRED")
            reviewed.append(result)
            continue
        text = body.decode("utf-8", errors="strict")
        parser = Reader()
        parser.feed(text)
        # Plain-text responses are retained as complete source strings too.
        visible = parser.visible if "html" in headers.get("content-type", "") or "xml" in headers.get("content-type", "") else text.splitlines()
        cues = [line for line in visible if CUES.search(line)]
        packet = {"snapshot": index + 1, "url": record["url"], "timestamp": record["timestamp"],
                  "visible_text_nodes": visible, "source_comments": parser.comments, "hidden_elements": parser.hidden,
                  "metadata": parser.metadata, "linked_resources": parser.links, "cue_text_nodes": cues,
                  "cue_comments": [line for line in parser.comments if CUES.search(line)],
                  "cue_script_lines": [line for block in parser.scripts for line in block.splitlines() if CUES.search(line)]}
        output = packet_dir / f"snapshot_{index+1:02d}.json"
        s.dump(output, packet)
        normalized_nodes = [re.sub(r"\s+", " ", line).strip() for line in visible]
        contents[index] = {"source": text.splitlines(), "visible": normalized_nodes, "comments": parser.comments, "metadata": parser.metadata}
        by_key[planned["flag"]["urlkey"]].append((record["timestamp"], index))
        result.update(kind="text", text_nodes=len(visible), comments=len(parser.comments), hidden_elements=len(parser.hidden),
                      metadata_entries=len(parser.metadata), linked_resources=len(parser.links), cue_nodes=len(cues),
                      packet=s.pin(output), review_status="SOURCE_PACKET_READY")
        reviewed.append(result)
        for channel, strings in (("visible_text", visible), ("source_comment", parser.comments)):
            for n, line in enumerate(strings):
                if len(line) >= 98 or CUES.search(line):
                    passages.append({"snapshot": index + 1, "timestamp": record["timestamp"], "url": record["url"],
                                     "channel": channel, "node": n, "verbatim_string": line,
                                     "status": "SOURCE_PASSAGE_FOR_TRIAGE_NOT_IDENTIFIED_EYE_PLAINTEXT",
                                     "normalisation": "HTML entities decoded; source text-node boundaries retained, outer whitespace stripped; raw bytes separately pinned"})
    diffs = []
    for key, records in by_key.items():
        records.sort()
        for (before_stamp, before), (after_stamp, after) in zip(records, records[1:]):
            a, b = contents[before], contents[after]
            paths = {}
            for channel in ("source", "visible", "comments"):
                diff = "\n".join(difflib.unified_diff(a[channel], b[channel], fromfile=before_stamp, tofile=after_stamp, lineterm=""))
                path = packet_dir / f"diff_{before+1:02d}_{after+1:02d}_{channel}.txt"
                path.write_text(diff + "\n")
                paths[channel] = s.pin(path)
            diffs.append({"before_snapshot": before+1, "after_snapshot": after+1, "urlkey": key,
                          "visible_identical": a["visible"] == b["visible"], "comments_identical": a["comments"] == b["comments"], "diffs": paths})
    s.dump(packet_dir / "passage_triage.json", passages)
    s.dump(s.OUT / "source_review_manifest.json", {"snapshots": reviewed, "diff_pairs": diffs,
                "passage_triage": s.pin(packet_dir / "passage_triage.json"), "long_or_keyword_source_strings": len(passages),
                "counts": dict(Counter(r["review_status"] for r in reviewed)),
                "interpretation": "Ordinary source prose is retained verbatim in ignored packets for review; none is automatically an Eye crib/key. Human/model source review verdict is separate."})
    print("REVIEW_COUNTS", Counter(r["review_status"] for r in reviewed), "DIFF_PAIRS", len(diffs), "PASSAGES", len(passages))
    for record in reviewed:
        if record.get("kind") == "text":
            packet = json.loads((ROOT / record["packet"]["path"]).read_text())
            print("SNAPSHOT", record["snapshot"], "nodes", record["text_nodes"], "comments", record["comments"], "hidden", record["hidden_elements"], "cues", record["cue_nodes"], packet["url"])
            for line in packet["cue_text_nodes"]:
                print("CUE", line[:450])
            for line in packet["cue_comments"]:
                print("COMMENT_CUE", line[:250])
    s.clock("stage3_offline_review", "checkpoint", successful=sum(r.get("status") == 200 for r in reviewed), diff_pairs=len(diffs), source_strings=len(passages))


if __name__ == "__main__":
    main()
