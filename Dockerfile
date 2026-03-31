FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir pypdf flask

COPY merge_pdfs.py /app/merge_pdfs.py
COPY web_app.py /app/web_app.py
COPY templates /app/templates
COPY static /app/static

EXPOSE 8181

ENTRYPOINT ["python", "/app/merge_pdfs.py"]
