FROM python:3.9-slim-buster

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir Flask "psycopg[binary]"

CMD ["flask", "run", "--host=0.0.0.0"]