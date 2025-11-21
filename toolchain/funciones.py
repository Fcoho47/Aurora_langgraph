import json, boto3
from botocore.exceptions import ClientError
from langchain_core.load.dump import dumps

import hashlib

def generar_id(email: str, longitud: int = 16) -> str:
    """
    Genera un ID corto y determinista truncando un hash SHA-256.
    """ 
    # Codificar a bytes
    email_bytes = email.lower().strip().encode('utf-8')
    hash_completo = hashlib.sha256(email_bytes).hexdigest()
    
    return hash_completo[:longitud]


def actualizar(config, agente):
    """
    Actualiza el historial completo de estados del agente en S3.
    """
    # Obtener el thread_id del agente
    idx = config.get("configurable", {}).get("thread_id")
    codeid = generar_id(email = idx, longitud=16)


    # Ruta en S3
    s3_key = f"cache-agente/h0_{codeid}.json"

    # Obtener historial de estados
    history = list(agente.get_state_history(config))

    # Revisar en S3
    s3 = boto3.client("s3", region_name="us-east-1")
    bucket_name = "solarity-ia"

    try:
        response = s3.get_object(Bucket=bucket_name, Key=s3_key)
        historial_existente = json.loads(response["Body"].read().decode("utf-8"))
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            historial_existente = []
        else:
            raise 

    final_list = [history[0]]
    historial_existente.extend(final_list)


    # Serializar con acentos legibles
    historial_serializado_str = dumps(historial_existente, indent=2, ensure_ascii=False)

    # Guardar en S3 (sobrescribe o crea si no existe)
    s3.put_object(
        Bucket=bucket_name,
        Key=s3_key,
        Body=historial_serializado_str.encode("utf-8")
    )

    print(f"Historial actualizado en S3 (s3://{bucket_name}/{s3_key}).")


def leer_historial(idx):
    """
    Lee el historial de preguntas y respuestas desde S3.
    Devuelve un texto con el historial listo para pasar al modelo.
    Si no existe (primer uso), devuelve un texto vacío.
    """
    region = "us-east-1"
    bucket_name = "solarity-ia"
    s3_key = f"cache-agente/ch0_{idx}.json"

    s3 = boto3.client("s3", region_name=region)

    try:
        response = s3.get_object(Bucket=bucket_name, Key=s3_key)
        historial = json.loads(response["Body"].read().decode("utf-8"))
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            historial = []  # Primera vez, no hay historial
        else:
            raise

    # Convertir a texto
    historial_texto = "Este es el historial de preguntas y respuestas:\n\n"
    for item in historial:
        historial_texto += f"Pregunta: {item['question']}\nRespuesta: {item['answer']}\n\n"

    return historial_texto


def actualizar_contexto(config, question, answer, n=3):
    """
    Mantiene un historial de preguntas y respuestas limitado a n elementos.
    El archivo se guarda en S3 con el thread_id en el nombre.
    """
    # Obtener el thread_id del agente
    idx = config.get("configurable", {}).get("thread_id")
    codeid = generar_id(email = idx, longitud=16)


    # Rutas
    s3_key = f"cache-agente/ch0_{codeid}.json"

    # Inicializar cliente S3
    s3 = boto3.client("s3", region_name="us-east-1")
    bucket_name = "solarity-ia"

    # Cargar historial existente (S3)
    historial_existente = []
    try:
        response = s3.get_object(Bucket=bucket_name, Key=s3_key)
        historial_existente = json.loads(response["Body"].read().decode("utf-8"))
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            historial_existente = []
        else:
            raise

    # Crear nueva entrada
    nueva_entrada = {"question": question, "answer": answer}

    # Si ya hay n elementos, eliminar el más antiguo
    if len(historial_existente) >= n:
        historial_existente.pop(0)

    # Agregar la nueva entrada
    historial_existente.append(nueva_entrada)

    # Serializar con acentos legibles
    historial_serializado_str = json.dumps(historial_existente, indent=2, ensure_ascii=False)

    # Guardar en S3
    s3.put_object(
        Bucket=bucket_name,
        Key=s3_key,
        Body=historial_serializado_str.encode("utf-8")
    )

    print(f"Historial Q&A actualizado en S3 (s3://{bucket_name}/{s3_key}).")


def leer_permisos(user_id):
    """
    Lee los permisos desde S3.
    Devuelve una lista de permisos.
    Si no existe, devuelve una lista vacía.
    """


    # Inicializar cliente S3
    s3 = boto3.client("s3", region_name="us-east-1")
    bucket_name = "solarity-ia"
    s3_key = "permissions.json"


    try:
        response = s3.get_object(Bucket=bucket_name, Key=s3_key)
        permisos = json.loads(response["Body"].read().decode("utf-8"))
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            permisos = []  # No hay permisos
        else:
            raise

    check = False
    # Revisar si el id está en el archivo json con estado aceptado
    for permiso in permisos:
        if permiso.get("id") == user_id and permiso.get("estado") == "aceptado":
            check = True
            break
    return check


def guardar_permiso(user_id):
    """
    Guarda el ID del usuario en el archivo de permisos en S3.
    Asume que el usuario no existe y lo agrega directamente.
    """
    import datetime
    
    # Inicializar cliente S3
    s3 = boto3.client("s3", region_name="us-east-1")
    bucket_name = "solarity-ia"
    s3_key = "permissions.json"

    # Cargar permisos existentes
    try:
        response = s3.get_object(Bucket=bucket_name, Key=s3_key)
        permisos = json.loads(response["Body"].read().decode("utf-8"))
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            permisos = []  # No hay permisos, crear lista vacía
        else:
            raise

    # Agregar el nuevo permiso
    nuevo_permiso = {
        "id": user_id,
        "fecha_aceptacion": datetime.datetime.now().isoformat(),
        "estado": "aceptado"
    }
    permisos.append(nuevo_permiso)

    # Serializar con acentos legibles
    permisos_serializado_str = json.dumps(permisos, indent=2, ensure_ascii=False)

    # Guardar en S3
    s3.put_object(
        Bucket=bucket_name,
        Key=s3_key,
        Body=permisos_serializado_str.encode("utf-8")
    )

    print(f"Permiso guardado para usuario {user_id} en S3 (s3://{bucket_name}/{s3_key}).")
    return True


def leer_texto_s3(bucket: str, key: str, default: str = "") -> str:
    """
    Lee un archivo de texto desde S3 y devuelve su contenido como str.
    Si no existe o hay un error, devuelve `default`.

    Args:
        bucket: Nombre del bucket S3.
        key: Ruta del objeto dentro del bucket.
        default: Valor por defecto en caso de error.

    Returns:
        Contenido del archivo como cadena.
    """
    try:
        s3 = boto3.client("s3", region_name="us-east-1")
        response = s3.get_object(Bucket=bucket, Key=key)
        return response["Body"].read().decode("utf-8")
    except ClientError as e:
        if e.response["Error"].get("Code") == "NoSuchKey":
            return default
        raise