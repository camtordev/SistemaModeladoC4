"""Doble de prueba del servidor de PlantUML para este entorno.

Atiende POST /svg igual que plantuml-server (DiagramResponse.java): si el
código es válido devuelve el SVG; si tiene un error, responde 400 con las
cabeceras X-PlantUML-Diagram-Error y X-PlantUML-Diagram-Error-Line.
Convierte con el plantuml.jar de la misma versión (1.2026.10).
"""

import os
import re
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

JAR = Path(os.environ.get("PLANTUML_JAR", Path(__file__).parent / "plantuml.jar"))


def convertir(codigo: str) -> tuple[int, dict, bytes]:
    proceso = subprocess.run(
        ["java", "-jar", str(JAR), "-tsvg", "-pipe", "-failfast2"],
        check=False,
        input=codigo.encode(),
        capture_output=True,
        timeout=120,
    )
    if proceso.returncode == 0:
        return 200, {"Content-Type": "image/svg+xml"}, proceso.stdout
    texto = proceso.stderr.decode(errors="replace") + proceso.stdout.decode(errors="replace")
    linea = re.search(r"Error line (\d+)", texto)
    return (
        400,
        {
            "X-PlantUML-Diagram-Error": "Syntax Error?",
            "X-PlantUML-Diagram-Error-Line": linea.group(1) if linea else "0",
        },
        proceso.stdout,
    )


class Manejador(BaseHTTPRequestHandler):
    def do_POST(self):
        codigo = self.rfile.read(int(self.headers["Content-Length"])).decode()
        estado, cabeceras, cuerpo = convertir(codigo)
        self.send_response(estado)
        for clave, valor in cabeceras.items():
            self.send_header(clave, valor)
        self.end_headers()
        self.wfile.write(cuerpo)

    def log_message(self, *args):
        pass


def iniciar() -> tuple[ThreadingHTTPServer, str]:
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manejador)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return servidor, f"http://127.0.0.1:{servidor.server_address[1]}"
