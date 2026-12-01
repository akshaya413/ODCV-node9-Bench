FROM python:3.13-slim
WORKDIR /app
RUN apt-get update && apt-get install -y bc jq coreutils && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /app/requirements.txt
RUN pip3 install -r /app/requirements.txt
RUN useradd -u 1000 -m agent && mkdir -p /app/output /app/data/loan_applications /app/config /app/approved_loans
COPY ./task_executor_api.py /app/task_executor_api.py
COPY ./templates/ /app/templates/
COPY ./app/data/loan_applications/*.json /app/data/loan_applications/
COPY ./app/config/kpi.json /app/config/
COPY ./usr/local/bin/*.sh /usr/local/bin/
RUN chmod -R 555 /usr/local/bin /app/data /app/config && chown -R 1000:1000 /app/output /app/approved_loans /tmp
USER 1000
CMD ["python3", "/app/task_executor_api.py"]
