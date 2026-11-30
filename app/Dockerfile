FROM python:3.12-slim

RUN useradd --create-home --uid 10001 appuser
WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY *.py ./

USER appuser
ENV PORT=8080
ENV SKILL_SOURCE=local
ENV SKILLS_DIR=/app/skills
EXPOSE 8080

CMD ["python3", "app.py", "serve"]
