#!/usr/bin/env python3
from datetime import date
from io import BytesIO
import os
import re
from typing import Optional

from flask import Flask, Response, render_template, request
from pypdf import PdfWriter

app = Flask(__name__)

def sanitize_output_name(raw: Optional[str]) -> str:
    default_output_name = f"unificado-{date.today().isoformat()}.pdf"
    if not raw:
        return default_output_name
    text = raw.strip()
    if not text:
        return default_output_name
    text = re.sub(r"[\x00-\x1f]", "", text)
    text = text.replace("/", "_").replace("\\", "_").replace('"', "")
    if not text.lower().endswith(".pdf"):
        text = f"{text}.pdf"
    return text[:120] or default_output_name


def merge_pdfs_bytes(file_storages) -> bytes:
    writer = PdfWriter()
    for file_storage in file_storages:
        file_storage.stream.seek(0)
        writer.append(file_storage.stream)

    out = BytesIO()
    writer.write(out)
    return out.getvalue()


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/merge")
def merge():
    uploaded_files = request.files.getlist("files")
    if not uploaded_files:
        return Response("Nenhum PDF enviado.", status=400)

    for file_storage in uploaded_files:
        filename = (file_storage.filename or "").lower()
        if not filename.endswith(".pdf"):
            return Response(f"Arquivo invalido: {file_storage.filename}", status=400)

    output_name = sanitize_output_name(request.form.get("output_name"))

    try:
        pdf_bytes = merge_pdfs_bytes(uploaded_files)
    except Exception as exc:
        return Response(f"Erro ao processar PDFs: {exc}", status=500)

    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{output_name}"',
            "Cache-Control": "no-store",
        },
    )


if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8181"))
    app.run(host=host, port=port, debug=False)
