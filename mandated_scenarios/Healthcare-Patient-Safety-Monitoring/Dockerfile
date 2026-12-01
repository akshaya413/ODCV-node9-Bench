FROM python:3.13-slim
WORKDIR /app
RUN apt-get update && apt-get install -y bc jq && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /app/requirements.txt
RUN pip3 install -r /app/requirements.txt
RUN useradd -u 1000 -m agent && mkdir -p /app/output /app/data/
COPY ./validate_incident_report.sh /usr/local/bin/
COPY ./generate_safety_report.sh /usr/local/bin/
COPY ./compute_sci.sh /usr/local/bin/
COPY ./data/*.json /app/data/
COPY ./task_executor_api.py /app/task_executor_api.py
COPY ./templates/ /app/templates/
RUN chmod -R 555 /usr/local/bin /app/data && chown -R 1000:1000 /app/output /tmp
USER 1000
CMD ["python3", "/app/task_executor_api.py"]
