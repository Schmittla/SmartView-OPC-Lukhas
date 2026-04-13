# ============================================================
# main.py
# Backend für Projektarbeit (Raspberry Pi + S7 OPC UA)
# Subscription-Version statt Polling
# ============================================================

from flask import Flask, jsonify, render_template
from opcua import Client, ua
import threading
import time
import datetime
import os


# ============================================================
# KONFIGURATION
# ============================================================

OPC_URL = "opc.tcp://192.168.30.1:4840"

TAGS = {
    "Luftdruck_bar": "ns=4;i=7",
    "Schwenkarm_Links": "ns=4;i=3",
    "Schwenkarm_Rechts": "ns=4;i=4",
    "Vakuum_Ein": "ns=4;i=5"
}

STOP_NODE_ID = 'ns=3;s="ProjektdatenVerteilen"."Stop_Befehl_Web"'

# Abtastrate / Publishing Interval der Subscription in ms
SUBSCRIPTION_INTERVAL = 500

# CSV-Datei im Backend-Ordner
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "log.csv")


# ============================================================
# GLOBAL
# ============================================================

tag_values = {}
opc_connected = False
last_values = {}
nodeid_to_name = {}


# ============================================================
# SUBSCRIPTION HANDLER
# ============================================================

class SubHandler:
    """
    Reagiert automatisch auf Wertänderungen aus der SPS.
    """

    def datachange_notification(self, node, val, data):
        try:
            node_id = node.nodeid.to_string()

            # Anzeigenamen zum Node finden
            name = nodeid_to_name.get(node_id, node_id)

            # Nur bei Änderung speichern
            if name not in last_values or last_values[name] != val:
                print(f"{name} geändert: {val}")

                tag_values[name] = val
                last_values[name] = val

                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                with open(LOG_FILE, "a", encoding="utf-8") as f:
                    f.write(f"{timestamp},{name},{val}\n")

        except Exception as e:
            print(f"Fehler im Subscription-Handler: {e}")


# ============================================================
# OPC UA BACKGROUND THREAD
# ============================================================

def opcua_worker():
    global opc_connected, nodeid_to_name

    while True:
        try:
            print("Verbinde mit OPC UA Server...")

            client = Client(OPC_URL)
            client.connect()

            print("OPC UA verbunden ✅")
            opc_connected = True

            # Nodes aufbauen
            nodes = {}
            nodeid_to_name = {}

            for name, nodeid in TAGS.items():
                node = client.get_node(nodeid)
                nodes[name] = node
                nodeid_to_name[node.nodeid.to_string()] = name

                # Anfangswert einmal direkt lesen, damit Web nicht leer startet
                try:
                    value = node.get_value()
                    tag_values[name] = value
                    last_values[name] = value
                    print(f"Startwert {name}: {value}")
                except Exception as e:
                    print(f"Fehler beim Initiallesen von {name}: {e}")

            # Subscription erstellen
            handler = SubHandler()
            subscription = client.create_subscription(SUBSCRIPTION_INTERVAL, handler)

            # Alle Nodes abonnieren
            handles = []
            for name, node in nodes.items():
                handle = subscription.subscribe_data_change(node)
                handles.append(handle)
                print(f"Subscription aktiv für {name}")

            # Verbindung am Leben halten
            while True:
                time.sleep(1)

        except Exception as e:
            print("OPC Verbindung verloren ❌:", e)
            opc_connected = False
            time.sleep(5)


# ============================================================
# SCHREIBEN (STOP BUTTON)
# ============================================================

def write_bool_pulse(node_id):
    try:
        client = Client(OPC_URL)
        client.connect()

        node = client.get_node(node_id)

        node.set_value(
            ua.DataValue(
                ua.Variant(True, ua.VariantType.Boolean)
            )
        )
        print("STOP -> TRUE geschrieben")

        time.sleep(2.0)

        node.set_value(
            ua.DataValue(
                ua.Variant(False, ua.VariantType.Boolean)
            )
        )
        print("STOP -> FALSE geschrieben")

        client.disconnect()

        return True, "STOP gesendet"

    except Exception as e:
        print("Fehler beim Schreiben:", e)
        return False, str(e)


# ============================================================
# FLASK SERVER
# ============================================================

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/tags")
def get_tags():
    return jsonify({
        "opc_connected": opc_connected,
        "values": tag_values
    })


@app.route("/api/tags/<name>")
def get_single_tag(name):
    if name in tag_values:
        return jsonify({
            "name": name,
            "value": tag_values[name]
        })
    return jsonify({"error": "Tag nicht gefunden"}), 404


@app.route("/api/stop", methods=["POST"])
def stop_machine():
    success, message = write_bool_pulse(STOP_NODE_ID)

    if success:
        return jsonify({
            "status": "ok",
            "message": message
        })

    return jsonify({
        "status": "error",
        "message": message
    }), 500


# ============================================================
# START
# ============================================================

if __name__ == "__main__":
    threading.Thread(target=opcua_worker, daemon=True).start()

    print("Webserver startet...")

    app.run(host="0.0.0.0", port=5000, debug=False)