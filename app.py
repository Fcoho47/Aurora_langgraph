

# Handler que es invocado desde Lambda.
def handler(event, context):
    from cw_logging import logger
    logger.debug("Importando dependencias")

    logger.debug("Importando dependencia: logging")
    import logging
    logging.basicConfig(level=logging.DEBUG)

    logger.debug("Importando dependencia: json y traceback")
    import json, traceback

    logger.debug("Importando dependencia: langchain_core")
    from langchain_core.load.dump import dumps

    # Importar el agente y el tipo de estado
    logger.debug("Importando dependencia: toolchain")
    from toolchain.nodos_grafo import crearAgente, WorkflowState

    # Importar funciones auxiliares para manejo de historial
    from toolchain.funciones import actualizar_contexto, actualizar

    logger.debug(f"Handler de IA {event}")

    """ Función Lambda que maneja el evento de invocación. """
    try:
        # Extraer la pregunta del evento
        logger.debug("Obteniendo pregunta del evento recibido")
        pregunta = event.get("user_question", "No se proporcionó una pregunta.")
        id_usuario = event.get("user_id", "0")

        # Crear el input para el agente
        logger.debug("Creando variable WorkFlow para el agente de IA")
        inputs: WorkflowState = {"user_question": pregunta, "user_id": id_usuario}

        # Ejecutar el agente
        logger.debug("Creando agente")
        agent = crearAgente()

        logger.debug("Invocando agente")
        final_state = agent.invoke(inputs, config = {"configurable": {"thread_id": f"{id_usuario}"}})
        logger.debug("Respuesta de agente obtenida")

        # Actualización del contexto
        logger.debug("Actualizando contexto")
        actualizar_contexto({"configurable": {"thread_id": f"{id_usuario}"}}, pregunta, final_state.get("answer", ""))
        actualizar({"configurable": {"thread_id": f"{id_usuario}"}}, agent)

        logger.debug("Finalizando y generando respuesta")

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.loads(dumps(final_state,ensure_ascii=False))
        }

    except Exception as e:
        logger.error(f"\nHa ocurrido un error inesperado: {e}")

        # Imprime el stack del error
        traceback.print_exc()

        return {
            "statusCode": 500,
            "body": dumps({"error": str(e)}, indent=2, ensure_ascii=False)
        }