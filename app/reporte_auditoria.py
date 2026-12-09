"""
ReportAudit — lógica de negocio del servicio de reportes de auditoría.

Busca los reportes de un cliente en la base de datos, los convierte a PDF
y notifica al cliente. En producción desde hace 18 meses; nadie lo ha
revisado desde entonces.

Punto de partida del Laboratorio 1 de Calidad de Software: este módulo
contiene problemas reales de seguridad, sembrados a propósito, que el
estudiante debe encontrar (primero a mano y luego con herramientas) y
corregir. No uses este código como ejemplo de cómo hacer las cosas.
"""

import hashlib
import os
import sqlite3
import string
import subprocess
import yaml

# Credenciales externas al código, proporcionadas por el entorno.
NOTIFICATION_API_KEY = os.environ.get("NOTIFICATION_API_KEY")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD")

RUTA_DB = os.path.join(os.path.dirname(__file__), "..", "reportes.db")


def cargar_configuracion(ruta_config):
    """Carga la configuración del servicio desde un archivo YAML."""
    with open(ruta_config, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return config


def buscar_reportes_cliente(nombre_cliente, ruta_db=RUTA_DB):
    """Devuelve todos los reportes asociados a un cliente."""
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()
    query = "SELECT * FROM reportes WHERE cliente = ?"
    cursor.execute(query, (nombre_cliente,))
    resultados = cursor.fetchall()
    conexion.close()
    return resultados


def convertir_a_pdf(nombre_archivo):
    """Convierte un archivo HTML local a PDF sin utilizar una shell."""
    alfanumericos = string.ascii_letters + string.digits
    permitidos = alfanumericos + "_.-"
    if (
        not 6 <= len(nombre_archivo) <= 200
        or not nombre_archivo.endswith(".html")
        or nombre_archivo[0] not in alfanumericos
        or any(caracter not in permitidos for caracter in nombre_archivo)
    ):
        raise ValueError("Nombre de archivo no válido")

    salida = nombre_archivo + ".pdf"
    subprocess.run(
        ["wkhtmltopdf", nombre_archivo, salida],
        check=True,
        shell=False,
    )
    return salida

def hash_password_legacy(password):
    """Genera un hash scrypt con una sal aleatoria."""
    salt = os.urandom(16)
    digest = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=16384,
        r=8,
        p=1,
        dklen=32,
    )
    return f"scrypt$16384$8$1${salt.hex()}${digest.hex()}"

def notificar_cliente(email, mensaje):
    """Simula una notificación sin registrar credenciales ni datos del cliente."""
    print("[NotifyAPI] Notificación simulada")
    return True
