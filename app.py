from flask import Flask, request, jsonify
import random
import os
import psycopg2

app = Flask(__name__)

def conectar():
    """
    Crea una conexión a PostgreSQL usando la variable DATABASE_URL.
    """
    return psycopg2.connect(
        os.environ["DATABASE_URL"],
        sslmode="require"
    )


@app.route("/")
def home():
    return "API de palabras en Flask - Funciona correctamente 😉"


@app.route("/palabras")
def palabras_aleatorias():
    try:
        cantidad = int(request.args.get("cantidad", 1))

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute("SELECT palabra, categoria FROM palabras")
        todas = cursor.fetchall()

        cursor.close()
        conn.close()

        if not todas:
            return jsonify({"mensaje": "No existen palabras registradas"}), 404

        seleccionadas = random.sample(
            todas,
            min(cantidad, len(todas))
        )

        return jsonify([
            {
                "palabra": fila[0],
                "categoria": fila[1]
            }
            for fila in seleccionadas
        ])

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/palabras/categoria")
def palabras_por_categoria():
    try:
        categoria = request.args.get("tipo", "").lower()

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT palabra
            FROM palabras
            WHERE LOWER(categoria) = %s
            """,
            (categoria,)
        )

        resultado = [fila[0] for fila in cursor.fetchall()]

        cursor.close()
        conn.close()

        if resultado:
            return jsonify({
                "categoria": categoria,
                "palabras": resultado
            })

        return jsonify({
            "error": "Categoría no encontrada"
        }), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/palabra/longitud")
def palabra_por_largo():
    try:
        largo = int(request.args.get("largo", 5))

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT palabra
            FROM palabras
            WHERE LENGTH(palabra) = %s
            """,
            (largo,)
        )

        resultado = [fila[0] for fila in cursor.fetchall()]

        cursor.close()
        conn.close()

        if resultado:
            return jsonify({
                "palabra": random.choice(resultado)
            })

        return jsonify({
            "mensaje": "No hay palabras con esa longitud"
        }), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/palabra/inicia")
def palabra_por_letra():
    try:
        letra = request.args.get("letra", "a").lower()

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT palabra
            FROM palabras
            WHERE LOWER(palabra) LIKE %s
            """,
            (letra + "%",)
        )

        resultado = [fila[0] for fila in cursor.fetchall()]

        cursor.close()
        conn.close()

        if resultado:
            return jsonify({
                "palabra": random.choice(resultado)
            })

        return jsonify({
            "mensaje": "No hay palabras con esa letra"
        }), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/categorias")
def listar_categorias():
    try:
        conn = conectar()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT DISTINCT categoria
            FROM palabras
            ORDER BY categoria
            """
        )

        categorias = [fila[0] for fila in cursor.fetchall()]

        cursor.close()
        conn.close()

        return jsonify(categorias)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
    