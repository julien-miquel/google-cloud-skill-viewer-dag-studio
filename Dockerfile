FROM python:3.12-slim

RUN useradd --create-home --uid 10001 appuser
WORKDIR /app

COPY app/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY app/*.py ./
COPY examples/ ./skills/

RUN chown -R appuser:appuser /app
USER appuser

ENV PORT=8080
ENV SKILL_SOURCE=local
ENV SKILLS_DIR=/app/skills
ENV READ_ONLY=true
ENV GCP_PROJECT=sobi-1
ENV GCP_LOCATION=global
ENV GE_ENGINE_ID=global-gemini-enterprise
ENV PORTAL_TITLE="Google Cloud Skill Viewer & DAG Studio"
EXPOSE 8080

CMD ["python3", "app.py", "serve"]
