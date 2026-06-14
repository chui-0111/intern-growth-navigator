import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"


def load_json(filename):
    with (DATA_DIR / filename).open("r", encoding="utf-8") as file:
        return json.load(file)


def load_all_data():
    return {
        "interns": load_json("interns.json"),
        "tasks": load_json("tasks.json"),
        "checkins": load_json("checkins.json"),
        "knowledge_base": load_json("knowledge_base.json"),
    }


def build_intern_records():
    data = load_all_data()
    tasks = {item["intern_id"]: item for item in data["tasks"]}
    checkins = {item["intern_id"]: item for item in data["checkins"]}
    return [
        {**intern, **tasks[intern["id"]], **checkins[intern["id"]]}
        for intern in data["interns"]
    ]
