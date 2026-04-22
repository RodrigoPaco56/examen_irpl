import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "irpl_secret"

def get_db():
    conn = sqlite3.connect("citas.db")
    conn.row_factory = sqlite3.Row
    return conn

def crear_tabla():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS pacientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mascota TEXT NOT NULL,
            propietario TEXT NOT NULL,
            especie TEXT NOT NULL,
            fecha TEXT NOT NULL
        )
    ''')
    conn.close()

crear_tabla()

@app.route('/')
def index():
    q = request.args.get('q', '')
    fecha = request.args.get('fecha', '')
    orden = request.args.get('orden', 'asc')

    conn = get_db()
    query = "SELECT * FROM pacientes WHERE 1=1"
    params = []

    if q:
        query += " AND (mascota LIKE ? OR propietario LIKE ? OR especie LIKE ?)"
        params += [f"%{q}%", f"%{q}%", f"%{q}%"]

    if fecha:
        query += " AND fecha = ?"
        params.append(fecha)

    query += " ORDER BY fecha " + ("ASC" if orden == "asc" else "DESC")

    citas = conn.execute(query, params).fetchall()
    conn.close()

    return render_template("index.html", citas=citas, q=q, fecha=fecha, orden=orden)

@app.route('/agregar', methods=['GET', 'POST'])
def agregar():
    if request.method == 'POST':
        conn = get_db()
        conn.execute(
            "INSERT INTO pacientes (mascota, propietario, especie, fecha) VALUES (?, ?, ?, ?)",
            (
                request.form['mascota'],
                request.form['propietario'],
                request.form['especie'],
                request.form['fecha']
            )
        )
        conn.commit()
        conn.close()

        flash("Cita registrada correctamente ✅")
        return redirect(url_for('index'))

    return render_template("agregar.html")

@app.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    conn = get_db()

    if request.method == 'POST':
        conn.execute(
            "UPDATE pacientes SET mascota=?, propietario=?, especie=?, fecha=? WHERE id=?",
            (
                request.form['mascota'],
                request.form['propietario'],
                request.form['especie'],
                request.form['fecha'],
                id
            )
        )
        conn.commit()
        conn.close()

        flash("Cita actualizada ✏️")
        return redirect(url_for('index'))

    cita = conn.execute("SELECT * FROM pacientes WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template("editar.html", cita=cita)

@app.route('/eliminar/<int:id>')
def eliminar(id):
    conn = get_db()
    conn.execute("DELETE FROM pacientes WHERE id=?", (id,))
    conn.commit()
    conn.close()

    flash("Cita eliminada ❌")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)