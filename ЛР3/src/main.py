import os

from ui import run

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "workouts.json")


if __name__ == "__main__":
    run(os.path.normpath(DATA_FILE))
