import os
# import boto3
from datetime import datetime

# Define log group and stream
log_group_name = '/solarity/agente-solarity'
runtime = os.getenv('PTYHON_ENV')

# Clase que implementa metodos sencillos para guardar logs en CloudWatch
class CW_Logger:
  def __init__(self) -> None:
    # self.client =  boto3.client('logs', region_name='us-east-1')
    pass

  def __log(self, stream, message):
    # Send a log event
    currentDate = datetime.now()

    log_event = {
        'logGroupName': log_group_name,
        'logStreamName': stream,
        'logEvents': [
            {
                'timestamp': int(currentDate.timestamp() * 1000),
                'message': message
            }
        ]
    }

    print(f"[{currentDate}][{stream}] {message}")
    # self.client.put_log_events(**log_event)

  def info(self,message):
    self.__log("info", message)

  def debug(self,message):
    self.__log("debug", message)

  def error(self,message):
    self.__log("error", message)

  def warning(self, message):
    self.__log("warning", message)

  def question(self, message):
    self.__log("question", message)


# Logger por defecto.
logger = CW_Logger()