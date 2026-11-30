"""Replay a retained proof after the original research clock expires."""

from unittest.mock import patch

from cp2106_proof import main


if __name__ == "__main__":
    # The archived start time governs generation only. Replay still has the
    # certificate checker's own CPU and wall limits.
    with patch("cp2106_engine.remaining", return_value=900):
        main()
