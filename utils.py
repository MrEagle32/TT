# Вспомогательное: ELO, JSON. Зачем: Мелкие функции, чтобы не засорять другие файлы.
import json
import os
from datetime import datetime

def calculate_elo(rating1, rating2, actual_score):
    expected1 = 1 / (1 + 10 ** ((rating2 - rating1) / 400))
    k = 32
    new_rating1 = rating1 + k * (actual_score - expected1)
    new_rating2 = rating2 + k * ((1 - actual_score) - (1 - expected1))
    return int(new_rating1), int(new_rating2)

def save_to_json(tournament_name, data):
    filename = f"{tournament_name}.json"
    with open(filename, 'w', encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return filename

def load_from_json(file_path):
    with open(file_path, 'r', encoding="utf-8") as f:
        return json.load(f)