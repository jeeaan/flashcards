FROM python:3.12-alpine

WORKDIR /app

COPY server.py .
COPY index.html .
RUN mkdir -p /app/cards

EXPOSE 8080

CMD ["python3", "server.py"]
