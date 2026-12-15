FROM python:3.11-slim
WORKDIR /app
COPY main.py .
ENV HOST=0.0.0.0 PORT=8765 LOG_FILE=/app/logs/service.log
RUN mkdir -p /app/logs
EXPOSE 8765
CMD ["python","main.py"]
