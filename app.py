from flask import Flask, render_template, request, redirect, jsonify
import psycopg2
from psycopg2 import sql, errors

app = Flask(__name__)

# Config de conexão PostgreSQL
DB_CONFIG = {
    "dbname": "reservasdb",   # altere para o nome do seu banco
    "user": "postgres",       # altere se seu usuário for outro
    "password": "123456",     # altere para sua senha
    "host": "localhost",      # ou o IP do servidor
    "port": "5432"            # porta padrão do Postgres
}

def get_conn():
    return psycopg2.connect(**DB_CONFIG)

# Criação da tabela, se não existir
def init_db():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reservas (
            id SERIAL PRIMARY KEY,
            cadeira INTEGER NOT NULL UNIQUE,
            nome TEXT NOT NULL,
            email TEXT NOT NULL,
            data_reserva TEXT NOT NULL
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()

init_db()

@app.route("/")
def cadastro():
    return render_template("cadastro.html")

@app.route("/api/reservas")
def api_reservas():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT cadeira, nome, email, data_reserva FROM reservas")
    reservas = cursor.fetchall()
    cursor.close()
    conn.close()

    reservas_dict = {
        cadeira: {"nome": nome, "email": email, "data": data}
        for cadeira, nome, email, data in reservas
    }
    return jsonify(reservas_dict)

@app.route("/api/reservar", methods=["POST"])
def api_reservar():
    data = request.json
    cadeira = data.get("cadeira")
    nome = data.get("nome")
    email = data.get("email")
    data_reserva = data.get("data")

    conn = get_conn()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO reservas (cadeira, nome, email, data_reserva) VALUES (%s, %s, %s, %s)",
            (cadeira, nome, email, data_reserva),
        )
        conn.commit()
        success = True
    except errors.UniqueViolation:  # cadeira já reservada
        conn.rollback()
        success = False
    except Exception as e:
        conn.rollback()
        print("Erro:", e)
        success = False
    finally:
        cursor.close()
        conn.close()

    return jsonify({"success": success})

@app.route("/api/cancelar/<int:cadeira>", methods=["DELETE"])
def api_cancelar(cadeira):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM reservas WHERE cadeira = %s", (cadeira,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"success": True})

if __name__ == "__main__":
    app.run(debug=True)
