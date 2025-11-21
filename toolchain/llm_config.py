import boto3
from langchain_aws import ChatBedrock, ChatBedrockConverse

# Configuración de la sesión de AWS y el cliente de Bedrock
session = boto3.Session()
bedrock_client = session.client("bedrock-runtime", region_name="us-east-1")




# Modelo para agente SQL y respuestas generales
claudeHaiku_llm = ChatBedrock(
    model="us.anthropic.claude-3-5-haiku-20241022-v1:0",
    client=bedrock_client,
    model_kwargs={"temperature": 0.6, "max_tokens": 10000}
)

novaLite_llm = ChatBedrock(
    model="us.amazon.nova-lite-v1:0",
    
    client=bedrock_client,
    model_kwargs={"temperature": 0.6, "max_tokens": 10000}
)

novaPro_llm = ChatBedrock(
    model="us.amazon.nova-pro-v1:0",
    client=bedrock_client,
    model_kwargs={"temperature": 0.6, "max_tokens": 10000}
)

claudeSonnet37_llm = ChatBedrock(
    model="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    client=bedrock_client,
    model_kwargs={"temperature": 0.6, "max_tokens": 20000}
)

##################################
# Modelo de razonamiento
thinking_params = {
    "thinking": {
        "type": "enabled",
        "budget_tokens": 1500
    }
}

reasoning_llm = ChatBedrockConverse(
    model="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    client=bedrock_client,
    max_tokens=5000,
    region_name="us-east-1",
    additional_model_request_fields=thinking_params,
)

claudeSonnet4_llm = ChatBedrock(
    model="us.anthropic.claude-sonnet-4-20250514-v1:0",
    client=bedrock_client,
    model_kwargs={"temperature": 0.6, "max_tokens": 20000}
)


class AppContext:
    def __init__(self, 
                 claudeHaiku_llm, 
                 reasoning_llm,
                 novaLite_llm,
                 novaPro_llm,
                 claudeSonnet37_llm,
                 claudeSonnet4_llm
                 ):
        self.claudeHaiku_llm = claudeHaiku_llm
        self.reasoning_llm = reasoning_llm
        self.novaLite_llm = novaLite_llm
        self.novaPro_llm = novaPro_llm
        self.claudeSonnet37_llm = claudeSonnet37_llm
        self.claudeSonnet4_llm = claudeSonnet4_llm

# Instancia global del contexto
modelos = AppContext(claudeHaiku_llm=claudeHaiku_llm, 
                     reasoning_llm=reasoning_llm,
                     novaLite_llm=novaLite_llm,
                     novaPro_llm=novaPro_llm,
                     claudeSonnet37_llm=claudeSonnet37_llm,
                     claudeSonnet4_llm=claudeSonnet4_llm)
