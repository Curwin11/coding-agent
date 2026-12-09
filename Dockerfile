FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HOST=0.0.0.0 \
    PORT=8080

WORKDIR /app

COPY server.py agent.py ./

RUN python -m compileall -q server.py agent.py

EXPOSE 8080

CMD ["python", "server.py"]
