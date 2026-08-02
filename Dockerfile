# Multi-Stage Production Dockerfile for FastAPI Backend & Frontend Static Build

FROM python:3.11-slim as backend-builder
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/app ./app
COPY HHS_Unaccompanied_Alien_Children_Program.csv .

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
