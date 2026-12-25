FROM python:3.12-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends tini && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir --default-timeout=120 --retries 5 -r requirements.txt
RUN pip install --no-cache-dir --default-timeout=120 --retries 5 gunicorn
COPY . .
ENV PORT=7860
EXPOSE 7860
ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:7860", "app.main:app"]