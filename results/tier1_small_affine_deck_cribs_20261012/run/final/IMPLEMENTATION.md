# Implementation note

The initial core controls recovered four new exact keys/fulltexts. Before canonical access, packet preparation rejected its sparse unsupported-character map because the first validator required all four inventory IDs. Root authorized only the sparse-map validator correction; absent entries are accepted exactly when their actual unsupported set is empty, while present entries must match exactly. An intermediate shell replacement stopped before writing source, and its unchanged controls/preparation were preserved. The corrected final source revalidated the same four known controls and three modest sparse-map cases; this is not a new blind suite. No cipher, alphabet, crib, key rule or framing changed. The sole actual run used run/final/ and produced no complete keys. Earlier local epochs remain byte-for-byte; only this final scientific directory and held script are intended for import.

Local prior-epoch raw pins (paths relative to the owned package root):

[
  {
    "local_package_path": "core/CONTROLS.json",
    "bytes": 8154,
    "sha256": "c4ae4e56b8ea7b73fd79c449edcce348176f19642a0bcc7f7281bd351eaea3bc"
  },
  {
    "local_package_path": "core/generated/SOURCE_SNAPSHOT.py",
    "bytes": 11191,
    "sha256": "b9bdd92b39f382984189764a3a72cceb4e17570366f6c2e054935823b05b0cda"
  },
  {
    "local_package_path": "CONTROLS.json",
    "bytes": 8654,
    "sha256": "a5e39baf6ca910b7450e2ee347ba552de4f1ce345ab2152c7e47ce995ab8313b"
  },
  {
    "local_package_path": "generated/SOURCE_SNAPSHOT.py",
    "bytes": 30505,
    "sha256": "b7f7f23ab941942888e9b5cf0a082ec95549456a884a701030b96d5a4a6d40fc"
  },
  {
    "local_package_path": "PREPARATION_STOP.json",
    "bytes": 751,
    "sha256": "79092abd8f7ff99cdf46c58c3a75cdae4cafeb1f95c2a0919a4c9c0e29b64696"
  },
  {
    "local_package_path": "run/CONTROLS.json",
    "bytes": 8654,
    "sha256": "a5e39baf6ca910b7450e2ee347ba552de4f1ce345ab2152c7e47ce995ab8313b"
  },
  {
    "local_package_path": "run/generated/SOURCE_SNAPSHOT.py",
    "bytes": 30505,
    "sha256": "b7f7f23ab941942888e9b5cf0a082ec95549456a884a701030b96d5a4a6d40fc"
  }
]
