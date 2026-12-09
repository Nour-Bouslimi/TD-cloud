FROM alpine:latest

RUN apk add --no-cache py3-flask py3-flask-cors

WORKDIR /app
COPY server.py .

ENV FLASK_APP=server.py

EXPOSE 5000

CMD ["flask", "run", "--host=0.0.0.0"]