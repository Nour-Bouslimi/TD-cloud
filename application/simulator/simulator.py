import os
import random
import time
from datetime import datetime, timezone

import requests

#c'est l'url de l'API à laquelle le simulateur enverra les événements générés.
# Si la variable d'environnement "API_URL" n'est pas définie, elle prendra la valeur par défaut "http://localhost:5000".
API_URL = os.getenv("API_URL", "http://localhost:5000")
# Ces variables d'environnement permettent de configurer le comportement du simulateur
#count : nombre total d'événements à générer
COUNT = int(os.getenv("COUNT", "6"))
# interval : intervalle de temps (en secondes) entre la génération de chaque événement
INTERVAL = float(os.getenv("INTERVAL", "10"))
#sensors : nombre de capteurs simulés
SENSORS = int(os.getenv("SENSOR_COUNT", "5"))
#anomaly_rate : taux d'anomalie, c'est-à-dire la probabilité qu'un événement généré soit anormal .
ANOMALY_RATE = float(os.getenv("ANOMALY_RATE", "0.1"))

# type : (unité, plage normale, plage anormale possible)
PROFILES = {
    "temperature": ("celsius", (15, 30), (-10, 50)),
    "humidity": ("percent", (30, 70), (0, 100)),
    "air_quality": ("aqi", (0, 100), (0, 300)),
}

# Cette fonction génère un événement aléatoire pour un capteur. 
# Elle choisit un type de capteur au hasard parmi les profils définis,
# puis génère une valeur aléatoire pour ce type de capteur en fonction de la plage normale ou anormale, selon un taux d'anomalie défini.
def generate_event() -> dict:
    type_ = random.choice(list(PROFILES))
    unit, normal, extreme = PROFILES[type_]
    low, high = extreme if random.random() < ANOMALY_RATE else normal
    return {
        "sensor_id": f"sensor-{random.randint(1, SENSORS):03d}",
        "type": type_,
        "value": round(random.uniform(low, high), 1),
        "unit": unit,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main():
    for i in range(COUNT):
        event = generate_event()
        try:
            r = requests.post(f"{API_URL}/api/events", json=event, timeout=5)
            print(f"[{i + 1}/{COUNT}] {r.status_code} {event}", flush=True)
        except requests.RequestException as e:
            print(f"[{i + 1}/{COUNT}] ERREUR {e}", flush=True)
        if i < COUNT - 1:
            time.sleep(INTERVAL)


if __name__ == "__main__":
    main()