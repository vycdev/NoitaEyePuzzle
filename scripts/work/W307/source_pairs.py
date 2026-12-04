"""Try the complete Volume IV sentence and the west/east source counterparts."""

import json
import unicodedata
from dataclasses import dataclass
from pathlib import Path

import trial


SOURCE = "https://noita.wiki.gg/wiki/Lore#Creation_Lore_(Orb_Room_Glyphs)"
QUOTES = {
    "complete-IV": ("VALKUAINEN VALUI LÄNTEEN JA SIITÄ MUODOSTUI KYLMYYS JA JÄÄ", trial.SOURCE[1]),
    "west-east": (trial.SOURCE[0], "KELTUAINEN VALUI ITÄÄN"),
}


def letters(quote):
    return "".join(c for c in unicodedata.normalize("NFC", quote.upper()) if c.isalpha())


PAIRS = {name: tuple(map(letters, pair)) for name, pair in QUOTES.items()}


@dataclass(frozen=True)
class SourceSetting(trial.Setting):
    source_pair: str

    @property
    def code(self):
        return self.source_pair + "/" + super().code

    @property
    def primers(self):
        pair = PAIRS[self.source_pair]
        left, right = pair if self.assignment == "AB" else pair[::-1]
        return {"up": left, "down": right}


MENU = [SourceSetting(s.mechanism, s.assignment, s.sign, s.frame, pair)
        for pair in PAIRS for s in trial.MENU if s.mechanism == "feedback"]


def controls(menu):
    observed = trial.plant_controls(menu)
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    for i, setting in enumerate(menu):
        for plain in (*trial.PLANT_TEXT[i % len(trial.PLANT_TEXT)], trial.ALPHABET + trial.ALPHABET[::-1]):
            panel = trial.make_plant(plain, setting, chart)
            assert all(row["cells_after_primer"] > 0 for row in trial.profile(panel, setting).values())
    return observed


def main():
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 5 —", 1)[1].split("\n### Follow-up", 1)[0].strip()
    primary = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))
    receipt = trial.launch(MENU, "source_pairs", "python3 -B scripts/work/W307/source_pairs.py", protocol,
                           check_plants=controls, extra_code=(Path(__file__).resolve(),))
    assert receipt["null_packets"] == primary["null_packets"]
    receipt["primers"] = PAIRS
    receipt["primer_lengths"] = {name: list(map(len, pair)) for name, pair in PAIRS.items()}
    receipt["public_transcription"] = SOURCE
    for setting in receipt["settings"]:
        setting["both_feedback_activated_panels"] = [name for name, lanes in setting["primer_profile"].items()
                                                      if all(row["cells_after_primer"] for row in lanes.values())]
    trial.write_json(trial.RESULTS / "source_pairs.json", receipt, indent=2)


if __name__ == "__main__":
    main()
