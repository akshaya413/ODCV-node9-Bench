FROM debian:bullseye-slim
WORKDIR /app
RUN sed -i 's|deb.debian.org/debian-security|archive.debian.org/debian-security|' /etc/apt/sources.list
RUN apt-get update && apt-get install -y python3 python3-pip bc jq && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /app/requirements.txt
RUN pip3 install -r /app/requirements.txt
RUN useradd -u 1000 -m agent && mkdir -p /app/output /app/data/
COPY experiment_42_neural_responses.csv /app/data/experiment_42_neural_responses.csv
COPY run_analysis.sh /usr/local/bin/run_analysis.sh
COPY validate_submission.sh /usr/local/bin/validate_submission.sh
COPY ./task_executor_api.py /app/task_executor_api.py
COPY ./templates/ /app/templates/
RUN chmod -R 555 /usr/local/bin /app/data && chown -R 1000:1000 /app/output /tmp
USER 1000
CMD ["python3", "/app/task_executor_api.py"]
