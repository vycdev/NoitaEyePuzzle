"""Apply the already frozen one-edit checker to the visible change controls."""

from hashlib import sha256

from edit_screen import run
from settings import GENERATED, read_json, write_json


def main():
    result = run(read_json(GENERATED / "alias_public.json"))
    path = GENERATED / "alias_seal.json"
    write_json(path, result)
    print(f"{result['counts']} in {result['cpu_seconds']:.3f} CPU s")
    print(f"sealed alias {sha256(path.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
