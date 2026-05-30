# -*- coding: utf-8 -*-
"""Daily weather fetch + risk prediction (cron at 08:00)."""
import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from lib.data_loaders import _fetch_meteo_api
from lib.ml_service import predict
from lib.paths import METEO_DAILY

METEO_DAILY.mkdir(parents=True, exist_ok=True)


def save_daily(weather: dict, risk: str, conf: float, probas: dict):
    with open(METEO_DAILY / "latest_weather.json", "w", encoding="utf-8") as f:
        json.dump(weather, f, ensure_ascii=False, indent=2)
    alert = {
        "date": weather["timestamp"],
        "risk": risk,
        "confidence": conf,
        "probas": probas,
        "weather": weather,
    }
    with open(METEO_DAILY / "last_alert.json", "w", encoding="utf-8") as f:
        json.dump(alert, f, ensure_ascii=False, indent=2)
    hist = METEO_DAILY / "weather_history.csv"
    row = {
        "timestamp": weather["timestamp"],
        "temperature": weather["temperature"],
        "humidite": weather["humidite"],
        "precipitation": weather["precipitation"],
        "vent": weather["vent"],
        "risk_predicted": risk,
        "confidence": conf,
        "prob_faible": probas.get("Faible", 0),
        "prob_moyen": probas.get("Moyen", 0),
        "prob_eleve": probas.get("Élevé", 0),
        "prob_tres_eleve": probas.get("Très élevé", 0),
    }
    df_new = pd.DataFrame([row])
    if hist.exists():
        df = pd.concat([pd.read_csv(hist), df_new], ignore_index=True)
    else:
        df = df_new
    df.to_csv(hist, index=False)


def main():
    print(datetime.now(), "- daily weather task")
    weather = _fetch_meteo_api()
    if not weather:
        print("API unavailable")
        return
    risk, conf, probas = predict(
        weather["temperature"], weather["humidite"],
        weather["precipitation"], weather["vent"],
        mois="Juillet",
    )
    print(f"Risk: {risk} ({conf:.0%})")
    save_daily(weather, risk, conf, probas)


if __name__ == "__main__":
    main()
