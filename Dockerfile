FROM python:3.7-slim

RUN apt-get update && apt-get install -y python3-dev

RUN mkdir -p /usr/src/
WORKDIR /usr/src/

# Installing requirements
COPY requirements.txt .
RUN pip3 install -r requirements.txt

# Adding remaining files
ADD . .

ENV PYTHONPATH "${PYTHONPATH}:/usr/src/"

CMD ["uvicorn", "--host", "0.0.0.0", "--port", "5000", "src.app.server:app"]
