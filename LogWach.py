#Instalar python 3.11.8: https://www.python.org/downloads/release/python-3118/
#Instalar con este comando
#pip install numpy pandas tensorflow scikit-learn flask reportlab mysql-connector-python python-dotenv bcrypt sqlalchemy
#TRUNCATE TABLE nombre_tabla;

import os
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow import keras
from sklearn.preprocessing import StandardScaler
from collections import Counter
from keras.models import load_model
from flask import Flask, render_template, jsonify, Blueprint, request
from flask import make_response
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import io
import mysql.connector
from dotenv import load_dotenv
from flask import session, redirect, url_for, flash
from functools import wraps
import bcrypt
import mysql.connector
from datetime import datetime
from sqlalchemy import create_engine
from playwright.sync_api import sync_playwright
from PyPDF2 import PdfMerger
from datetime import timedelta


app = Flask(__name__, static_folder='static', template_folder='templates')

# Tiempo de vida de la sesión: no persistente y expira si cierran navegador
app.permanent_session_lifetime = timedelta(minutes=30)


# =====================================================================================
# FUNCIÓN PARA IMPRIMIR UNA PÁGINA WEB COMO PDF (usa Chromium / Playwright)
# =====================================================================================
from playwright.sync_api import sync_playwright

def imprimir_a_pdf(url, salida_pdf="pagina.pdf"):
    """
    Abre una URL con Chromium y la imprime a PDF.
    Equivale a usar 'Imprimir -> Guardar como PDF' en el navegador.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print(f"🌐 Cargando página: {url}")
        page.goto(url, wait_until="networkidle")

        page.pdf(
            path=salida_pdf,
            format="A4",
            print_background=True,
            margin={"top": "10mm", "bottom": "10mm", "left": "10mm", "right": "10mm"}
        )

        browser.close()
        print(f"✅ PDF generado: {salida_pdf}")


#--------------------------------------------------------------------------------------------------------------
# Cargar variables de entorno
#--------------------------------------------------------------------------------------------------------------
load_dotenv()
app.secret_key = os.getenv("SECRET_KEY")

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
            port=int(os.getenv("DB_PORT", 3306))
        )
        return connection
    except mysql.connector.Error as e:
        print(f"Error conectando a la base de datos: {e}")
        return None
"""""
# Función para probar la conexión (en caso de haber un problema con la BD utilizar este codigo para ver que pedo esta pasando, si realmente hay conexion o peto)
def test_db_connection():
    conn = get_db_connection()
    if conn:
        print("✅ Conexión a la base de datos exitosa")
        conn.close()
        return True
    else:
        print("❌ Error al conectar a la base de datos")
        return False

# Probar la conexión al iniciar la aplicación
test_db_connection()
""

