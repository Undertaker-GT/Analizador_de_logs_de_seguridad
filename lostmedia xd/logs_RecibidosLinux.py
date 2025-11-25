# logs_RecibidosLinux.py
import socket
import sys
import csv
from datetime import datetime
import os
from dotenv import load_dotenv
import mysql.connector

import os
from dotenv import load_dotenv
import mysql.connector

# Carga variables del archivo .env
# Busca automáticamente el .env más cercano a este archivo/proceso
load_dotenv()

def _bool_env(key: str, default: bool = False) -> bool:
    v = os.getenv(key)
    if v is None:
        return default
    return v.strip().lower() in ("1", "true", "yes", "y", "on")

def _env_or_raise(key: str) -> str:
    v = os.getenv(key)
    if v is None or v.strip() == "":
        raise RuntimeError(f"Falta la variable {key} en tu .env")
    return v

# Lee configuración desde .env (con defaults donde tiene sentido)
CSV_PATH = os.getenv("CSV_PATH", "Logs/logslinux.csv")
HOST = os.getenv("UDP_HOST", "0.0.0.0")
PORT = int(os.getenv("UDP_PORT", "513"))
INSERTAR_EN_BD = _bool_env("WRITE_LOGS_TO_DB", False)

# Config DB tomado del .env
_DB_CONFIG = {
    "host": _env_or_raise("DB_HOST"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": _env_or_raise("DB_USER"),
    "password": os.getenv("DB_PASSWORD", ""),   # puede ser vacío
    "database": _env_or_raise("DB_NAME"),
    # Si usas SSL administrado por el proveedor, podrías añadir:
    # "ssl_disabled": _bool_env("DB_SSL_DISABLED", True),
}

def get_db_connection():
    """
    Retorna una conexión MySQL/MariaDB usando credenciales del .env.
    Lanza una excepción clara si falta alguna variable requerida.
    """
    try:
        return mysql.connector.connect(**_DB_CONFIG)
    except mysql.connector.Error as e:
        # Mensaje más claro para debugging
        raise RuntimeError(f"No se pudo conectar a la BD ({e}) con el host '{_DB_CONFIG['host']}' y base '{_DB_CONFIG['database']}'. Verifica tu .env.")

FACILITIES_CACHE = {}   # id -> (facility, description)
SEVERITIES_CACHE = {}   # id -> (severity, description)

def cargar_catalogos():
    global FACILITIES_CACHE, SEVERITIES_CACHE
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, facility, description FROM facilities")
            FACILITIES_CACHE = {row[0]: (row[1], row[2]) for row in cur.fetchall()}
            cur.execute("SELECT id, severity, description FROM severities")
            SEVERITIES_CACHE = {row[0]: (row[1], row[2]) for row in cur.fetchall()}
    finally:
        conn.close()

# ---------------------------
# Parseo de mensaje
# ---------------------------
def parse_log_message(log_message):
    # Extraer prioridad entre <>
    priority = None
    remaining_message = log_message
    if log_message.startswith('<') and '>' in log_message:
        priority_end = log_message.index('>')
        priority = log_message[1:priority_end]
        remaining_message = log_message[priority_end+1:].strip()

    # Dividir el mensaje en máximo 8 partes
    parts = remaining_message.split(maxsplit=7)
    parts += [None] * (8 - len(parts))  # relleno

    # Para compatibilidad con tu CSV actual:
    rest = ' '.join(parts[8:]) if len(parts) > 8 else None
    return [priority] + parts[:8] + [rest]

def calcular_ids_facility_severity(priority):
    """
    PRI = facility*8 + severity
    Devuelve (facility_id, severity_id) enteros.
    """
    try:
        prio_int = int(priority) if priority is not None else 0
    except ValueError:
        prio_int = 0
    facility_id = prio_int // 8
    severity_id = prio_int % 8
    return facility_id, severity_id

def lookup_desde_cache(facility_id, severity_id):
    """
    Usa los catálogos cargados desde la BD.
    Devuelve:
      (facility_id, facility_name, facility_desc, severity_id, severity_name, severity_desc)
    con valores de respaldo si no se encuentran.
    """
    f_name, f_desc = FACILITIES_CACHE.get(facility_id, (None, None))
    s_name, s_desc = SEVERITIES_CACHE.get(severity_id, (None, None))
    return [
        facility_id if f_name is not None else None, f_name, f_desc,
        severity_id if s_name is not None else None, s_name, s_desc
    ]

# ---------------------------
# Persistencia
# ---------------------------
def asegurar_csv_header():
    import os
    header = [
        "timestamp","ip","port",
        "priority","p0","p1","p2","p3","p4","p5","p6","p7","rest",
        "facility_id","facility","facility_desc",
        "severity_id","severity","severity_desc"
    ]
    existe = os.path.exists(CSV_PATH)
    if not existe:
        os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)
        with open(CSV_PATH, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(header)

def insertar_log_bd(ts, ip, port, priority, parsed_parts, facility_id, severity_id):
    """
    Inserta en tabla logs_linux (opcional).
    Usa INET6_ATON para soportar IPv4/IPv6.
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            sql = """
            INSERT INTO logs_linux
              (ts, src_ip, src_port, pri, facility_id, severity_id,
               header_0, header_1, header_2, header_3, header_4, header_5, header_6, header_7, rest)
            VALUES
              (%s, INET6_ATON(%s), %s, %s, %s, %s,
               %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            # parsed_parts: [priority, p0..p7, rest]
            p = parsed_parts
            args = (
                ts, ip, port, int(priority) if priority is not None and str(priority).isdigit() else None,
                facility_id, severity_id,
                p[1], p[2], p[3], p[4], p[5], p[6], p[7], p[8], p[9]  # p[9] es 'rest'
            )
            cur.execute(sql, args)
        conn.commit()
    finally:
        conn.close()

# ---------------------------
# Servidor UDP
# ---------------------------
def recibir_logs(host, port, max_size=65535):
    cargar_catalogos()          # carga catálogos desde BD al iniciar
    asegurar_csv_header()       # asegura CSV con encabezado

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind((host, port))

        print(f"🔴 Servidor escuchando en {host}:{port}")
        print("🔴 Presiona Ctrl+C para detener...\n")

        while True:
            data, addr = sock.recvfrom(max_size)
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            log_msg = data.decode('utf-8', errors='replace').strip()

            # Parseo
            parsed = parse_log_message(log_msg)      # [priority, p0..p7, rest]
            priority = parsed[0]

            # Cálculo IDs y lookup en BD
            fac_id, sev_id = calcular_ids_facility_severity(priority)
            extras = lookup_desde_cache(fac_id, sev_id)

            # CSV
            with open(CSV_PATH, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    timestamp, addr[0], addr[1],
                    *parsed, *extras
                ])

            # (Opcional) insertar en BD
            if INSERTAR_EN_BD:
                try:
                    insertar_log_bd(timestamp, addr[0], addr[1], priority, parsed,
                                    extras[0], extras[3])   # extras: [fac_id, fac, fdesc, sev_id, sev, sdesc]
                except Exception as e:
                    # no detiene el servidor por error de inserción
                    print(f"⚠️ Error insertando en BD: {e}", file=sys.stderr)

            print(f"📥 [{timestamp}] {addr[0]}:{addr[1]} - {log_msg}")

    except KeyboardInterrupt:
        print("\n🛑 Servidor detenido")
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
    finally:
        try:
            sock.close()
        except:
            pass

if __name__ == '__main__':
    recibir_logs(HOST, PORT)
