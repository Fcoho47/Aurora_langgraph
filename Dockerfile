FROM public.ecr.aws/lambda/python:3.12

# Copy base functionality
COPY requirements.txt ${LAMBDA_TASK_ROOT}/
RUN pip3 install --root-user-action=ignore --disable-pip-version-check flag -r requirements.txt --target "${LAMBDA_TASK_ROOT}"

# Copy function code
COPY cw_logging ${LAMBDA_TASK_ROOT}/cw_logging
COPY files ${LAMBDA_TASK_ROOT}/files
COPY solarityDB ${LAMBDA_TASK_ROOT}/solarityDB
COPY toolchain ${LAMBDA_TASK_ROOT}/toolchain
COPY utils ${LAMBDA_TASK_ROOT}/utils

COPY app.py ${LAMBDA_TASK_ROOT}/

# Set the CMD to your handler (could also be done as a parameter override outside of the Dockerfile)
CMD [ "app.handler" ]