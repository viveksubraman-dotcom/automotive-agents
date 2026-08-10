FROM python:3.11-slim

WORKDIR /app

# Copy python app files
COPY app.py agent_server.py ./

ENV PORT=8080
ENV AGENT_ID=automotive_npd_agent_001

EXPOSE 8080

CMD ["python3", "agent_server.py"]
