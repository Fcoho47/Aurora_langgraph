from typing import List, Literal, TypedDict
from pydantic import BaseModel, Field
from langchain_core.messages import AnyMessage

class TextAnswer(TypedDict):
    type: str # "text"
    text: str

class ReasoningContent(TypedDict):
    text: str
    signature: str

class ReasoningAnswer(TypedDict):
    type: str # "reasoning_content"
    reasoning_content: ReasoningContent



# GRAFO PRINCIPAL

# 1. Definición del estado del workflow
class WorkflowState(TypedDict, total=False):
    """
    Define la estructura del estado que se pasa entre los nodos del grafo principal.
    `total=False` permite que las claves sean opcionales.
    """
    user_question: str
    process: str 
    modelo: str
    answer: str|list[TextAnswer|ReasoningAnswer]
    init_time: float
    messages: List[AnyMessage] 
    documents: List[str] 
    next_step: str
    user_id: str
    context: str  # Contexto adicional para el procesamiento de la pregunta

# Cambiado para permitir pasar la decisión (data_source) al subgrafo
class MessagesState(TypedDict, total=False):
    messages: List[AnyMessage]
    data_source: str


class Route(BaseModel):
    """
    Define la estructura de la salida del LLM para la decisión de enrutamiento.
    """
    step: Literal["NominaSolarity","Database_view", "SoftReasoning", "regular_node", "Database_info", "historial"] = Field(
        ..., description="El siguiente paso a seguir en el procesamiento de la pregunta. Aquí se define el nodo al que se debe dirigir la pregunta del usuario."
    )

class PermissionRoute(BaseModel):
    """
    Define la estructura de la salida del LLM para las decisiones de permisos.
    """
    step: Literal["accepted", "rejected"] = Field(
        ..., description="La decisión del usuario sobre los permisos: 'accepted' si acepta claramente sin dudas o 'rejected' si rechaza o hay ambigüedad."
    )