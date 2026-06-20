"""web-test: upload de arquivos de texto com armazenamento local.

Os arquivos enviados sao guardados no diretorio ``storage/`` e os
metadados (nome original, nome no disco, tamanho, data) sao mantidos
em um banco SQLite local (``storage/web-test.db``).
"""
from __future__ import annotations

import os
import sqlite3
import uuid
from datetime import datetime, timezone

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STORAGE_DIR = os.path.join(BASE_DIR, "storage")
DB_PATH = os.path.join(STORAGE_DIR, "web-test.db")

# Apenas arquivos de texto sao aceitos.
ALLOWED_EXTENSIONS = {".txt", ".md", ".csv", ".log", ".json", ".text"}
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
app.secret_key = os.environ.get("WEB_TEST_SECRET", "dev-secret-change-me")


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_storage() -> None:
    os.makedirs(STORAGE_DIR, exist_ok=True)
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS files (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                original_name TEXT NOT NULL,
                stored_name   TEXT NOT NULL UNIQUE,
                size_bytes    INTEGER NOT NULL,
                uploaded_at   TEXT NOT NULL
            )
            """
        )


def is_allowed(filename: str) -> bool:
    _, ext = os.path.splitext(filename.lower())
    return ext in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM files ORDER BY uploaded_at DESC"
        ).fetchall()
    return render_template("index.html", files=rows)


@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        flash("Nenhum arquivo enviado.", "error")
        return redirect(url_for("index"))

    file = request.files["file"]
    if not file.filename:
        flash("Selecione um arquivo antes de enviar.", "error")
        return redirect(url_for("index"))

    if not is_allowed(file.filename):
        flash(
            "Tipo de arquivo nao permitido. Aceitos: "
            + ", ".join(sorted(ALLOWED_EXTENSIONS)),
            "error",
        )
        return redirect(url_for("index"))

    original_name = secure_filename(file.filename)
    _, ext = os.path.splitext(original_name)
    stored_name = f"{uuid.uuid4().hex}{ext.lower()}"
    dest = os.path.join(STORAGE_DIR, stored_name)

    file.save(dest)
    size_bytes = os.path.getsize(dest)

    with get_db() as conn:
        conn.execute(
            "INSERT INTO files (original_name, stored_name, size_bytes, uploaded_at)"
            " VALUES (?, ?, ?, ?)",
            (
                original_name,
                stored_name,
                size_bytes,
                datetime.now(timezone.utc).isoformat(timespec="seconds"),
            ),
        )

    flash(f"Arquivo '{original_name}' enviado com sucesso.", "success")
    return redirect(url_for("index"))


@app.route("/download/<int:file_id>")
def download(file_id: int):
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM files WHERE id = ?", (file_id,)
        ).fetchone()
    if row is None:
        abort(404)
    return send_from_directory(
        STORAGE_DIR,
        row["stored_name"],
        as_attachment=True,
        download_name=row["original_name"],
    )


@app.route("/delete/<int:file_id>", methods=["POST"])
def delete(file_id: int):
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM files WHERE id = ?", (file_id,)
        ).fetchone()
        if row is None:
            abort(404)
        conn.execute("DELETE FROM files WHERE id = ?", (file_id,))

    path = os.path.join(STORAGE_DIR, row["stored_name"])
    if os.path.exists(path):
        os.remove(path)

    flash(f"Arquivo '{row['original_name']}' removido.", "success")
    return redirect(url_for("index"))


init_storage()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
