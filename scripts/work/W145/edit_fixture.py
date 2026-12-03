"""Create blinded chart and one-name error repair packets."""

from followup import fresh_plants, plant_metadata, save_fixture
from settings import WINDOWS

DOSE = 36
LENGTH = 44


def edit(plant, index, shared_names):
    original = plant.sources[index]["names"]
    site = next(i for i in range(1, DOSE - 1) if original[i] in original[:i])
    replacement = plant.rng(f"edit/{index}/replacement").choice(sorted(shared_names - {original[site]}))
    return index, site, replacement


def main():
    packets, truth, books = {}, {}, {}
    for plant, checksum in fresh_plants("edit", LENGTH, ["main", "depth", "close"]):
        books[plant.language] = checksum
        traces = [plant.trace(index, f"reset/{index}")[0] for index in range(WINDOWS)]
        names = {name for source in plant.sources for name in source["names"][:DOSE]}
        first, second = plant.rng("edit/windows").sample(range(WINDOWS), 2)
        changes = [edit(plant, index, names) for index in (first, second)]
        metadata = plant_metadata(plant, traces)
        for n in range(3):
            label = plant.label(f"edits/{n}")
            packet, fault = plant.disclose(traces, DOSE, "chart")
            for index, site, replacement in changes[:n]:
                packet["windows"][index]["names"][site] = replacement
            packets[label] = packet
            truth[label] = {**metadata, "dose": DOSE, "fault": fault, "changes": changes[:n]}
    save_fixture("edit", packets, truth, books)


if __name__ == "__main__":
    main()
