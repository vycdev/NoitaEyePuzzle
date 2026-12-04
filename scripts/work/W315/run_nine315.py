"""Launch the same frozen all-nine search using the archived E5 label."""

from continuation315 import eye_frames
from frames import SOURCE
from native import pin
from recover315 import load_driver, nine_driver


def main():
    driver = load_driver()
    driver.eye_frames = eye_frames
    save = driver.save

    def record_reader(path, data):
        if path.name == "nine.json":
            data["ninth_reader_pins"] = {name: pin(SOURCE / name)
                                         for name in ("continuation315.py", "run_nine315.py")}
        save(path, data)

    driver.save = record_reader
    nine_driver(driver)


if __name__ == "__main__":
    main()
