FROM python:3.12-slim
WORKDIR /audit
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python -m unittest
CMD ["python", "run.py"]
