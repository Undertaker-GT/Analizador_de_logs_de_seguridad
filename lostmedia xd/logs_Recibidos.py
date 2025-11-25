import socket
import sys
import csv
import pandas as pd
import os
from datetime import datetime

# =========================
# CONFIGURACIÓN Y CONSTANTES
# =========================
RUTA_LOGS = "Logs/logs.csv"
MAX_SIZE = 65535

# =========================
# CONJUNTOS DE CÓDIGOS VÁLIDOS
# =========================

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

# Unión total
CODIGOS_VALIDOS = errores_LA.union(errores_LM).union(errores_LB)

# =========================
# FUNCIONES
# =========================

def es_codigo_valido(codigo):
    """Devuelve True si el código está dentro de los permitidos."""
    try:
        return int(codigo) in CODIGOS_VALIDOS
    except (ValueError, TypeError):
        return False


def guardar_log(timestamp, addr, log_message, partes):
    """Guarda el log si es válido."""
    if len(partes) >= 7 and es_codigo_valido(partes[6]):
        with open(RUTA_LOGS, 'a', newline='', encoding='utf-8') as archivo:
            writer = csv.writer(archivo)
            writer.writerow([timestamp, addr[0], addr[1]] + partes)
        print(f"[{timestamp}] [{addr[0]}:{addr[1]}] {log_message} ✅ (Guardado)")
    else:
        print(f"[{timestamp}] [{addr[0]}:{addr[1]}] {log_message} ❌ (Descartado)")


def LogsCliente1(host, port):
    """Servidor UDP que recibe y filtra logs."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind((host, port))
        print(f"📡 Servidor de logs escuchando en {host}:{port}")
        print("Presiona Ctrl+C para detener...\n")

        while True:
            data, addr = sock.recvfrom(MAX_SIZE)
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            log_message = data.decode('utf-8', errors='replace').strip()
            partes = log_message.split(maxsplit=6)
            guardar_log(timestamp, addr, log_message, partes)

    except KeyboardInterrupt:
        print("\n🛑 Servidor detenido por el usuario")
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
    finally:
        sock.close()


# =========================
# EJECUCIÓN
# =========================
if __name__ == '__main__':
    HOST = '0.0.0.0'
    PORT = 514
    if not os.path.exists("Logs"):
        os.makedirs("Logs")
    LogsCliente1(HOST, PORT)