"""
############################################
# Código para Windows (original de app.txt)
############################################

windows_bp = Blueprint('windows_bp', __name__, url_prefix='/windows')

# Cargar los datos de entrenamiento para Windows
# ============================
# Datos de entrenamiento (Windows) desde MySQL
# Tablas: logsaltos, logsmedios, logsbajos
# ============================
def get_sqlalchemy_engine():
    user = os.getenv("DB_USER")
    pwd = os.getenv("DB_PASSWORD")
    host = os.getenv("DB_HOST")
    port = os.getenv("DB_PORT", "3306")
    db   = os.getenv("DB_NAME")
    # mysql-connector-python está instalado; usa el driver 'mysql+mysqlconnector'
    uri = f"mysql+mysqlconnector://{user}:{pwd}@{host}:{port}/{db}"
    return create_engine(uri)

engine = get_sqlalchemy_engine()

# Lee solo las columnas que el modelo necesita
query_altos  = "SELECT evento_id, apariciones, clasificacion FROM logsaltos"
query_medios = "SELECT evento_id, apariciones, clasificacion FROM logsmedios"
query_bajos  = "SELECT evento_id, apariciones, clasificacion FROM logsbajos"

df_LA = pd.read_sql(query_altos,  con=engine)
df_LM = pd.read_sql(query_medios, con=engine)
df_LB = pd.read_sql(query_bajos,  con=engine)

# Limpieza/Tipado por seguridad (nulls, tipos y rangos)
for df in (df_LA, df_LM, df_LB):
    df = df.dropna(subset=["evento_id", "apariciones", "clasificacion"])
    df["evento_id"]    = pd.to_numeric(df["evento_id"], errors="coerce").fillna(0).astype(np.float32)
    df["apariciones"]  = pd.to_numeric(df["apariciones"], errors="coerce").fillna(0).astype(np.float32)
    # La salida del modelo es sigmoide; 'clasificacion' debe ser 0/1
    df["clasificacion"] = pd.to_numeric(df["clasificacion"], errors="coerce").fillna(0).clip(0,1).astype(np.float32)

# Capturar datos (mismos nombres lógicos que usabas con Excel)
C_ERROR_LA         = df_LA["evento_id"].to_numpy(dtype=np.float32)
C_APARICIONES_LA   = df_LA["apariciones"].to_numpy(dtype=np.float32)
C_CLASIFICACION_LA = df_LA["clasificacion"].to_numpy(dtype=np.float32)

C_ERROR_LM         = df_LM["evento_id"].to_numpy(dtype=np.float32)
C_APARICIONES_LM   = df_LM["apariciones"].to_numpy(dtype=np.float32)
C_CLASIFICACION_LM = df_LM["clasificacion"].to_numpy(dtype=np.float32)

C_ERROR_LB         = df_LB["evento_id"].to_numpy(dtype=np.float32)
C_APARICIONES_LB   = df_LB["apariciones"].to_numpy(dtype=np.float32)
C_CLASIFICACION_LB = df_LB["clasificacion"].to_numpy(dtype=np.float32)

# Normalizar entradas (idéntico a antes)
DatosdeEntrada_LA = np.array([C_ERROR_LA, C_APARICIONES_LA], dtype=np.float32).T
scaler_LA = StandardScaler()
DatosdeEntrada_LA = scaler_LA.fit_transform(DatosdeEntrada_LA)
DatosdeSalida_LA  = np.array(C_CLASIFICACION_LA, dtype=np.float32)

DatosdeEntrada_LM = np.array([C_ERROR_LM, C_APARICIONES_LM], dtype=np.float32).T
scaler_LM = StandardScaler()
DatosdeEntrada_LM = scaler_LM.fit_transform(DatosdeEntrada_LM)
DatosdeSalida_LM  = np.array(C_CLASIFICACION_LM, dtype=np.float32)

DatosdeEntrada_LB = np.array([C_ERROR_LB, C_APARICIONES_LB], dtype=np.float32).T
scaler_LB = StandardScaler()
DatosdeEntrada_LB = scaler_LB.fit_transform(DatosdeEntrada_LB)
DatosdeSalida_LB  = np.array(C_CLASIFICACION_LB, dtype=np.float32)


# Función para entrenar y guardar modelos Windows
def train_models():
    print("Entrenando Modelo LA")
    modelo1.fit(DatosdeEntrada_LA, DatosdeSalida_LA, epochs=1000, verbose=False)
    
    print("Entrenando Modelo LM")
    modelo2.fit(DatosdeEntrada_LM, DatosdeSalida_LM, epochs=500, verbose=False)
    
    print("Entrenando Modelo LB")
    modelo3.fit(DatosdeEntrada_LB, DatosdeSalida_LB, epochs=2000, verbose=False)
    
    modelo1.save("ModelosEntrenados/modelo_LA.keras")
    modelo2.save("ModelosEntrenados/modelo_LM.keras")
    modelo3.save("ModelosEntrenados/modelo_LB.keras")
    print("Modelos guardados correctamente.")

# Arquitectura del modelo
def create_model():
    model = keras.Sequential([
        keras.layers.Dense(units=200, input_shape=[2], activation='relu'),
        keras.layers.Dense(units=80, activation='relu'),
        keras.layers.Dense(units=80, activation='relu'),
        keras.layers.Dense(units=1, activation='sigmoid')
    ])
    model.compile(
        optimizer=keras.optimizers.Adam(0.01),
        loss='binary_crossentropy',
        metrics=['accuracy']
    )
    return model

# Inicializar modelos Windows
modelo1 = create_model()
modelo2 = create_model()
modelo3 = create_model()

# Verificar si existen modelos guardados y cargarlos; de lo contrario, entrenarlos
if (os.path.exists("ModelosEntrenados/modelo_LA.keras") and 
    os.path.exists("ModelosEntrenados/modelo_LM.keras") and 
    os.path.exists("ModelosEntrenados/modelo_LB.keras")):
    print("Cargando modelos guardados...")
    try:
        modelo1 = load_model("ModelosEntrenados/modelo_LA.keras")
        modelo2 = load_model("ModelosEntrenados/modelo_LM.keras")
        modelo3 = load_model("ModelosEntrenados/modelo_LB.keras")
    except Exception as e:
        print(f"Error al cargar modelos: {e}")
        print("Entrenando modelos desde cero...")
        train_models()
else:
    print("No se encontraron modelos guardados, entrenando nuevamente...")
    train_models()

# Definición de los conjuntos de errores para Windows
errores_LA = {
    1102, 1108, 4615, 4625, 4652, 4653, 4654, 4671, 4701, 4710,
    4725, 4744, 4745, 4746, 4747, 4748, 4749, 4750, 4751, 4752,
    4753, 4759, 4760, 4761, 4762, 4763, 4766, 4771, 4772, 4773,
    4777, 4820, 4821, 4822, 4823, 4824, 4825, 4868, 4870, 4888,
    4960, 4961, 4962, 4976, 4977, 4978, 4983, 4984, 5029, 5030,
    5031, 5032, 5035, 5037, 5057, 5060, 5071, 5146, 5147, 5150,
    5151, 5152, 5153, 5155, 5157, 5159, 5453, 5457, 5459, 5461,
    5462, 5472, 5474, 5477, 5480, 5483, 5484, 5485, 6145, 6273,
    6279, 6401, 6408, 6418, 6420
}

errores_LM = {
    1101, 4612, 4621, 4660, 4667, 4693, 4694, 4695, 4699, 4705,
    4707, 4714, 4715, 4718, 4719, 4723, 4724, 4726, 4729, 4730,
    4733, 4734, 4740, 4743, 4757, 4758, 4767, 4782, 4786, 4788,
    4789, 4792, 4793, 4794, 4797, 4800, 4801, 4817, 4830, 4866,
    4885, 4896, 4902, 4906, 4907, 4912, 4929, 4937, 4948, 5042,
    5045, 5048, 5049, 5138, 5141, 5144, 5889, 6276, 6280, 8191
}

errores_LB = {
    1100, 1104, 1105, 4608, 4609, 4610, 4611, 4614, 4616, 4618,
    4622, 4624, 4626, 4627, 4634, 4646, 4647, 4648, 4649, 4650,
    4651, 4655, 4656, 4657, 4658, 4659, 4661, 4662, 4663, 4664,
    4665, 4666, 4668, 4670, 4672, 4673, 4674, 4675, 4688, 4689,
    4690, 4691, 4692, 4696, 4697, 4698, 4700, 4702, 4703, 4704,
    4706, 4709, 4711, 4712, 4713, 4716, 4717, 4720, 4722, 4727,
    4728, 4731, 4732, 4735, 4737, 4738, 4739, 4741, 4742, 4754,
    4755, 4756, 4764, 4765, 4768, 4769, 4770, 4774, 4775, 4776,
    4778, 4779, 4780, 4781, 4783, 4784, 4785, 4787, 4790, 4791,
    4798, 4799, 4802, 4803, 4816, 4818, 4819, 4826, 4864, 4865,
    4867, 4869, 4871, 4872, 4873, 4874, 4875, 4876, 4877, 4878,
    4879, 4880, 4881, 4882, 4883, 4884, 4886, 4887, 4889, 4890,
    4891, 4892, 4893, 4894, 4895, 4897, 4898, 4899, 4900, 4904,
    4905, 4908, 4909, 4910, 4911, 4913, 4928, 4930, 4931, 4932,
    4933, 4934, 4935, 4936, 4944, 4945, 4946, 4947, 4949, 4950,
    4951, 4952, 4953, 4954, 4956, 4957, 4958, 4963, 4964, 4965,
    4979, 4980, 4981, 4982, 4985, 5024, 5025, 5027, 5028, 5033,
    5034, 5038, 5039, 5040, 5041, 5043, 5044, 5046, 5047, 5050,
    5051, 5056, 5058, 5059, 5061, 5062, 5063, 5064, 5065, 5066,
    5067, 5068, 5069, 5070, 5120, 5121, 5122, 5123, 5124, 5125,
    5126, 5127, 5136, 5137, 5139, 5140, 5142, 5143, 5145, 5148,
    5149, 5154, 5156, 5158, 5168, 5169, 5170, 5376, 5377, 5378,
    5379, 5380, 5381, 5382, 5441, 5442, 5443, 5444, 5446, 5447,
    5448, 5449, 5450, 5451, 5452, 5456, 5458, 5460, 5463, 5464,
    5465, 5466, 5467, 5468, 5471, 5473, 5478, 5479, 5632, 5633,
    5712, 5888, 5890, 6144, 6272, 6274, 6275, 6277, 6278, 6281,
    6400, 6402, 6403, 6404, 6405, 6406, 6407, 6409, 6410, 6416,
    6417, 6419, 6421, 6422, 6423, 6424
}

# Cargar logs Windows
try:
    df_LOGS = pd.read_csv("Logs/logs.csv", header=None)
    print(df_LOGS.shape)

    HoraFecha = df_LOGS[0].to_numpy()
    ip = df_LOGS[1].to_numpy()
    nombre = df_LOGS[5].to_numpy()
    dato = df_LOGS[6].to_numpy()
    codigos = df_LOGS[7].to_numpy()

    contador_codigos = Counter(codigos)
except Exception as e:
    print(f"Error al cargar logs: {e}")
    contador_codigos = Counter()

@windows_bp.route("/analizar")
def analizar():
    resultados = []

    # 🔹 Cargar el CSV para obtener la columna 10 (estado)
    df = pd.read_csv("Logs/logs.csv", header=None)

    # 🔹 Filtrar registros que NO estén solucionados
    if df.shape[1] > 10:
        df_filtrado = df[df[10].astype(str).str.lower() != "solucionado"]
    else:
        df_filtrado = df

    # 🔹 Extraer datos de trabajo del DataFrame filtrado
    HoraFecha = df_filtrado[0].to_numpy()
    ip = df_filtrado[1].to_numpy()
    nombre = df_filtrado[5].to_numpy()
    dato = df_filtrado[6].to_numpy()
    codigos = df_filtrado[7].to_numpy()

    codigos_unicos = set(codigos)
    codigos_validos = errores_LA.union(errores_LM).union(errores_LB)
    codigos_unicos = codigos_unicos.intersection(codigos_validos)

    for codigo in codigos_unicos:
        try:
            codigo_error = int(codigo)
            es_seguridad = (codigo_error in errores_LA or 
                            codigo_error in errores_LM or 
                            codigo_error in errores_LB)

            indices = [i for i, x in enumerate(codigos) if x == codigo]
            conteo_por_equipo = {}
            equipos, ips, descripciones = [], [], []

            for i in indices:
                equipo = str(nombre[i]) if i < len(nombre) else "Desconocido"
                ip_equipo = str(ip[i]) if i < len(ip) else "Desconocida"
                descripcion = str(dato[i]) if i < len(dato) else "Sin descripción"
                key = f"{equipo}|{ip_equipo}"
                if key not in conteo_por_equipo:
                    conteo_por_equipo[key] = {'count': 0, 'descripcion': descripcion}
                    equipos.append(equipo)
                    ips.append(ip_equipo)
                    descripciones.append(descripcion)
                conteo_por_equipo[key]['count'] += 1

            apariciones_por_equipo = [conteo_por_equipo[f"{e}|{i}"]['count'] for e, i in zip(equipos, ips)]

            resultado_temp = {
                "codigo": codigo_error,
                "Equipos": equipos,
                "IPs": ips,
                "Descripciones": descripciones,
                "AparicionesPorEquipo": apariciones_por_equipo,
                "apariciones": sum(apariciones_por_equipo),
                "estados_por_equipo": [],
                "es_seguridad": es_seguridad 
            }

            for equipo, ip_equipo, apariciones in zip(equipos, ips, apariciones_por_equipo):
                estado_equipo = []

                if codigo_error in errores_LA:
                    datos_LA = scaler_LA.transform(np.array([[codigo_error, apariciones]], dtype=np.float32))
                    prediccion_LA = modelo1.predict(datos_LA, verbose=0)[0][0]
                    estado_equipo.append(
                        f"Anomalía detectada en {equipo} ({ip_equipo}), Log de Alto Riesgo: Incidencias: {apariciones}"
                        if prediccion_LA > 0.5 
                        else f"Sin anomalías en {equipo} ({ip_equipo}), Log de Alto Riesgo: Incidencias: {apariciones}"
                    )

                if codigo_error in errores_LM:
                    datos_LM = scaler_LM.transform(np.array([[codigo_error, apariciones]], dtype=np.float32))
                    prediccion_LM = modelo2.predict(datos_LM, verbose=0)[0][0]
                    estado_equipo.append(
                        f"Anomalía detectada en {equipo} ({ip_equipo}), Log de Medio Riesgo: Incidencias: {apariciones}"
                        if prediccion_LM > 0.5 
                        else f"Sin anomalías en {equipo} ({ip_equipo}), Log de Medio Riesgo: Incidencias: {apariciones}"
                    )

                if codigo_error in errores_LB:
                    datos_LB = scaler_LB.transform(np.array([[codigo_error, apariciones]], dtype=np.float32))
                    prediccion_LB = modelo3.predict(datos_LB, verbose=0)[0][0]
                    estado_equipo.append(
                        f"Anomalía detectada en {equipo} ({ip_equipo}), Log de Bajo Riesgo: Incidencias: {apariciones}"
                        if prediccion_LB > 0.5 
                        else f"Sin anomalías en {equipo} ({ip_equipo}), Log de Bajo Riesgo: Incidencias: {apariciones}"
                    )

                resultado_temp["estados_por_equipo"].append({
                    "equipo": equipo,
                    "ip": ip_equipo,
                    "estados": estado_equipo
                })
            resultados.append(resultado_temp)
        except Exception as e:
            print(f"Error procesando código {codigo}: {e}")

    return jsonify(resultados)


@windows_bp.route("/datos-grafica")
def datos_grafica():
    try:
        alto_riesgo = medio_riesgo = bajo_riesgo = 0
        for codigo in contador_codigos:
            try:
                codigo_int = int(codigo)
                if codigo_int in errores_LA:
                    alto_riesgo += contador_codigos[codigo]
                elif codigo_int in errores_LM:
                    medio_riesgo += contador_codigos[codigo]
                elif codigo_int in errores_LB:
                    bajo_riesgo += contador_codigos[codigo]
            except ValueError:
                continue
        return jsonify({
            "alto_riesgo": alto_riesgo,
            "medio_riesgo": medio_riesgo,
            "bajo_riesgo": bajo_riesgo
        })
    except Exception as e:
        print(f"Error al generar datos para gráfica: {e}")
        return jsonify({"error": str(e)}), 500

@windows_bp.route("/datos-equipo/<nombre_equipo>")
def datos_por_equipo(nombre_equipo):
    try:
        if 'df_LOGS' not in globals():
            return jsonify({"error": "Datos de logs no cargados"}), 500
        df_filtrado = df_LOGS[df_LOGS[5].str.contains(nombre_equipo, case=False, na=False)]
        contador_equipo = Counter(df_filtrado[7])
        alto = sum(contador_equipo.get(str(codigo), 0) for codigo in errores_LA)
        medio = sum(contador_equipo.get(str(codigo), 0) for codigo in errores_LM)
        bajo = sum(contador_equipo.get(str(codigo), 0) for codigo in errores_LB)
        return jsonify({
            "equipo": nombre_equipo,
            "alto_riesgo": alto,
            "medio_riesgo": medio,
            "bajo_riesgo": bajo,
            "total": alto + medio + bajo
        })
    except Exception as e:
        print(f"Error al obtener datos para equipo {nombre_equipo}: {e}")
        return jsonify({"error": str(e)}), 500

@windows_bp.route("/datos-barras-equipos")
def datos_barras_equipos():
    try:
        if 'df_LOGS' not in globals():
            return jsonify({"error": "Datos de logs no cargados"}), 500
        equipos = {}
        for _, row in df_LOGS.iterrows():
            equipo = str(row[5]) if pd.notna(row[5]) else "Desconocido"
            ip_equipo = str(row[1]) if pd.notna(row[1]) else "Sin IP"
            codigo = str(row[7]) if pd.notna(row[7]) else "0"
            try:
                codigo_int = int(codigo)
            except ValueError:
                continue
            if equipo not in equipos:
                equipos[equipo] = {"ip": ip_equipo, "alto": 0, "medio": 0, "bajo": 0}
            if codigo_int in errores_LA:
                equipos[equipo]["alto"] += 1
            elif codigo_int in errores_LM:
                equipos[equipo]["medio"] += 1
            elif codigo_int in errores_LB:
                equipos[equipo]["bajo"] += 1
        resultado = []
        for equipo, datos in equipos.items():
            resultado.append({
                "equipo": equipo,
                "ip": datos["ip"],
                "alto": datos["alto"],
                "medio": datos["medio"],
                "bajo": datos["bajo"],
                "total": datos["alto"] + datos["medio"] + datos["bajo"]
            })
        resultado.sort(key=lambda x: x["total"], reverse=True)
        return jsonify(resultado[:20])
    except Exception as e:
        print(f"Error al generar datos para gráfica de barras: {e}")
        return jsonify({"error": str(e)}), 500


@windows_bp.route("/apariciones/<equipo>/<codigo>")
def obtener_apariciones_equipo(equipo, codigo):
    import pandas as pd
    from flask import jsonify

    print(f"📡 BUSCANDO apariciones de equipo='{equipo}' y codigo='{codigo}'")

    df = pd.read_csv("Logs/logs.csv", header=None)
    print("📄 Columnas disponibles:", df.columns)
    print("🔍 Primeras filas:")
    print(df.head(3).to_string())

    apariciones = df[df[7].astype(str) == str(codigo)]
    print(f"➡️ Coincidencias por código: {len(apariciones)}")

    apariciones = apariciones[apariciones[5].astype(str).str.contains(equipo, case=False, na=False)]
    print(f"➡️ Coincidencias por equipo: {len(apariciones)}")

    lista = []
    for i, row in apariciones.iterrows():
        lista.append({
            "id": str(i),
            "fecha": str(row[0]),
            "descripcion": str(row[6]),
            "dato": str(row[9]) if len(row) > 9 else ""
        })

    print("✅ DEVUELTO:", len(lista), "resultados")
    return jsonify(lista)



############################################
# Código para Linux (original de applinux.txt)
############################################

############################################
# Código para Linux (datos desde MySQL)
############################################

linux_bp = Blueprint('linux_bp', __name__, url_prefix='/linux')

query_altos_linux  = "SELECT error, apariciones, clasificacion FROM logsaltoslinux"
query_medios_linux = "SELECT error, apariciones, clasificacion FROM logsmedioslinux"
query_bajos_linux  = "SELECT error, apariciones, clasificacion FROM logsbajoslinux"

df_LA_linux = pd.read_sql(query_altos_linux,  con=engine)
df_LM_linux = pd.read_sql(query_medios_linux, con=engine)
df_LB_linux = pd.read_sql(query_bajos_linux,  con=engine)

# --- Limpieza / Tipado ---
for _df in (df_LA_linux, df_LM_linux, df_LB_linux):
    _df.dropna(subset=["error", "apariciones", "clasificacion"], inplace=True)
    _df["error"]        = pd.to_numeric(_df["error"], errors="coerce").fillna(0).astype(np.float32)
    _df["apariciones"]  = pd.to_numeric(_df["apariciones"], errors="coerce").fillna(0).astype(np.float32)
    # La salida es binaria (0/1) para sigmoide
    _df["clasificacion"] = pd.to_numeric(_df["clasificacion"], errors="coerce").fillna(0).clip(0,1).astype(np.float32)

# --- Captura a numpy (mismo naming lógico que antes) ---
C_ERROR_LA_linux         = df_LA_linux["error"].to_numpy(dtype=np.float32)
C_APARICIONES_LA_linux   = df_LA_linux["apariciones"].to_numpy(dtype=np.float32)
C_CLASIFICACION_LA_linux = df_LA_linux["clasificacion"].to_numpy(dtype=np.float32)

C_ERROR_LM_linux         = df_LM_linux["error"].to_numpy(dtype=np.float32)
C_APARICIONES_LM_linux   = df_LM_linux["apariciones"].to_numpy(dtype=np.float32)
C_CLASIFICACION_LM_linux = df_LM_linux["clasificacion"].to_numpy(dtype=np.float32)

C_ERROR_LB_linux         = df_LB_linux["error"].to_numpy(dtype=np.float32)
C_APARICIONES_LB_linux   = df_LB_linux["apariciones"].to_numpy(dtype=np.float32)
C_CLASIFICACION_LB_linux = df_LB_linux["clasificacion"].to_numpy(dtype=np.float32)

# --- Normalización ---
DatosdeEntrada_LA_linux = np.array([C_ERROR_LA_linux, C_APARICIONES_LA_linux], dtype=np.float32).T
scaler_LA_linux = StandardScaler()
DatosdeEntrada_LA_linux = scaler_LA_linux.fit_transform(DatosdeEntrada_LA_linux)
DatosdeSalida_LA_linux  = np.array(C_CLASIFICACION_LA_linux, dtype=np.float32)

DatosdeEntrada_LM_linux = np.array([C_ERROR_LM_linux, C_APARICIONES_LM_linux], dtype=np.float32).T
scaler_LM_linux = StandardScaler()
DatosdeEntrada_LM_linux = scaler_LM_linux.fit_transform(DatosdeEntrada_LM_linux)
DatosdeSalida_LM_linux  = np.array(C_CLASIFICACION_LM_linux, dtype=np.float32)

DatosdeEntrada_LB_linux = np.array([C_ERROR_LB_linux, C_APARICIONES_LB_linux], dtype=np.float32).T
scaler_LB_linux = StandardScaler()
DatosdeEntrada_LB_linux = scaler_LB_linux.fit_transform(DatosdeEntrada_LB_linux)
DatosdeSalida_LB_linux  = np.array(C_CLASIFICACION_LB_linux, dtype=np.float32)

# --- Entrenamiento y guardado de modelos Linux ---
def train_models_linux():
    print("Entrenando Modelo LA Linux")
    modelo1_linux.fit(DatosdeEntrada_LA_linux, DatosdeSalida_LA_linux, epochs=1000, verbose=False)

    print("Entrenando Modelo LM Linux")
    modelo2_linux.fit(DatosdeEntrada_LM_linux, DatosdeSalida_LM_linux, epochs=500, verbose=False)

    print("Entrenando Modelo LB Linux")
    modelo3_linux.fit(DatosdeEntrada_LB_linux, DatosdeSalida_LB_linux, epochs=2000, verbose=False)

    # Guarda modelos
    os.makedirs("ModelosEntrenados", exist_ok=True)
    modelo1_linux.save("ModelosEntrenados/modelo_LA_LINUX.keras")
    modelo2_linux.save("ModelosEntrenados/modelo_LM_LINUX.keras")
    modelo3_linux.save("ModelosEntrenados/modelo_LB_LINUX.keras")
    print("Modelos Linux guardados correctamente.")

# --- Arquitectura del modelo Linux (igual que Windows) ---
def create_model_linux():
    model = keras.Sequential([
        keras.layers.Dense(units=200, input_shape=[2], activation='relu'),
        keras.layers.Dense(units=80, activation='relu'),
        keras.layers.Dense(units=80, activation='relu'),
        keras.layers.Dense(units=1, activation='sigmoid')
    ])
    model.compile(
        optimizer=keras.optimizers.Adam(0.01),
        loss='binary_crossentropy',
        metrics=['accuracy']
    )
    return model

# --- Inicialización / carga de modelos ---
modelo1_linux = create_model_linux()
modelo2_linux = create_model_linux()
modelo3_linux = create_model_linux()

if (os.path.exists("ModelosEntrenados/modelo_LA_LINUX.keras") and 
    os.path.exists("ModelosEntrenados/modelo_LM_LINUX.keras") and 
    os.path.exists("ModelosEntrenados/modelo_LB_LINUX.keras")):
    print("Cargando modelos Linux guardados...")
    try:
        modelo1_linux = load_model("ModelosEntrenados/modelo_LA_LINUX.keras")
        modelo2_linux = load_model("ModelosEntrenados/modelo_LM_LINUX.keras")
        modelo3_linux = load_model("ModelosEntrenados/modelo_LB_LINUX.keras")
    except Exception as e:
        print(f"Error al cargar modelos Linux: {e}")
        print("Entrenando modelos Linux desde cero...")
        train_models_linux()
else:
    print("No se encontraron modelos Linux guardados, entrenando nuevamente...")
    train_models_linux()

# --- Conjuntos de errores Linux (tus listas actuales) ---
errores_LA_linux = {
    0, 1, 2, 8, 9, 10,
    16, 17, 18, 24, 25, 26,
    32, 33, 34, 40, 41, 42,
    48, 49, 50, 56, 57, 58,
    64, 65, 66, 72, 73, 74,
    80, 81, 82, 88, 89, 90,
    96, 97, 98, 104, 105, 106,
    112, 113, 114, 120, 121, 122
}

errores_LM_linux = {
    3, 4, 5, 11, 12, 13,
    19, 20, 21, 27, 28, 29,
    35, 36, 37, 43, 44, 45,
    51, 52, 53, 59, 60, 61,
    67, 68, 69, 75, 76, 77,
    83, 84, 85, 91, 92, 93,
    99, 100, 101, 107, 108, 109,
    115, 116, 117, 123, 124, 125
}

errores_LB_linux = {
    6, 7, 14, 15, 22, 23,
    30, 31, 38, 39, 46, 47,
    54, 55, 62, 63, 70, 71,
    78, 79, 86, 87, 94, 95,
    102, 103, 110, 111, 118, 119,
    126, 127
}



# Cargar logs Linux
try:
    df_LOGS_linux = pd.read_csv("Logs/logslinux.csv", header=None)
    print(df_LOGS_linux.shape)
    HoraFecha_linux = df_LOGS_linux[0].to_numpy()
    ip_linux = df_LOGS_linux[1].to_numpy()
    nombre_linux = df_LOGS_linux[7].to_numpy()
    dato_linux = df_LOGS_linux[15].to_numpy()
    codigos_linux = df_LOGS_linux[3].to_numpy()
    contador_codigos_linux = Counter(codigos_linux)
except Exception as e:
    print(f"Error al cargar logs Linux: {e}")
    contador_codigos_linux = Counter()


@linux_bp.route("/analizar")
def analizar_linux():
    resultados = []

    # 🔹 Cargar CSV Linux
    df = pd.read_csv("Logs/logslinux.csv", header=None)

    # 🔹 Filtrar registros que NO estén solucionados (columna índice 19 → columna T)
    if df.shape[1] > 19:
        df_filtrado = df[df[19].astype(str).str.lower() != "solucionado"]
    else:
        df_filtrado = df

    HoraFecha_linux = df_filtrado[0].to_numpy()
    ip_linux = df_filtrado[1].to_numpy()
    nombre_linux = df_filtrado[7].to_numpy()
    dato_linux = df_filtrado[15].to_numpy()
    codigos_linux = df_filtrado[3].to_numpy()

    codigos_unicos = set(codigos_linux)
    codigos_validos_linux = errores_LA_linux.union(errores_LM_linux).union(errores_LB_linux)
    codigos_unicos = codigos_unicos.intersection(codigos_validos_linux)

    for codigo in codigos_unicos:
        try:
            codigo_error = int(codigo)
            es_seguridad = (codigo_error in errores_LA_linux or 
                            codigo_error in errores_LM_linux or 
                            codigo_error in errores_LB_linux)
            
            indices = [i for i, x in enumerate(codigos_linux) if x == codigo]
            conteo_por_equipo = {}
            equipos, ips, descripciones = [], [], []

            for i in indices:
                equipo = str(nombre_linux[i]) if i < len(nombre_linux) else "Desconocido"
                ip_equipo = str(ip_linux[i]) if i < len(ip_linux) else "Desconocida"
                descripcion = str(dato_linux[i]) if i < len(dato_linux) else "Sin descripción"
                key = f"{equipo}|{ip_equipo}"
                if key not in conteo_por_equipo:
                    conteo_por_equipo[key] = {'count': 0, 'descripcion': descripcion}
                    equipos.append(equipo)
                    ips.append(ip_equipo)
                    descripciones.append(descripcion)
                conteo_por_equipo[key]['count'] += 1

            apariciones_por_equipo = [conteo_por_equipo[f"{e}|{i}"]['count'] for e, i in zip(equipos, ips)]

            resultado_temp = {
                "codigo": codigo_error,
                "Equipos": equipos,
                "IPs": ips,
                "Descripciones": descripciones,
                "AparicionesPorEquipo": apariciones_por_equipo,
                "apariciones": sum(apariciones_por_equipo),
                "estados_por_equipo": [],
                "es_seguridad": es_seguridad
            }

            for equipo, ip_equipo, apariciones in zip(equipos, ips, apariciones_por_equipo):
                estado_equipo = []
                if codigo_error in errores_LA_linux:
                    datos = scaler_LA_linux.transform(np.array([[codigo_error, apariciones]], dtype=np.float32))
                    pred = modelo1_linux.predict(datos, verbose=0)[0][0]
                    estado_equipo.append(
                        f"Anomalía detectada en {equipo} ({ip_equipo}), Log de Alto Riesgo: Incidencias: {apariciones}"
                        if pred > 0.5 else
                        f"Sin anomalías en {equipo} ({ip_equipo}), Log de Alto Riesgo: Incidencias: {apariciones}"
                    )
                if codigo_error in errores_LM_linux:
                    datos = scaler_LM_linux.transform(np.array([[codigo_error, apariciones]], dtype=np.float32))
                    pred = modelo2_linux.predict(datos, verbose=0)[0][0]
                    estado_equipo.append(
                        f"Anomalía detectada en {equipo} ({ip_equipo}), Log de Medio Riesgo: Incidencias: {apariciones}"
                        if pred > 0.5 else
                        f"Sin anomalías en {equipo} ({ip_equipo}), Log de Medio Riesgo: Incidencias: {apariciones}"
                    )
                if codigo_error in errores_LB_linux:
                    datos = scaler_LB_linux.transform(np.array([[codigo_error, apariciones]], dtype=np.float32))
                    pred = modelo3_linux.predict(datos, verbose=0)[0][0]
                    estado_equipo.append(
                        f"Anomalía detectada en {equipo} ({ip_equipo}), Log de Bajo Riesgo: Incidencias: {apariciones}"
                        if pred > 0.5 else
                        f"Sin anomalías en {equipo} ({ip_equipo}), Log de Bajo Riesgo: Incidencias: {apariciones}"
                    )

                resultado_temp["estados_por_equipo"].append({
                    "equipo": equipo,
                    "ip": ip_equipo,
                    "estados": estado_equipo
                })
            resultados.append(resultado_temp)
        except Exception as e:
            print(f"Error procesando código {codigo} en Linux: {e}")

    return jsonify(resultados)


@linux_bp.route("/datos-grafica")
def datos_grafica_linux():
    try:
        alto_riesgo = medio_riesgo = bajo_riesgo = 0
        for codigo in contador_codigos_linux:
            try:
                codigo_int = int(codigo)
                if codigo_int in errores_LA_linux:
                    alto_riesgo += contador_codigos_linux[codigo]
                elif codigo_int in errores_LM_linux:
                    medio_riesgo += contador_codigos_linux[codigo]
                elif codigo_int in errores_LB_linux:
                    bajo_riesgo += contador_codigos_linux[codigo]
            except ValueError:
                continue
        return jsonify({
            "alto_riesgo": alto_riesgo,
            "medio_riesgo": medio_riesgo,
            "bajo_riesgo": bajo_riesgo
        })
    except Exception as e:
        print(f"Error al generar datos para gráfica Linux: {e}")
        return jsonify({"error": str(e)}), 500

@linux_bp.route("/datos-equipo/<nombre_equipo>")
def datos_por_equipo_linux(nombre_equipo):
    try:
        if 'df_LOGS_linux' not in globals():
            return jsonify({"error": "Datos de logs no cargados"}), 500
        df_filtrado = df_LOGS_linux[df_LOGS_linux[7].str.contains(nombre_equipo, case=False, na=False)]
        contador_equipo = Counter(df_filtrado[3])
        alto = sum(contador_equipo.get(str(codigo), 0) for codigo in errores_LA_linux)
        medio = sum(contador_equipo.get(str(codigo), 0) for codigo in errores_LM_linux)
        bajo = sum(contador_equipo.get(str(codigo), 0) for codigo in errores_LB_linux)
        return jsonify({
            "equipo": nombre_equipo,
            "alto_riesgo": alto,
            "medio_riesgo": medio,
            "bajo_riesgo": bajo,
            "total": alto + medio + bajo
        })
    except Exception as e:
        print(f"Error al obtener datos para equipo {nombre_equipo} en Linux: {e}")
        return jsonify({"error": str(e)}), 500

@linux_bp.route("/datos-barras-equipos")
def datos_barras_equipos_linux():
    try:
        if 'df_LOGS_linux' not in globals():
            return jsonify({"error": "Datos de logs no cargados"}), 500
        equipos = {}
        for _, row in df_LOGS_linux.iterrows():
            equipo = str(row[7]) if pd.notna(row[7]) else "Desconocido"
            ip_equipo = str(row[1]) if pd.notna(row[1]) else "Sin IP"
            codigo = str(row[3]) if pd.notna(row[3]) else "0"
            try:
                codigo_int = int(codigo)
            except ValueError:
                continue
            if equipo not in equipos:
                equipos[equipo] = {"ip": ip_equipo, "alto": 0, "medio": 0, "bajo": 0}
            if codigo_int in errores_LA_linux:
                equipos[equipo]["alto"] += 1
            elif codigo_int in errores_LM_linux:
                equipos[equipo]["medio"] += 1
            elif codigo_int in errores_LB_linux:
                equipos[equipo]["bajo"] += 1
        resultado = []
        for equipo, datos in equipos.items():
            resultado.append({
                "equipo": equipo,
                "ip": datos["ip"],
                "alto": datos["alto"],
                "medio": datos["medio"],
                "bajo": datos["bajo"],
                "total": datos["alto"] + datos["medio"] + datos["bajo"]
            })
        resultado.sort(key=lambda x: x["total"], reverse=True)
        return jsonify(resultado[:20])
    except Exception as e:
        print(f"Error al generar datos para gráfica de barras Linux: {e}")
        return jsonify({"error": str(e)}), 500


############################################
# EXPORTACIÓN PARA LINUX
############################################
@linux_bp.route("/exportar/csv/equipo/<nombre_equipo>/<codigo>")
def exportar_csv_equipo_codigo_linux(nombre_equipo, codigo):
    try:
        df_filtrado = df_LOGS_linux[
            (df_LOGS_linux[7].str.contains(nombre_equipo, case=False, na=False)) &
            (df_LOGS_linux[3].astype(str) == str(codigo))
        ]
        csv_data = df_filtrado.to_csv(index=False, header=False)
        return make_response(csv_data, 200, {
            'Content-Type': 'text/csv',
            'Content-Disposition': f'attachment; filename=log_linux_{nombre_equipo}_{codigo}.csv'
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =============================
# Función de marca de agua
# =============================
def agregar_marca_agua(c, texto="LogWatch AI"):
    c.saveState()
    c.setFont("Helvetica-Bold", 60)   # Fuente grande
    c.setFillColorRGB(0.7, 0.7, 0.7, alpha=0.2)  # Gris claro y transparente
    c.translate(300, 400)             # Posición en el centro
    c.rotate(45)                      # Texto diagonal
    c.drawCentredString(0, 0, texto)
    c.restoreState()


def agregar_marca_agua_imagen(c, ruta="static/img/luxa.org-opacity-changed-_LogWatch AI-logo-transparent - copia.png"):
    marca = ImageReader(ruta)

    # Tamaño de la página (carta: 612x792 puntos)
    page_width, page_height = letter

    # Tamaño de la imagen
    img_width, img_height = 600, 600

    # Calcular centro de la página
    center_x = page_width / 2
    center_y = page_height / 2

    c.saveState()
    c.translate(center_x, center_y)  # mover origen al centro de la página
    c.rotate(30)                     # rotar en diagonal
    c.drawImage(marca, -img_width/2, -img_height/2,
                width=img_width, height=img_height,
                mask='auto')
    c.restoreState()

@linux_bp.route("/apariciones/<equipo>/<codigo>")
def apariciones_equipo_linux(equipo, codigo):
    import pandas as pd
    from flask import jsonify

    try:
        df = pd.read_csv("Logs/logslinux.csv", header=None)

        # Filtrar por código en la columna 3
        apariciones = df[df[3].astype(str) == str(codigo)]

        # Filtrar por equipo en la columna 7
        apariciones = apariciones[apariciones[7].astype(str).str.contains(equipo, case=False, na=False)]

        lista = []
        for i, row in apariciones.iterrows():
            lista.append({
                "id": str(i),
                "fecha": str(row[0]) if not pd.isna(row[0]) else "Sin fecha",
                "descripcion": str(row[15]) if len(row) > 15 else "Sin descripción",
                "dato": str(row[9]) if len(row) > 9 else "Sin dato"
            })

        return jsonify(lista)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@linux_bp.route("/aparicion_detalle/<id>")
def detalle_aparicion_linux(id):
    import pandas as pd
    from flask import jsonify

    try:
        df = pd.read_csv("Logs/logslinux.csv", header=None)
        idx = int(id)

        if idx not in df.index:
            return jsonify({"detalle": "No encontrado"}), 404

        # 🔹 Concatenar columnas A–L (índices 0–10)
        columnas = df.iloc[idx, 0:11].astype(str).tolist()
        texto_base = "\t".join(columnas)

        # 🔹 Agregar las columnas restantes (12 en adelante) si existen
        if df.shape[1] > 11:
            resto = df.iloc[idx, 11:].astype(str).tolist()
            texto_completo = texto_base + "\t" + "\t".join(resto)
        else:
            texto_completo = texto_base

        return jsonify({"detalle": texto_completo})

    except Exception as e:
        return jsonify({"detalle": f"Error: {e}"}), 500


@linux_bp.route("/exportar/pdf/equipo/<nombre_equipo>/<codigo>")
def exportar_pdf_equipo_codigo_linux(nombre_equipo, codigo):
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfbase import pdfmetrics

    # 🔹 Fuente más completa (opcional)
    try:
        pdfmetrics.registerFont(TTFont('DejaVuSans', 'static/fonts/DejaVuSans.ttf'))
        fuente_base = "DejaVuSans"
    except:
        fuente_base = "Helvetica"

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)

    # 🔹 Marca de agua desde la primera hoja
    agregar_marca_agua_imagen(c)

    # Encabezado
    c.setFont(fuente_base + "-Bold", 16)
    c.drawString(180, 770, "ACTA DE INCIDENCIA - EQUIPO (LINUX)")
    c.setFont(fuente_base, 12)
    c.drawString(50, 740, f"Equipo: {nombre_equipo}")
    c.drawString(50, 725, f"Código de evento: {codigo}")
    c.drawString(50, 710, "---------------------------------------------")

    # 🔹 Filtrar registros del equipo y código
    df_filtrado = df_LOGS_linux[
        (df_LOGS_linux[7].astype(str).str.contains(nombre_equipo, case=False, na=False)) &
        (df_LOGS_linux[3].astype(str) == str(codigo))
    ]

    if df_filtrado.empty:
        c.drawString(50, 690, "No se encontraron registros para este equipo y código.")
    else:
        ip = str(df_filtrado.iloc[0, 1])
        apariciones = len(df_filtrado)

        c.drawString(50, 690, f"IP: {ip}")
        c.drawString(50, 670, f"Apariciones: {apariciones}")

        # 🔹 Tipo de log
        tipo = "Desconocido"
        codigo_int = int(codigo)
        if codigo_int in errores_LA_linux:
            tipo = "Alto Riesgo"
        elif codigo_int in errores_LM_linux:
            tipo = "Medio Riesgo"
        elif codigo_int in errores_LB_linux:
            tipo = "Bajo Riesgo"
        c.drawString(50, 650, f"Tipo de log: {tipo}")

        # 🔹 Título de los logs
        c.drawString(50, 630, "Log completo:")
        y = 610
        c.setFont(fuente_base + "-Oblique", 9)

        # 🔹 Imprimir cada fila concatenada (columnas A–S → índices 0–18)
        for _, fila in df_filtrado.iterrows():
            try:
                # Concatenar columnas A–S (0–18)
                texto_fila = ", ".join(str(fila[i]) for i in range(min(19, len(fila))))

                # --- Limpieza de texto ---
                texto_fila = texto_fila.encode("utf-8", "ignore").decode("utf-8")
                texto_fila = texto_fila.replace("\n", " ").replace("\r", " ").replace("\t", " ")
                texto_fila = "".join(ch for ch in texto_fila if ch.isprintable())

                # --- Imprimir con control de salto de línea ---
                lineas = [texto_fila[i:i+120] for i in range(0, len(texto_fila), 120)]
                for linea in lineas:
                    c.drawString(60, y, linea)
                    y -= 12
                    if y < 60:  # salto de página automático
                        c.showPage()
                        agregar_marca_agua_imagen(c)
                        c.setFont(fuente_base + "-Oblique", 9)
                        y = 760

                # 🔹 Salto visual entre logs
                y -= 10

            except Exception as e:
                print(f"⚠️ Error al procesar fila: {e}")

        # 🔹 Estado final
        c.setFont(fuente_base, 12)
        if y < 100:
            c.showPage()
            agregar_marca_agua_imagen(c)
            y = 760
        estado = request.args.get("estado", "Sin estado disponible")
        c.drawString(50, y - 20, f"Estado: {estado}")

    # 🔹 Pie de página
    c.setFont(fuente_base + "-Oblique", 9)
    c.drawString(50, 40, "Documento generado automáticamente como acta de incidencias (Linux).")
    agregar_marca_agua_imagen(c)
    c.save()
    buffer.seek(0)

    # 🔹 Combinar con PRI_acta.pdf
    try:
        from PyPDF2 import PdfMerger
        import os

        ruta_acta_extra = os.path.join("static", "PRI_acta.pdf")
        if os.path.exists(ruta_acta_extra):
            merger = PdfMerger()
            buffer.seek(0)
            merger.append(buffer)
            merger.append(ruta_acta_extra)

            os.makedirs("Temp", exist_ok=True)
            ruta_final = os.path.join("Temp", f"acta_final_{codigo}.pdf")
            with open(ruta_final, "wb") as f:
                merger.write(f)
            merger.close()

            with open(ruta_final, "rb") as f:
                buffer = io.BytesIO(f.read())

            print(f"✅ PDF combinado con PRI_acta.pdf: {ruta_final}")
        else:
            print("⚠️ No se encontró static/PRI_acta.pdf, se omite la combinación.")
    except Exception as e:
        print(f"❌ Error al unir PRI_acta.pdf: {e}")

    return make_response(buffer.getvalue(), 200, {
        'Content-Type': 'application/pdf',
        'Content-Disposition': f'attachment; filename=acta_linux_{nombre_equipo}_{codigo}.pdf'
    })



@linux_bp.route("/exportar/csv/general/<codigo>")
def exportar_csv_general_codigo_linux(codigo):
    try:
        df_filtrado = df_LOGS_linux[df_LOGS_linux[3].astype(str) == str(codigo)]
        csv_data = df_filtrado.to_csv(index=False, header=False)
        return make_response(csv_data, 200, {
            'Content-Type': 'text/csv',
            'Content-Disposition': f'attachment; filename=logs_linux_general_{codigo}.csv'
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@linux_bp.route("/exportar/pdf/general/<codigo>")
def exportar_pdf_general_codigo_linux(codigo):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)

    # Encabezado
    c.setFont("Helvetica-Bold", 16)
    c.drawString(160, 770, "ACTA GENERAL DE INCIDENCIAS (LINUX)")
    c.setFont("Helvetica", 12)
    c.drawString(50, 740, f"Código de evento: {codigo}")
    c.drawString(50, 725, "---------------------------------------------")

    # Filtrar por código
    df_filtrado = df_LOGS_linux[df_LOGS_linux[3].astype(str) == str(codigo)]
    equipos = df_filtrado[7].unique()

    if df_filtrado.empty:
        c.drawString(50, 705, "No se encontraron registros para este código.")
    else:
        total = len(df_filtrado)
        c.drawString(50, 705, f"Total de apariciones: {total}")
        c.drawString(50, 690, f"Equipos afectados: {len(equipos)}")

        y = 660
        for eq in equipos:
            df_eq = df_filtrado[df_filtrado[7] == eq]
            ip = str(df_eq.iloc[0, 1])
            apariciones = len(df_eq)
            descripcion = str(df_eq.iloc[0, 15]) if len(df_eq.columns) > 15 else "Sin descripción"

            # Determinar tipo de log
            tipo = "Desconocido"
            codigo_int = int(codigo)
            if codigo_int in errores_LA_linux:
                tipo = "Alto Riesgo"
            elif codigo_int in errores_LM_linux:
                tipo = "Medio Riesgo"
            elif codigo_int in errores_LB_linux:
                tipo = "Bajo Riesgo"

            # Estado detallado
            estado_line = ""
            if codigo_int in errores_LA_linux:
                datos = scaler_LA.transform(np.array([[codigo_int, apariciones]], dtype=np.float32))
                pred = modelo1.predict(datos, verbose=0)[0][0]
                estado_line = (
                    f"Anomalía detectada en {eq} ({ip}), Log de Alto Riesgo: Incidencias: {apariciones}"
                    if pred > 0.5 else
                    f"Sin anomalías en {eq} ({ip}), Log de Alto Riesgo: Incidencias: {apariciones}"
                )
            elif codigo_int in errores_LM_linux:
                datos = scaler_LM.transform(np.array([[codigo_int, apariciones]], dtype=np.float32))
                pred = modelo2.predict(datos, verbose=0)[0][0]
                estado_line = (
                    f"Anomalía detectada en {eq} ({ip}), Log de Medio Riesgo: Incidencias: {apariciones}"
                    if pred > 0.5 else
                    f"Sin anomalías en {eq} ({ip}), Log de Medio Riesgo: Incidencias: {apariciones}"
                )
            elif codigo_int in errores_LB_linux:
                datos = scaler_LB.transform(np.array([[codigo_int, apariciones]], dtype=np.float32))
                pred = modelo3.predict(datos, verbose=0)[0][0]
                estado_line = (
                    f"Anomalía detectada en {eq} ({ip}), Log de Bajo Riesgo: Incidencias: {apariciones}"
                    if pred > 0.5 else
                    f"Sin anomalías en {eq} ({ip}), Log de Bajo Riesgo: Incidencias: {apariciones}"
                )
            else:
                estado_line = f"Estado no clasificado para {eq} ({ip}), Incidencias: {apariciones}"


            # Escribir en PDF
            c.setFont("Helvetica-Bold", 12)
            c.drawString(50, y, f"Equipo: {eq} ({ip})")
            y -= 20
            c.setFont("Helvetica", 12)
            c.drawString(60, y, f"Apariciones: {apariciones} | Tipo de log: {tipo}")
            y -= 20
            c.drawString(60, y, f"Estado: {estado_line}")
            y -= 20
            c.setFont("Helvetica-Oblique", 10)
            c.drawString(60, y, f"Log: {descripcion[:100]}")
            y -= 40

            if y < 80:
                c.showPage()
                y = 750

    # Pie de página
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(50, 40, "Documento generado automáticamente como acta de incidencias (Linux).")
    agregar_marca_agua_imagen(c)
    c.save()
    buffer.seek(0)
        # === Agregar al final del PDF el documento PRI_acta.pdf ===
    try:
        from PyPDF2 import PdfMerger
        import os

        ruta_acta_extra = os.path.join("static", "PRI_acta.pdf")
        if os.path.exists(ruta_acta_extra):
            merger = PdfMerger()

            # 1️⃣ PDF generado (en memoria)
            buffer.seek(0)
            merger.append(buffer)

            # 2️⃣ PDF adicional (acta estándar)
            merger.append(ruta_acta_extra)

            # 3️⃣ Guardar combinado temporalmente
            ruta_final = os.path.join("Temp", f"acta_final_{codigo}.pdf")
            os.makedirs("Temp", exist_ok=True)
            with open(ruta_final, "wb") as f:
                merger.write(f)
            merger.close()

            # Reemplazar buffer con el combinado final
            with open(ruta_final, "rb") as f:
                buffer = io.BytesIO(f.read())

            print(f"✅ PDF combinado con PRI_acta.pdf: {ruta_final}")
        else:
            print("⚠️ No se encontró static/PRI_acta.pdf, se omite la combinación.")
    except Exception as e:
        print(f"❌ Error al unir PRI_acta.pdf: {e}")

    return make_response(buffer.getvalue(), 200, {
        'Content-Type': 'application/pdf',
        'Content-Disposition': f'attachment; filename=acta_general_linux_{codigo}.pdf'
    })


@windows_bp.route("/marcar_resuelto", methods=["POST"])
def marcar_resuelto():
    import os
    try:
        data = request.get_json()
        print("📩 Datos recibidos:", data)

        codigo = str(data.get("codigo"))
        equipo = str(data.get("equipo"))

        # ✅ Ruta correcta dentro de la carpeta Logs
        csv_path = os.path.join(os.path.dirname(__file__), "Logs", "logs.csv")
        print("📂 Ruta CSV:", csv_path)

        df = pd.read_csv(csv_path, header=None)

        # Asegurarse de que exista la columna índice 10
        if df.shape[1] <= 10:
            for i in range(df.shape[1], 11):
                df[i] = ""

        # Ajusta estos índices si el código o equipo están en otras columnas
        mask = (
            (df[7].astype(str).str.strip() == codigo) &
            (df[5].astype(str).str.contains(equipo, case=False, na=False))
        )

        print(f"✅ Coincidencias encontradas: {mask.sum()}")
        if mask.sum() == 0:
            print("⚠️ No se encontraron filas con ese código/equipo")

        # Escribir "Solucionado" en la columna 10
        df.loc[mask, 10] = "Solucionado"

        # Guardar cambios
        df.to_csv(csv_path, index=False, header=False)
        print("💾 CSV actualizado correctamente")

        return jsonify({"success": True, "mensaje": f"{mask.sum()} filas marcadas como Solucionado"})
    except Exception as e:
        print("❌ Error al marcar como resuelto:", e)
        return jsonify({"success": False, "error": str(e)})

@linux_bp.route("/marcar_resuelto", methods=["POST"])
def marcar_resuelto_linux():
    import os
    try:
        data = request.get_json()
        print("📩 Datos recibidos (Linux):", data)

        codigo = str(data.get("codigo"))
        equipo = str(data.get("equipo"))

        csv_path = os.path.join(os.path.dirname(__file__), "Logs", "logslinux.csv")
        print("📂 Ruta CSV Linux:", csv_path)

        df = pd.read_csv(csv_path, header=None)

        # Asegurarse de que exista la columna índice 19 (columna T)
        if df.shape[1] <= 19:
            for i in range(df.shape[1], 20):
                df[i] = ""

        # ✅ CORRECTO: código en columna 3, equipo en columna 7
        mask = (
            (df[3].astype(str).str.strip() == codigo) &
            (df[7].astype(str).str.contains(equipo, case=False, na=False))
        )

        print(f"✅ Coincidencias encontradas (Linux): {mask.sum()}")
        if mask.sum() == 0:
            print("⚠️ No se encontraron filas con ese código/equipo en Linux")

        # Escribir "Solucionado" en la columna T (índice 19)
        df.loc[mask, 19] = "Solucionado"

        # Guardar cambios
        df.to_csv(csv_path, index=False, header=False)
        print("💾 CSV Linux actualizado correctamente")

        return jsonify({"success": True, "mensaje": f"{mask.sum()} filas marcadas como Solucionado"})
    except Exception as e:
        print("❌ Error al marcar como resuelto (Linux):", e)
        return jsonify({"success": False, "error": str(e)})


############################################
# Registro de Blueprints y rutas generales
############################################

app.register_blueprint(windows_bp)
app.register_blueprint(linux_bp)

# Ruta principal (por ejemplo, para renderizar el index)

from flask import request, jsonify

@app.route("/eventos")
def eventos():
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT evento_id, descripcion
        FROM info_windows_security
        ORDER BY evento_id ASC
    """)
    rows = cur.fetchall()
    cur.close(); conn.close()

    data = [{"id": int(r["evento_id"]), "text": f'{int(r["evento_id"])} - {r["descripcion"]}'} for r in rows]
    return jsonify(data)

