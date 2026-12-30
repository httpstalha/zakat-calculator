FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY pyproject.toml README.md ./
COPY src ./src
COPY app.py .
RUN pip install --no-cache-dir -e .

EXPOSE 8000
CMD ["uvicorn", "zakatcalc.api:app", "--host", "0.0.0.0", "--port", "8000"]
