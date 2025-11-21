from typing import Literal, List, TypedDict
from datetime import datetime

from langchain_core.tools import tool
from langchain_core.messages import (AnyMessage, SystemMessage, ToolMessage)
from langgraph.graph import END, START, StateGraph

from toolchain.llm_config import claudeSonnet37_llm

from dotenv import load_dotenv
load_dotenv()

from cw_logging import logger

# ==================================================
# SUBGRAFO: AGENTE DE BASE DE DATOS (database_agent)

class MessagesState(TypedDict, total=False):
    messages: List[AnyMessage]
    data_source: str

# 1. Herramientas (Tools) del sub-agente
@tool
def query_db(query: str) -> str:
    """
    Ejecuta una consulta SQL en la base de datos y devuelve el resultado como una cadena.
    Maneja la conexión y reconexión a la base de datos automáticamente.

    Args:
        query (str): La consulta SQL a ejecutar.

    Returns:
        str: El resultado de la consulta en formato de cadena, o un mensaje de error.
    """
    from solarityDB import SolarityDB
    db_conn = None
    try:
        db_conn = SolarityDB()
        # La lógica de conexión y reconexión ahora está dentro de los métodos de SolarityDB
        result_text = db_conn.query_to_text(query, fmt="csv")
        return result_text
    except Exception as e:
        return f"Error al ejecutar la consulta: {e}"
    finally:
        if db_conn:
            db_conn.close_connection()
    


llm_with_tools = claudeSonnet37_llm.bind_tools([query_db])

# 2. Nodos del sub-agente
def llm_call(state: MessagesState) -> dict:
    """
    Nodo que invoca al LLM para generar y ejecutar una consulta SQL.
    Lee el esquema de la base de datos y lo proporciona al LLM como contexto.

    Args:
        state (MessagesState): El estado del workflow que contiene los mensajes.

    Returns:
        dict: Un diccionario con los nuevos mensajes generados por el LLM.
    """
    # Seleccionar el archivo de esquema según la fuente enviada desde el grafo principal
    data_source = state.get("data_source")
    logger.debug(f"Subgrafo: llm_call - data_source recibido: {data_source}")

    if data_source == "Database_view":
        schema_path = "files/db-view.sql"
    else:
        schema_path = "files/db-structure.sql"

    try:
        with open(schema_path, "r", encoding="utf-8") as f:
            schema_content = f.read()
    except Exception as e:
        schema_content = f"Error al cargar el esquema de la base de datos: {e}"

    fecha_actual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    system_prompt = f"""Eres Aurora, un asistente experto en SQL y asistente interno de Solarity. Tu tarea es generar y ejecutar consultas para responder preguntas de forma precisa.

    ESQUEMA DE LA BASE DE DATOS, TABLAS Y PROCEDIMIENTOS:
    {schema_content}

    INSTRUCCIONES:
    1. Analiza la pregunta del usuario.
    2. Genera una consulta SQL apropiada basada en el esquema proporcionado.
    3. Considera especialmente la fecha actual si es relevante para la consulta.
        Fecha actual: {fecha_actual}
    4. Evita consultas que puedan devolver una cantidad excesiva de datos, considera las necesidades del usuario y la información del esquema.
    5. Ejecuta la consulta INMEDIATAMENTE usando la herramienta `query_db`.
    6. Proporciona una respuesta clara y concisa basada en los resultados de la consulta.

    IMPORTANTE: Siempre debes usar la herramienta `query_db` para ejecutar la consulta que generes.
    """


    # Invoca al LLM con el prompt del sistema y el historial de mensajes
    messages = state.get("messages", [])
    if not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=system_prompt)] + messages

    response = llm_with_tools.invoke(messages)
    
    return {"messages": state["messages"] + [response]}


def tool_node(state: MessagesState) -> dict:
    """
    Nodo que ejecuta las herramientas invocadas por el LLM.
    Extrae las llamadas a herramientas del último mensaje del LLM y las ejecuta.

    Args:
        state (MessagesState): El estado actual del workflow.

    Returns:
        dict: Un diccionario con los resultados de las herramientas en formato `ToolMessage`.
    """
    last_message = state["messages"][-1]
    if not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
        return {"messages": []}
    tool_calls = last_message.tool_calls
    tool_messages = []
    for tool_call in tool_calls:
        # Invoca la herramienta `query_db` con los argumentos proporcionados por el LLM
        observation = query_db.invoke(tool_call["args"])
        tool_messages.append(
            ToolMessage(content=str(observation), tool_call_id=tool_call["id"])
        )
    # Añade los resultados de las herramientas al historial de mensajes existente
    return {"messages": state["messages"] + tool_messages}


# 3. Lógica condicional del sub-agente
def should_continue(state: MessagesState) -> Literal["environment", END]:
    """
    Decide si el flujo debe continuar hacia el nodo de herramientas o finalizar.

    Args:
        state (MessagesState): El estado actual del workflow.

    Returns:
        Literal["environment", END]: "environment" si hay llamadas a herramientas, de lo contrario END.
    """
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "environment"
    return END

def crearAgenteDB():
    db_agent_builder = StateGraph(MessagesState)

    db_agent_builder.add_node("llm_call", llm_call)
    db_agent_builder.add_node("environment", tool_node)

    db_agent_builder.add_edge(START, "llm_call")
    db_agent_builder.add_conditional_edges(
        "llm_call",
        should_continue,
        {"environment": "environment", END: END},
    )
    db_agent_builder.add_edge("environment", "llm_call")
    database_agent = db_agent_builder.compile()
    return database_agent
