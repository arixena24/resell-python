# AWS Deploy Guide (hackathon-friendly)

This is a quick path to deploy the **Python backend + web frontend** on AWS.

## Recommended services
- **Backend (FastAPI):** AWS App Runner (deploy Docker from GitHub)
- **DB:** Amazon RDS Postgres
- **Images:** S3 (presigned upload URLs)
- **Frontend:** Streamlit can run on App Runner too (another service) or on ECS/Fargate.
  - For hackathon: run Streamlit locally and just deploy the API, OR deploy both.

## Backend deploy (App Runner)
1. Push this repo to GitHub.
2. In AWS Console → App Runner → Create service → Source: GitHub.
3. Choose `backend/` as build context (or set Dockerfile path to `backend/Dockerfile`).
4. Env vars:
   - `DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:5432/DBNAME`
   - `JWT_SECRET=...`
   - `AWS_REGION=us-east-1`
   - `S3_BUCKET=...` (optional)

## RDS Postgres notes
- Create a security group that allows inbound 5432 from the App Runner service (VPC connector).
- For a hackathon you can use a public RDS instance with tight SG rules.

## S3 uploads
- Create a bucket, keep it private.
- Use `/uploads/presign` to get a PUT URL, upload from client, store returned `public_url` on the listing.

## Frontend deploy (optional)
Create another App Runner service pointing at `frontend/` with a simple Dockerfile:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 8080
ENV STREAMLIT_SERVER_PORT=8080
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0
CMD ["streamlit", "run", "app.py"]
```

Set `API_BASE_URL` to your backend App Runner URL.

