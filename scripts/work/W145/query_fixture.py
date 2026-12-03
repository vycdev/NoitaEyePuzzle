"""Generate fresh short disclosures for selecting one additional transition."""

from followup import fresh_plants, plant_metadata, save_fixture
from settings import WINDOWS

DOSE = 20
LENGTH = 28


def main():
    public, omitted, books = {}, {}, {}
    previous = ["main", "depth", "close", "edit", "atlas", "alias"]
    for plant, checksum in fresh_plants("query", LENGTH, previous):
        books[plant.language] = checksum
        trails = [plant.trace(i, f"reset/{i}")[0] for i in range(WINDOWS)]
        packet, fault = plant.disclose(trails, DOSE, "chart")
        label = plant.label("packet")
        public[label] = packet
        omitted[label] = {**plant_metadata(plant, trails), "dose": DOSE, "fault": fault}
    save_fixture("query", public, omitted, books)


if __name__ == "__main__":
    main()
