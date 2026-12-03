"""Generate the fresh paired disclosure-depth cohort."""

from followup import fresh_plants, plant_metadata, save_fixture
from settings import WINDOWS

DOSES = (20, 24, 28, 32, 36, 40)


def main():
    packets, truth, books = {}, {}, {}
    for plant, checksum in fresh_plants("depth", 48, ["main"]):
        books[plant.language] = checksum
        traces = [plant.trace(index, f"reset/{index}")[0] for index in range(WINDOWS)]
        metadata = plant_metadata(plant, traces)
        for dose in DOSES:
            role = f"dose/{dose}"
            label = plant.label(role)
            packet, fault = plant.disclose(traces, dose, role)
            packets[label] = packet
            truth[label] = {**metadata, "dose": dose, "fault": fault}
    save_fixture("depth", packets, truth, books)


if __name__ == "__main__":
    main()
