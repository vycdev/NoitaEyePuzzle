"""Normalize replayed packet tuples to the sealed JSON format during evaluation."""

import json
from unittest.mock import patch

import cut_control
import lift


def main():
    frozen_generator = cut_control.generate

    def generate_json(seed):
        packets, answers = frozen_generator(seed)
        return json.loads(json.dumps(packets)), answers

    with patch.object(cut_control, "generate", generate_json), patch.object(lift, "PROOFS", cut_control.PROOFS):
        cut_control.reveal()


if __name__ == "__main__":
    main()
