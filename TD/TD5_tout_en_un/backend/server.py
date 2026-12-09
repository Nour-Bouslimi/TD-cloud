from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

cpt = 0


@app.route("/")
@app.route("/api/")
def index():
    return "Hello, ceci est un compteur. Routes disponibles : /cpt, /incr, /decr"


@app.route("/cpt")
@app.route("/api/cpt")
def get_cpt():
    return jsonify(cpt=cpt)


@app.route("/incr", methods=["GET", "POST"])
@app.route("/api/incr", methods=["GET", "POST"])
def incr():
    global cpt
    cpt += 1
    return jsonify(cpt=cpt)


@app.route("/decr", methods=["GET", "POST"])
@app.route("/api/decr", methods=["GET", "POST"])
def decr():
    global cpt
    cpt -= 1
    return jsonify(cpt=cpt)