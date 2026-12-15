import json
import os
import uuid
from datetime import datetime, timezone
#pika est une bibliothèque Python qui fournit une interface pour interagir avec RabbitMQ,
# Elle permet aux développeurs de créer des applications qui peuvent envoyer et recevoir des messages via RabbitMQ, 
# facilitant ainsi la communication entre différents services ou composants d'une application distribuée.
import pika
from flask import Flask, jsonify, request
from flask_cors import CORS
from pymongo import DESCENDING, MongoClient

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_USER = os.getenv("RABBITMQ_USER", "guest")
RABBITMQ_PASSWORD = os.getenv("RABBITMQ_PASSWORD", "guest")
EXCHANGE = os.getenv("RABBITMQ_EXCHANGE", "emiot")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
MONGO_DB = os.getenv("MONGO_DB", "emiot")

TYPES = {"temperature", "humidity", "air_quality"}

app = Flask(__name__)
CORS(app)
collection = MongoClient(MONGO_URI)[MONGO_DB]["measurements"]


def publish(message: dict):
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASSWORD)
    connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST, credentials=credentials))
    channel = connection.channel()
    channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)
    channel.basic_publish(
        exchange=EXCHANGE,
        # routing_key est une chaîne de caractères utilisée dans les systèmes de messagerie pour déterminer comment un message doit être acheminé à travers les échanges et les files d'attente.
        routing_key="sensor.raw",
        body=json.dumps(message),
        properties=pika.BasicProperties(content_type="application/json", delivery_mode=2),
    )
    connection.close()


@app.get("/api/health")
def health():
    return jsonify(status="ok")

# Cette fct permet de recevoir des événements via une requête POST à l'endpoint /api/events.
@app.post("/api/events")
def post_event():
    event = request.get_json(silent=True)
    if not isinstance(event, dict):
        return jsonify(error="Corps JSON invalide"), 400

    missing = [f for f in ("sensor_id", "type", "value") if f not in event]
    if missing:
        return jsonify(error=f"Champs manquants : {', '.join(missing)}"), 400
    if event["type"] not in TYPES:
        return jsonify(error=f"type doit être l'un de {sorted(TYPES)}"), 400
    if not isinstance(event["value"], (int, float)):
        return jsonify(error="value doit être un nombre"), 400

    message = {
        "event_id": str(uuid.uuid4()),
        "sensor_id": event["sensor_id"],
        "type": event["type"],
        "value": event["value"],
        "unit": event.get("unit", ""),
        "timestamp": event.get("timestamp") or datetime.now(timezone.utc).isoformat(),
    }
    publish(message)
    return jsonify(status="accepted", event_id=message["event_id"]), 202

# cette fct permet de rechercher des documents dans la collection MongoDB en fonction d'une requête donnée.
# Elle prend un dictionnaire query comme argument, qui spécifie les critères de recherche.
# La fonction limite le nombre de résultats retournés à un maximum de 500, 
# et si un paramètre "type" est fourni dans la requête HTTP, il est ajouté à la requête MongoDB.
# Les documents trouvés sont triés par timestamp décroissant et renvoyés sous forme de JSON.
def find(query: dict):
    limit = min(int(request.args.get("limit", 50)), 500)
    if request.args.get("type") in TYPES:
        query["type"] = request.args["type"]
    docs = collection.find(query, {"_id": 0}).sort("timestamp", DESCENDING).limit(limit)
    return jsonify(list(docs))

#cette fct permet de récupérer toutes les mesures stockées dans la base de données MongoDB.
@app.get("/api/measurements")
def get_measurements():
    return find({})

#cette fct permet de récupérer toutes les mesures anormales (anomalies) stockées dans la base de données MongoDB.
@app.get("/api/alerts")
def get_alerts():
    return find({"anomaly": True})