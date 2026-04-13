#  SCADA-System mit Raspberry Pi & Siemens S7 (OPC UA)

##  Projektbeschreibung & Ziel

Dieses Projekt realisiert ein einfaches SCADA-ähnliches System im Sinne von Industrie 4.0.

Ein Raspberry Pi fungiert als OPC UA Client und liest Prozessdaten von einer Siemens S7 SPS aus.  
Die Daten werden über eine REST API bereitgestellt und über eine Weboberfläche visualisiert.  
Zusätzlich können Steuerbefehle (z. B. STOP) vom Webfrontend an die SPS gesendet werden.

🎯 Ziel:
- Verbindung zwischen SPS und Webtechnologie herstellen  
- Prozessdaten transparent darstellen  
- einfache Fernsteuerung ermöglichen  
- Industrie-4.0-Prinzipien praktisch umsetzen  

---

##  Kurzanleitung

Verbindung mit Raspberry und TIA Herstellen 
Sicherstellen das die Webseite offen ist
Programm an der Anlage über Start-Taster beginnen 
über Webseite daten abrufen und ANlagen Stop möglich 

##  Setup

Raspberry Pi vorbereiten
sudo apt update
sudo apt install python3-full python3-venv

Virtuelle Umgebung erstellen
python3 -m venv venv
source venv/bin/activate

Abhängigkeiten installieren
pip install flask opcua asyncua

##  Konfiguration

OPC_URL = "opc.tcp://192.168.30.1:4840"

NodeIDs
"Luftdruck_bar": "ns=4;i=7",
"Schwenkarm_Links": "ns=4;i=3",
"Schwenkarm_Rechts": "ns=4;i=4",
"Vakuum_Ein": "ns=4;i=5"
STOP_NODE_ID = 'ns=3;s="ProjektdatenVerteilen"."Stop_Befehl_Web"'

##  Architektur

[SPS S7-1500]
      │
      │ OPC UA
      ▼
[Raspberry Pi]
  ├── OPC UA Client
  ├── Flask Backend (REST API)
  └── Webserver
      │
      ▼
[Browser (Frontend)]
  ├── Anzeige Prozessdaten
  └── Steuerung (STOP)

##  Webseite

C:\Users\Hanne\OneDrive - Rudolf-Diesel-Fachschule - Nürnberg\SoftwareEntwicklung\MTV2B\SmartView_OPC_Lukhas\Webseite.png

##  Team & Lizenz
Projektarbeit im Rahmen der Technikerschule (Mechatronik)

Hannes Schmitt
Lukas Heidler

Dieses Projekt dient ausschließlich zu Lern- und Demonstrationszwecken.
Freie Nutzung für schulische und private Projekte.