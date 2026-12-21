FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY smart_library ./smart_library
COPY templates ./templates
COPY static ./static

EXPOSE 5000

CMD ["python", "app.py"]
