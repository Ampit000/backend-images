
FROM python:3.14-slim


WORKDIR /app

COPY ./requirements.txt /app/requirements.txt


RUN pip install --no-cache-dir --upgrade -r /app/requirements.txt


COPY fastapi_app /app


CMD ["uvicorn", "main:app","--host", "0.0.0.0", "--port", "8080"]