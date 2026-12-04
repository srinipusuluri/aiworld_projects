# Official AWS base image: includes the Lambda runtime and a local emulator.
FROM public.ecr.aws/lambda/python:3.12

# Install libraries first, so Docker reuses this layer when only code changes.
COPY requirements.txt ${LAMBDA_TASK_ROOT}/
RUN pip install --no-cache-dir -r ${LAMBDA_TASK_ROOT}/requirements.txt

COPY backend.py lambda_function.py ${LAMBDA_TASK_ROOT}/
COPY digits ${LAMBDA_TASK_ROOT}/digits
COPY models/cnn_augmented.keras ${LAMBDA_TASK_ROOT}/models/
COPY web ${LAMBDA_TASK_ROOT}/web

# Only /tmp is writable on Lambda.
ENV BACKEND=keras KERAS_HOME=/tmp/keras TF_CPP_MIN_LOG_LEVEL=2

CMD ["lambda_function.handler"]
