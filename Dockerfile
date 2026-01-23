FROM node:lts-alpine
#FROM arm32v7/alpine:latest
RUN apk update 
RUN apk add --no-cache git python3 py3-pip nano supervisor
RUN pip3 install PyYAML flask bs4 requests jsonpickle gunicorn --break-system-packages

ENV PYTHONUNBUFFERED=1

WORKDIR /app
COPY . .

CMD ["gunicorn", "-b", "0.0.0.0:8080", "website.app:app"]