@app.route("/exportar/pdf/equipo/<nombre_equipo>")
def exportar_pdf_equipo(nombre_equipo):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    c.setFont("Helvetica", 12)
    c.drawString(50, 750, f"Acta de Incidencia - Equipo: {nombre_equipo}")
    c.drawString(50, 730, "---------------------------------------------")
    # Aquí recorres df_LOGS filtrado por equipo
    df_filtrado = df_LOGS[df_LOGS[5].str.contains(nombre_equipo, case=False, na=False)]
    y = 700
    for _, row in df_filtrado.iterrows():
        log_line = " | ".join(str(x) for x in row.tolist())
        c.drawString(50, y, log_line[:100])  # cortar a 100 chars por línea
        y -= 15
        if y < 50:
            c.showPage()
            y = 750
    agregar_marca_agua_imagen(c)
    c.save()
    buffer.seek(0)
    return make_response(buffer.getvalue(), 200, {
        'Content-Type': 'application/pdf',
        'Content-Disposition': f'attachment; filename=acta_{nombre_equipo}.pdf'
    })


@app.route("/exportar/csv/equipo/<nombre_equipo>")
def exportar_csv_equipo(nombre_equipo):
    try:
        df_filtrado = df_LOGS[df_LOGS[5].str.contains(nombre_equipo, case=False, na=False)]
        csv_data = df_filtrado.to_csv(index=False, header=False)
        return make_response(csv_data, 200, {
            'Content-Type': 'text/csv',
            'Content-Disposition': f'attachment; filename=log_{nombre_equipo}.csv'
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/exportar/csv/general")
def exportar_csv_general():
    try:
        csv_data = df_LOGS.to_csv(index=False, header=False)
        return make_response(csv_data, 200, {
            'Content-Type': 'text/csv',
            'Content-Disposition': 'attachment; filename=logs_general.csv'
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/exportar/pdf/general")
def exportar_pdf_general():
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    c.setFont("Helvetica", 12)
    c.drawString(50, 750, f"Acta General de Incidencias - Todos los Equipos")
    c.drawString(50, 730, "---------------------------------------------")

    y = 700
    for _, row in df_LOGS.iterrows():
        log_line = " | ".join(str(x) for x in row.tolist())
        c.drawString(50, y, log_line[:100])
        y -= 15
        if y < 50:
            c.showPage()
            y = 750
    agregar_marca_agua_imagen(c)
    c.save()
    buffer.seek(0)
    return make_response(buffer.getvalue(), 200, {
        'Content-Type': 'application/pdf',
        'Content-Disposition': 'attachment; filename=acta_general.pdf'
    })

@app.route("/exportar/csv/equipo/<nombre_equipo>/<codigo>")
def exportar_csv_equipo_codigo(nombre_equipo, codigo):
    try:
        df_filtrado = df_LOGS[
            (df_LOGS[5].str.contains(nombre_equipo, case=False, na=False)) &
            (df_LOGS[7].astype(str) == str(codigo))
        ]
        csv_data = df_filtrado.to_csv(index=False, header=False)
        return make_response(csv_data, 200, {
            'Content-Type': 'text/csv',
            'Content-Disposition': f'attachment; filename=log_{nombre_equipo}_{codigo}.csv'
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/exportar/pdf/equipo/<nombre_equipo>/<codigo>")
def exportar_pdf_equipo_codigo(nombre_equipo, codigo):
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfbase import pdfmetrics

    # 🔹 Registrar fuente más completa (opcional)
    try:
        pdfmetrics.registerFont(TTFont('DejaVuSans', 'static/fonts/DejaVuSans.ttf'))
        fuente_base = "DejaVuSans"
    except:
        fuente_base = "Helvetica"

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    agregar_marca_agua_imagen(c)
    # Encabezado
    c.setFont(fuente_base + "-Bold", 16)
    c.drawString(180, 770, "ACTA DE INCIDENCIA - EQUIPO (WINDOWS)")
    c.setFont(fuente_base, 12)
    c.drawString(50, 740, f"Equipo: {nombre_equipo}")
    c.drawString(50, 725, f"Código de evento: {codigo}")
    c.drawString(50, 710, "---------------------------------------------")

    # 🔹 Filtrado de logs
    df_filtrado = df_LOGS[
        (df_LOGS[5].astype(str).str.contains(nombre_equipo, case=False, na=False)) &
        (df_LOGS[7].astype(str) == str(codigo))
    ]

    if df_filtrado.empty:
        c.drawString(50, 690, "No se encontraron registros para este equipo y código.")
    else:
        ip = str(df_filtrado.iloc[0, 1])
        apariciones = len(df_filtrado)

        # 🔹 Determinar tipo de log
        tipo = "Desconocido"
        codigo_int = int(codigo)
        if codigo_int in errores_LA:
            tipo = "Alto Riesgo"
        elif codigo_int in errores_LM:
            tipo = "Medio Riesgo"
        elif codigo_int in errores_LB:
            tipo = "Bajo Riesgo"

        # 🔹 Encabezado resumen
        y = 690
        c.drawString(50, y, f"IP: {ip}")
        y -= 20
        c.drawString(50, y, f"Apariciones: {apariciones}")
        y -= 20
        c.drawString(50, y, f"Tipo de log: {tipo}")
        y -= 20

        # 🔹 Logs completos
        c.drawString(50, y, "Log completo:")
        y -= 20
        c.setFont(fuente_base + "-Oblique", 9)

        # 🔹 Recorre todas las filas (columnas A–J → índices 0–9)
        for _, fila in df_filtrado.iterrows():
            try:
                texto_fila = ", ".join(str(fila[i]) for i in range(min(10, len(fila))))

                # --- LIMPIEZA DE TEXTO ---
                texto_fila = texto_fila.encode("utf-8", "ignore").decode("utf-8")
                texto_fila = texto_fila.replace("\n", " ").replace("\r", " ").replace("\t", " ")
                texto_fila = "".join(ch for ch in texto_fila if ch.isprintable())

                # --- IMPRESIÓN CON SALTOS Y CONTROL DE PÁGINA ---
                lineas = [texto_fila[i:i+120] for i in range(0, len(texto_fila), 120)]
                for linea in lineas:
                    c.drawString(60, y, linea)
                    y -= 12
                    if y < 60:
                        c.showPage()
                        agregar_marca_agua_imagen(c)
                        c.setFont(fuente_base + "-Oblique", 9)
                        y = 760

                # 🔹 Salto visual entre logs (espacio adicional)
                y -= 10

            except Exception as e:
                print(f"⚠️ Error procesando fila: {e}")

        # 🔹 Estado/anomalía
        c.setFont(fuente_base, 12)
        if y < 100:
            c.showPage()
            agregar_marca_agua_imagen(c)
            y = 760
        estado = request.args.get("estado", "Sin estado disponible")
        c.drawString(50, y - 20, f"Estado: {estado}")

    # 🔹 Pie de página
    c.setFont(fuente_base + "-Oblique", 9)
    c.drawString(50, 40, "Documento generado automáticamente como acta de incidencias (Windows).")
    agregar_marca_agua_imagen(c)
    c.save()

    # === Agregar página externa de UltimateWindowsSecurity según el código ===
    try:
        print("📄 Generando PDF externo (por equipo)...")
        import os
        from PyPDF2 import PdfMerger

        os.makedirs("Temp", exist_ok=True)
        external_pdf = os.path.join("Temp", f"uws_info_{codigo}.pdf")

        # 🔹 URL dinámica con el código actual
        url_evento = f"https://www.ultimatewindowssecurity.com/securitylog/encyclopedia/event.aspx?eventid={codigo}"
        print(f"🔗 URL dinámica: {url_evento}")

        # Generar PDF externo del evento
        imprimir_a_pdf(url_evento, external_pdf)

        # Combinar ambos PDFs
        merger = PdfMerger()
        buffer.seek(0)
        merger.append(buffer)
        merger.append(external_pdf)

        final_pdf = os.path.join("Temp", f"acta_{nombre_equipo}_{codigo}_final.pdf")
        merger.write(final_pdf)
        merger.close()

        with open(final_pdf, "rb") as f:
            buffer = io.BytesIO(f.read())

        print("✅ PDF combinado correctamente (por equipo).")
    except Exception as e:
        print(f"⚠️ Error al combinar PDF externo (por equipo): {e}")

    buffer.seek(0)
    return make_response(buffer.getvalue(), 200, {
        'Content-Type': 'application/pdf',
        'Content-Disposition': f'attachment; filename=acta_{nombre_equipo}_{codigo}.pdf'
    })


@app.route("/exportar/csv/general/<codigo>")
def exportar_csv_general_codigo(codigo):
    try:
        df_filtrado = df_LOGS[df_LOGS[7].astype(str) == str(codigo)]
        csv_data = df_filtrado.to_csv(index=False, header=False)
        return make_response(csv_data, 200, {
            'Content-Type': 'text/csv',
            'Content-Disposition': f'attachment; filename=logs_general_{codigo}.csv'
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/exportar/pdf/general/<codigo>")
def exportar_pdf_general_codigo(codigo):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)

    # Encabezado
    c.setFont("Helvetica-Bold", 16)
    c.drawString(160, 770, "ACTA GENERAL DE INCIDENCIAS")
    c.setFont("Helvetica", 12)
    c.drawString(50, 740, f"Código de evento: {codigo}")
    c.drawString(50, 725, "---------------------------------------------")

    # Filtrar por código
    df_filtrado = df_LOGS[df_LOGS[7].astype(str) == str(codigo)]
    equipos = df_filtrado[5].unique()

    if df_filtrado.empty:
        c.drawString(50, 705, "No se encontraron registros para este código.")
    else:
        total = len(df_filtrado)
        c.drawString(50, 705, f"Total de apariciones: {total}")
        c.drawString(50, 690, f"Equipos afectados: {len(equipos)}")

        y = 660
        for eq in equipos:
            df_eq = df_filtrado[df_filtrado[5] == eq]
            ip = str(df_eq.iloc[0, 1])
            apariciones = len(df_eq)
            descripcion = str(df_eq.iloc[0, 6]) if len(df_eq.columns) > 6 else "Sin descripción"

            # Determinar tipo de log
            tipo = "Desconocido"
            codigo_int = int(codigo)
            if codigo_int in errores_LA:
                tipo = "Alto Riesgo"
            elif codigo_int in errores_LM:
                tipo = "Medio Riesgo"
            elif codigo_int in errores_LB:
                tipo = "Bajo Riesgo"

            # Estado detallado
            estado_line = ""
            if codigo_int in errores_LA:
                datos = scaler_LA.transform(np.array([[codigo_int, apariciones]], dtype=np.float32))
                pred = modelo1.predict(datos, verbose=0)[0][0]
                estado_line = (
                    f"Anomalía detectada en {eq} ({ip}), Log de Alto Riesgo: Incidencias: {apariciones}"
                    if pred > 0.5 else
                    f"Sin anomalías en {eq} ({ip}), Log de Alto Riesgo: Incidencias: {apariciones}"
                )
            elif codigo_int in errores_LM:
                datos = scaler_LM.transform(np.array([[codigo_int, apariciones]], dtype=np.float32))
                pred = modelo2.predict(datos, verbose=0)[0][0]
                estado_line = (
                    f"Anomalía detectada en {eq} ({ip}), Log de Medio Riesgo: Incidencias: {apariciones}"
                    if pred > 0.5 else
                    f"Sin anomalías en {eq} ({ip}), Log de Medio Riesgo: Incidencias: {apariciones}"
                )
            elif codigo_int in errores_LB:
                datos = scaler_LB.transform(np.array([[codigo_int, apariciones]], dtype=np.float32))
                pred = modelo3.predict(datos, verbose=0)[0][0]
                estado_line = (
                    f"Anomalía detectada en {eq} ({ip}), Log de Bajo Riesgo: Incidencias: {apariciones}"
                    if pred > 0.5 else
                    f"Sin anomalías en {eq} ({ip}), Log de Bajo Riesgo: Incidencias: {apariciones}"
                )
            else:
                estado_line = f"Estado no clasificado para {eq} ({ip}), Incidencias: {apariciones}"


            # Escribir en PDF
            c.setFont("Helvetica-Bold", 12)
            c.drawString(50, y, f"Equipo: {eq} ({ip})")
            y -= 20
            c.setFont("Helvetica", 12)
            c.drawString(60, y, f"Apariciones: {apariciones} | Tipo de log: {tipo}")
            y -= 20
            c.drawString(60, y, f"Estado: {estado_line}")
            y -= 20
            c.setFont("Helvetica-Oblique", 10)
            c.drawString(60, y, f"Log: {descripcion[:100]}")
            y -= 40

            if y < 80:
                c.showPage()
                y = 750

    # Pie de página
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(50, 40, "Documento generado automáticamente como acta de incidencias.")
    agregar_marca_agua_imagen(c)
    c.save()
    buffer.seek(0)
        # === Agregar páginas externas desde UltimateWindowsSecurity ===
    try:
        print("📄 Generando PDF externo con UltimateWindowsSecurity...")
        os.makedirs("Temp", exist_ok=True)
        external_pdf = os.path.join("Temp", f"uws_info_{codigo}.pdf")

        # 🔹 Construir URL dinámica según el código
        url_evento = f"https://www.ultimatewindowssecurity.com/securitylog/encyclopedia/event.aspx?eventid={codigo}"
        print(f"🔗 URL dinámica: {url_evento}")

        # Generar el PDF del evento desde la web
        imprimir_a_pdf(url_evento, external_pdf)

        # Combinar ambos PDFs (reporte + hoja web)
        merger = PdfMerger()
        buffer.seek(0)
        merger.append(buffer)       # El PDF del reporte
        merger.append(external_pdf) # Las hojas externas
        final_pdf = os.path.join("Temp", f"reporte_final_{codigo}.pdf")
        merger.write(final_pdf)
        merger.close()

        with open(final_pdf, "rb") as f:
            buffer = io.BytesIO(f.read())

        print("✅ PDF final combinado correctamente.")
    except Exception as e:
        print(f"⚠️ No se pudo generar o combinar el PDF externo: {e}")


    return make_response(buffer.getvalue(), 200, {
        'Content-Type': 'application/pdf',
        'Content-Disposition': f'attachment; filename=acta_general_{codigo}.pdf'
    })



"""""
-----------------------------------------------------------------------------------------------------------------------------
                                                                        APARTADO DE LOGIN
-----------------------------------------------------------------------------------------------------------------------------
"""
# Función para verificar login
#-----------------------------------------------------------------------------------------------------------------------------
# APARTADO DE LOGIN (MODIFICADO PARA EMAIL)
#-----------------------------------------------------------------------------------------------------------------------------

# Función para verificar login por email
def verificar_usuario(email, contraseña):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM usuarios WHERE email = %s", (email,))
            usuario = cursor.fetchone()
            
            if usuario and bcrypt.checkpw(contraseña.encode('utf-8'), usuario['contraseña'].encode('utf-8')):
                return usuario
        except Exception as e:
            print(f"Error al verificar usuario: {e}")
        finally:
            conn.close()
    return None

# Decorador para requerir login (se mantiene igual)
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'usuario_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Ruta de login (modificada para email)
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        contraseña = request.form.get('contraseña')
        
        usuario = verificar_usuario(email, contraseña)
        if usuario:
            session.permanent = False  # Sesión desaparece al cerrar navegador
            session['usuario_id'] = usuario['usuario_id']
            session['nombre_completo'] = f"{usuario['P_nombre']} {usuario['p_apellido']}"
            session['email'] = usuario['email']
            flash('Inicio de sesión exitoso', 'success')
            return redirect(url_for('index'))
        else:
            flash('Email o contraseña incorrectos', 'error')
    
    return render_template('login.html')

# Ruta de registro (modificada para email)
@app.route('/registro', methods=['GET', 'POST'])
# @login_required
def registro():
    if request.method == 'POST':
        p_nombre = request.form.get('p_nombre')
        s_nombre = request.form.get('s_nombre') or ''
        p_apellido = request.form.get('p_apellido')
        s_apellido = request.form.get('s_apellido') or ''
        email = request.form.get('email')
        telefono = request.form.get('telefono') or ''  # Ahora opcional
        contraseña = request.form.get('contraseña')
        confirmar_contraseña = request.form.get('confirmar_contraseña')
        
        # Validaciones
        if not email:
            flash('El email es obligatorio', 'error')
            return render_template('registro.html')
        
        if contraseña != confirmar_contraseña:
            flash('Las contraseñas no coinciden', 'error')
            return render_template('registro.html')
        
        if len(contraseña) < 6:
            flash('La contraseña debe tener al menos 6 caracteres', 'error')
            return render_template('registro.html')
        
        # Hash de la contraseña
        hashed_password = bcrypt.hashpw(contraseña.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO usuarios (P_nombre, S_nombre, p_apellido, S_apellido, email, telefono, contraseña)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (p_nombre, s_nombre, p_apellido, s_apellido, email, telefono, hashed_password))
                conn.commit()
                flash('Registro exitoso. Ahora puedes iniciar sesión.', 'success')
                return redirect(url_for('login'))
            except mysql.connector.IntegrityError as e:
                if 'email' in str(e).lower():
                    flash('Este email ya está registrado', 'error')
                else:
                    flash('Error en el registro: el email puede estar duplicado', 'error')
            except Exception as e:
                flash('Error en el registro: ' + str(e), 'error')
            finally:
                conn.close()
    
    return render_template('registro.html')

# Ruta de logout (se mantiene igual)
@app.route('/logout')
def logout():
    session.clear()
    flash('Sesión cerrada exitosamente', 'success')
    return redirect(url_for('login'))

# Proteger las rutas existentes con login_required
@app.route('/')
@login_required
def index():
    return render_template('index.html')

@app.route('/graficas')
@login_required
def graficas():
    return render_template('graficas.html')

# --- API PRI desde BD ---
@app.route("/api/linux/pri/<int:pri>")
def api_linux_pri(pri: int):
    if pri < 0 or pri > 191:
        return jsonify({"error":"PRI inválido (0-191)"}), 400

    facility_id = pri // 8
    severity_id = pri % 8

    conn = get_db_connection()
    if not conn:
        return jsonify({"error":"Sin conexión a BD"}), 500
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id, facility, description FROM facilities WHERE id=%s", (facility_id,))
        f = cur.fetchone()
        cur.execute("SELECT id, severity, description FROM severities WHERE id=%s", (severity_id,))
        s = cur.fetchone()
        return jsonify({
            "pri": pri,
            "facility": {
                "id": facility_id,
                "name": f["facility"] if f else None,
                "desc": f["description"] if f else None
            },
            "severity": {
                "id": severity_id,
                "name": s["severity"] if s else None,
                "desc": s["description"] if s else None
            }
        })
    finally:
        conn.close()


@app.route("/historial")
@login_required
def historial():
    import os
    import pandas as pd

    try:
        historial = []

        # --- Windows ---
        win_path = os.path.join(os.path.dirname(__file__), "Logs", "logs.csv")
        if os.path.exists(win_path):
            df_win = pd.read_csv(win_path, header=None)
            if df_win.shape[1] > 10:
                df_win_sol = df_win[df_win[10].astype(str).str.lower() == "solucionado"]
                for _, row in df_win_sol.iterrows():
                    historial.append({
                        "origen": "Windows",
                        "fecha": row[0] if 0 in row else "",
                        "equipo": row[5] if 5 in row else "",
                        "codigo": row[7] if 7 in row else "",
                        "descripcion": row[6] if 6 in row else ""
                    })

        # --- Linux ---
        lin_path = os.path.join(os.path.dirname(__file__), "Logs", "logslinux.csv")
        if os.path.exists(lin_path):
            df_lin = pd.read_csv(lin_path, header=None)
            if df_lin.shape[1] > 19:
                df_lin_sol = df_lin[df_lin[19].astype(str).str.lower() == "solucionado"]
                for _, row in df_lin_sol.iterrows():
                    historial.append({
                        "origen": "Linux",
                        "fecha": row[0] if 0 in row else "",
                        "equipo": row[7] if 7 in row else "",
                        "codigo": row[3] if 3 in row else "",
                        "descripcion": row[15] if 15 in row else ""
                    })

        return jsonify(historial)
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/ver_historial")
@login_required
def ver_historial():
    return render_template("historial.html")


@app.route("/windows/apariciones/<equipo>/<codigo>")
def apariciones_equipo(equipo, codigo):
    import pandas as pd
    df = pd.read_csv("Logs/logs.csv", header=None)

    # Filtrar por código
    apariciones = df[df[7] == int(codigo)]

    # Filtrar por equipo dentro del subset (no el df completo)
    apariciones = apariciones[apariciones[0].astype(str).str.contains(equipo, case=False, na=False)]

    lista = []
    for i, row in apariciones.iterrows():
        lista.append({
            "id": str(i),
            "fecha": str(row[1]) if not pd.isna(row[1]) else "Sin fecha"
        })

    return jsonify(lista)



@app.route("/windows/aparicion_detalle/<id>")
def detalle_aparicion(id):
    import pandas as pd
    df = pd.read_csv("Logs/logs.csv", header=None)
    idx = int(id)
    if idx in df.index:
        return jsonify({"detalle": str(df.iloc[idx, 9])})
    else:
        return jsonify({"detalle": "No encontrado"}), 404


def imprimir_a_pdf(url, salida_pdf="pagina.pdf"):
    """
    Abre la URL en Chromium y la imprime como PDF.
    Equivale a hacer clic derecho > Imprimir > Guardar como PDF en el navegador.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print(f"🌐 Cargando página: {url}")
        page.goto(url, wait_until="networkidle")

        page.pdf(
            path=salida_pdf,
            format="A4",
            print_background=True,
            margin={"top": "10mm", "bottom": "10mm", "left": "10mm", "right": "10mm"}
        )

        browser.close()
        print(f"✅ PDF generado: {salida_pdf}")





if __name__ == '__main__':
    app.run(debug=False)
