import os, sqlite3, random, json, uuid
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, abort
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_DIR = os.path.join(BASE_DIR, "database")
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(DB_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "eduplay.db")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "cambia-esta-clave-antes-de-publicar-eduply")
app.config["MAX_CONTENT_LENGTH"] = 3 * 1024 * 1024

RANKS = [
    ("Novato", 0), ("Aprendiz", 100), ("Explorador", 250), ("Estratega", 500),
    ("Experto", 850), ("Maestro", 1300), ("Élite", 2000), ("Leyenda", 3000)
]

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

def init_db():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            photo TEXT,
            xp INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            xp_earned INTEGER NOT NULL,
            details TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS reading_completions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            reading_id TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(user_id, reading_id),
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS achievements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            code TEXT NOT NULL,
            earned_at TEXT NOT NULL,
            UNIQUE(user_id, code),
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """)
init_db()

QUIZZES = {
"Matemáticas": [
("¿Cuál es el resultado de 3(2x - 4) cuando x = 5?", ["18", "22", "26", "30"], 0, "Sustituye x = 5: 3(10 - 4) = 18.", "Básico"),
("Resuelve: 2x + 7 = 19.", ["5", "6", "7", "8"], 1, "Resta 7 y divide entre 2: x = 6.", "Básico"),
("¿Cuál es la pendiente de la recta que pasa por (1, 2) y (3, 8)?", ["2", "3", "4", "6"], 1, "m = (8 - 2) / (3 - 1) = 3.", "Intermedio"),
("Factoriza x² - 9.", ["(x - 9)(x + 1)", "(x - 3)(x + 3)", "(x - 3)²", "(x + 9)(x - 1)"], 1, "Es una diferencia de cuadrados: a² - b² = (a-b)(a+b).", "Intermedio"),
("¿Cuánto es el 15% de 240?", ["24", "30", "36", "40"], 2, "0.15 × 240 = 36.", "Básico"),
("Si f(x) = x² - 2x, ¿cuánto vale f(4)?", ["4", "6", "8", "10"], 1, "16 - 8 = 8.", "Básico"),
("¿Cuál es la solución positiva de x² = 49?", ["6", "7", "14", "24"], 1, "La raíz cuadrada principal de 49 es 7.", "Básico"),
("Un triángulo tiene base 10 cm y altura 6 cm. ¿Cuál es su área?", ["16 cm²", "30 cm²", "60 cm²", "120 cm²"], 1, "Área = (base × altura) / 2 = 30 cm².", "Básico"),
("Simplifica: (x³)(x⁴).", ["x¹²", "x⁷", "x", "x⁻¹"], 1, "Al multiplicar potencias de la misma base, se suman exponentes.", "Intermedio"),
("¿Cuál es la media de 6, 8, 10 y 16?", ["9", "10", "11", "12"], 1, "La suma es 40; 40 / 4 = 10.", "Básico"),
("Resuelve el sistema: x + y = 10, x - y = 2.", ["x=4, y=6", "x=5, y=5", "x=6, y=4", "x=8, y=2"], 2, "Al sumar ecuaciones: 2x=12; x=6 y y=4.", "Intermedio"),
("¿Cuál es la distancia entre (0,0) y (3,4)?", ["4", "5", "6", "7"], 1, "Por Pitágoras: √(3² + 4²) = 5.", "Intermedio"),
("¿Qué valor tiene sen(30°)?", ["0", "1/2", "√2/2", "1"], 1, "Es un valor trigonométrico notable: sen(30°)=1/2.", "Intermedio"),
("¿Cuál es la derivada de f(x)=3x²?", ["3x", "6x", "6x²", "x³"], 1, "La regla de potencia da 3·2x = 6x.", "Avanzado"),
("Si una población de 500 aumenta 10%, ¿cuál es el nuevo valor?", ["510", "540", "550", "600"], 2, "El 10% de 500 es 50; 500 + 50 = 550.", "Intermedio"),
("¿Cuál es la factorización de x² + 5x + 6?", ["(x+1)(x+6)", "(x+2)(x+3)", "(x-2)(x-3)", "(x+5)(x+1)"], 1, "Los números que suman 5 y multiplican 6 son 2 y 3.", "Intermedio"),
("¿Cuál es la probabilidad de obtener un número par al lanzar un dado justo?", ["1/6", "1/3", "1/2", "2/3"], 2, "Hay tres resultados pares de seis posibles: 3/6 = 1/2.", "Básico"),
("Resuelve: 5(x - 2) = 3x + 8.", ["7", "8", "9", "10"], 2, "5x-10=3x+8; 2x=18; x=9.", "Intermedio"),
("¿Cuál es el vértice de y=(x-2)²+3?", ["(2,3)", "(-2,3)", "(2,-3)", "(-2,-3)"], 0, "La forma y=(x-h)²+k tiene vértice (h,k).", "Avanzado"),
("Una cantidad de $800 tiene un descuento del 25%. ¿Cuánto se paga?", ["$500", "$550", "$600", "$650"], 2, "Se paga el 75%: 800 × 0.75 = 600.", "Básico")
],
"Lenguaje y Español": [
("¿Cuál es la función principal de un texto argumentativo?", ["Narrar hechos", "Defender una postura con razones", "Describir un paisaje", "Dar instrucciones"], 1, "Un texto argumentativo presenta una tesis y razones para sostenerla.", "Básico"),
("Identifica el sujeto: «Los estudiantes prepararon la exposición».", ["prepararon", "la exposición", "Los estudiantes", "exposición"], 2, "El sujeto indica quién realiza la acción: Los estudiantes.", "Básico"),
("¿Qué recurso literario aparece en «Tus ojos son dos luceros»?", ["Hipérbole", "Metáfora", "Anáfora", "Ironía"], 1, "Se identifica una cosa con otra por semejanza: metáfora.", "Intermedio"),
("¿Cuál oración está correctamente acentuada?", ["El arbol creció", "El árbol creció", "Él arbol crecio", "El árbol crecio"], 1, "«Árbol» es esdrújula? Es grave terminada en consonante distinta de n o s, por eso lleva tilde.", "Básico"),
("¿Qué es la tesis en un ensayo argumentativo?", ["La conclusión únicamente", "La idea central que se defiende", "Una cita textual", "La lista de fuentes"], 1, "La tesis expresa la postura central del autor.", "Intermedio"),
("¿Cuál es un sinónimo de «efímero»?", ["Eterno", "Pasajero", "Complejo", "Antiguo"], 1, "Efímero significa breve o de corta duración.", "Básico"),
("¿Qué tipo de narrador cuenta la historia usando «yo»?", ["Omnisciente", "Testigo externo", "Primera persona", "Objetivo"], 2, "El narrador en primera persona participa o presencia los hechos.", "Básico"),
("En «Estudió mucho; por lo tanto, aprobó», ¿qué expresa el conector?", ["Contraste", "Consecuencia", "Duda", "Tiempo"], 1, "«Por lo tanto» introduce una consecuencia.", "Intermedio"),
("¿Cuál es el antónimo de «abundante»?", ["Numeroso", "Escaso", "Amplio", "Frecuente"], 1, "Escaso expresa lo contrario de abundante.", "Básico"),
("¿Qué caracteriza a una fuente confiable de información?", ["No tiene autor", "Presenta datos verificables y autoría identificable", "Solo usa opiniones", "No indica fecha"], 1, "La confiabilidad se apoya en autoría, evidencia y posibilidad de verificación.", "Intermedio"),
("¿Cuál es el predicado en «Mi hermana menor toca el piano»?", ["Mi hermana menor", "hermana menor", "toca el piano", "el piano"], 2, "El predicado expresa lo que se dice del sujeto.", "Básico"),
("¿Qué figura consiste en repetir sonidos al inicio de palabras cercanas?", ["Aliteración", "Metonimia", "Paradoja", "Elipsis"], 0, "La aliteración repite sonidos para crear un efecto expresivo.", "Avanzado"),
("¿Cuál es el propósito de una reseña crítica?", ["Copiar el contenido", "Resumir y valorar una obra con argumentos", "Contar una experiencia personal sin análisis", "Dar órdenes"], 1, "La reseña combina síntesis y valoración razonada.", "Intermedio"),
("¿Qué signo se utiliza para introducir una cita textual breve?", ["Guion largo", "Comillas", "Paréntesis siempre", "Punto y coma"], 1, "Las comillas delimitan las palabras reproducidas literalmente.", "Básico"),
("¿Qué relación expresa «aunque»?", ["Adición", "Concesión", "Causa", "Finalidad"], 1, "«Aunque» introduce una dificultad que no impide lo expresado.", "Intermedio"),
("¿Cuál opción contiene una oración compuesta?", ["La tarde tranquila", "El perro duerme", "Llegué temprano y preparé el material", "¡Qué sorpresa!"], 2, "Tiene dos verbos conjugados unidos por «y».", "Intermedio"),
("¿Qué es una paráfrasis?", ["Repetir exactamente", "Expresar una idea con palabras propias sin cambiar su sentido", "Inventar una idea contraria", "Eliminar la fuente"], 1, "La paráfrasis reformula el contenido conservando su significado.", "Intermedio"),
("En un texto expositivo predomina la intención de…", ["Convencer mediante emociones", "Informar y explicar un tema", "Crear suspenso", "Expresar sentimientos íntimos"], 1, "El texto expositivo organiza información para explicar un asunto.", "Básico"),
("¿Qué elemento del proceso comunicativo recibe el mensaje?", ["Emisor", "Canal", "Receptor", "Código"], 2, "El receptor es quien recibe e interpreta el mensaje.", "Básico"),
("¿Qué caracteriza a una conclusión sólida en un ensayo?", ["Introduce un tema sin relación", "Retoma la tesis y sintetiza los argumentos", "Agrega datos sin explicar", "Copia la introducción"], 1, "La conclusión cierra el razonamiento y reafirma la postura.", "Avanzado")
]
}

READINGS = [
{"id":"lectura1","title":"La ciudad que aprendió a escuchar","category":"Relato","time":"5 min","text":"En una ciudad donde todos caminaban mirando sus pantallas, las conversaciones se habían vuelto breves y distraídas. Una tarde, una estudiante llamada Inés propuso algo sencillo: crear un banco en la plaza donde cualquiera pudiera sentarse a contar una historia y ser escuchado sin interrupciones. Al principio casi nadie se acercó. Después llegó un panadero que habló de su oficio, una abuela que recordó los juegos de su infancia y un joven que compartió sus dudas sobre el futuro. La plaza comenzó a llenarse. Inés comprendió que escuchar no era quedarse en silencio por obligación, sino prestar atención con respeto. Con el tiempo, el banco se convirtió en un punto de encuentro. La ciudad no dejó de usar la tecnología; simplemente aprendió que ninguna pantalla sustituye por completo la presencia y la conversación."},
{"id":"lectura2","title":"El valor de equivocarse","category":"Reflexión","time":"4 min","text":"Cuando Mateo resolvió mal un problema frente al grupo, sintió que todo su esfuerzo había sido inútil. Su profesora le pidió que explicara cómo había pensado. Al revisar cada paso, descubrió que el error no estaba en la operación final, sino en una interpretación inicial. Esa pequeña diferencia cambió su manera de estudiar. Desde entonces, Mateo guardó un cuaderno de errores: anotaba qué había entendido, dónde se había confundido y qué estrategia podía probar después. Sus resultados mejoraron, pero también cambió algo más importante: dejó de considerar cada equivocación como una derrota. Aprendió que equivocarse puede ofrecer información valiosa cuando se analiza con paciencia y se utiliza para mejorar."},
{"id":"lectura3","title":"Una idea para el barrio","category":"Artículo breve","time":"5 min","text":"Los espacios públicos pueden mejorar la vida de una comunidad cuando las personas participan en su cuidado. Un parque limpio y accesible favorece la convivencia, la actividad física y el contacto con la naturaleza. Sin embargo, mantenerlo requiere organización: identificar necesidades, dialogar con autoridades, distribuir tareas y evaluar resultados. Un grupo de jóvenes puede comenzar con acciones pequeñas, como organizar una jornada de limpieza o diseñar carteles para separar residuos. La participación comunitaria no consiste en resolver todos los problemas de una vez, sino en construir acuerdos y sostener acciones posibles. Cuando las personas sienten que un espacio también les pertenece, suelen comprometerse más con su conservación."}
]

ACHIEVEMENTS = {
"first_quiz": ("Primer paso", "Completa tu primer cuestionario", 30),
"ten_correct": ("Mente activa", "Acumula 10 respuestas correctas", 40),
"perfect": ("¡Impecable!", "Consigue 20/20 en un cuestionario", 100),
"five_quizzes": ("Constancia", "Completa cinco cuestionarios", 80),
"five_readings": ("Lector explorador", "Completa las tres lecturas disponibles", 60),
"math_master": ("Mente matemática", "Obtén 20/20 en Matemáticas", 100)
}

def current_user():
    if "user_id" not in session: return None
    with db() as con:
        return con.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user():
            flash("Inicia sesión para entrar a EduPlay.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def rank_for(xp):
    rank = RANKS[0]
    next_rank = None
    for i, item in enumerate(RANKS):
        if xp >= item[1]: rank = item
        elif next_rank is None: next_rank = item
    return rank[0], rank[1], next_rank

def award_achievement(con, user_id, code):
    item = ACHIEVEMENTS.get(code)
    if not item: return 0
    cur = con.execute("INSERT OR IGNORE INTO achievements(user_id,code,earned_at) VALUES(?,?,?)",
                      (user_id, code, datetime.now().isoformat(timespec="seconds")))
    if cur.rowcount:
        con.execute("UPDATE users SET xp=xp+? WHERE id=?", (item[2], user_id))
        return item[2]
    return 0

@app.route("/")
def index():
    return render_template("index.html", user=current_user())

@app.route("/registro", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username","").strip()
        password = request.form.get("password","")
        if len(username) < 3 or len(username) > 24 or len(password) < 8:
            flash("Usa un nombre de 3 a 24 caracteres y una contraseña de al menos 8.", "danger")
        else:
            try:
                with db() as con:
                    con.execute("INSERT INTO users(username,password_hash,created_at) VALUES(?,?,?)",
                                (username, generate_password_hash(password), datetime.now().isoformat(timespec="seconds")))
                flash("Cuenta creada. Ya puedes iniciar sesión.", "success")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("Ese nombre de usuario ya está ocupado.", "danger")
    return render_template("registro.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username","").strip()
        password = request.form.get("password","")
        with db() as con:
            user = con.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session.permanent = True
            return redirect(url_for("panel"))
        flash("Usuario o contraseña incorrectos.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "success")
    return redirect(url_for("index"))

@app.route("/panel")
@login_required
def panel():
    user = current_user()
    with db() as con:
        results = con.execute("SELECT * FROM quiz_results WHERE user_id=? ORDER BY id DESC LIMIT 5", (user["id"],)).fetchall()
        total_quizzes = con.execute("SELECT COUNT(*) n FROM quiz_results WHERE user_id=?", (user["id"],)).fetchone()["n"]
        avg = con.execute("SELECT AVG(score*100.0/total) n FROM quiz_results WHERE user_id=?", (user["id"],)).fetchone()["n"] or 0
        correct = con.execute("SELECT COALESCE(SUM(score),0) n FROM quiz_results WHERE user_id=?", (user["id"],)).fetchone()["n"]
        trophies = con.execute("SELECT code,earned_at FROM achievements WHERE user_id=? ORDER BY id", (user["id"],)).fetchall()
        by_subject = con.execute("SELECT subject, COUNT(*) attempts, ROUND(AVG(score*100.0/total),1) average FROM quiz_results WHERE user_id=? GROUP BY subject", (user["id"],)).fetchall()
    rank, floor, nxt = rank_for(user["xp"])
    progress = 100 if not nxt else min(100, (user["xp"]-floor)*100/(nxt[1]-floor))
    return render_template("panel.html", user=user, rank=rank, next_rank=nxt, progress=progress,
                           total_quizzes=total_quizzes, average=round(avg,1), correct=correct,
                           results=results, trophies=trophies, achievements=ACHIEVEMENTS, by_subject=by_subject)

@app.route("/perfil", methods=["GET","POST"])
@login_required
def perfil():
    user = current_user()
    if request.method == "POST":
        username = request.form.get("username","").strip()
        if len(username) < 3 or len(username) > 24:
            flash("El nombre debe tener entre 3 y 24 caracteres.", "danger")
            return redirect(url_for("perfil"))
        photo = user["photo"]
        if "photo" in request.files and request.files["photo"].filename:
            f = request.files["photo"]
            ext = f.filename.rsplit(".",1)[-1].lower() if "." in f.filename else ""
            if ext not in ALLOWED_EXTENSIONS:
                flash("Formato no válido. Usa PNG, JPG, JPEG o WEBP.", "danger")
                return redirect(url_for("perfil"))
            filename = uuid.uuid4().hex + "." + ext
            f.save(os.path.join(UPLOAD_DIR, filename))
            photo = filename
        if request.form.get("remove_photo") == "1": photo = None
        try:
            with db() as con:
                con.execute("UPDATE users SET username=?, photo=? WHERE id=?", (username, photo, user["id"]))
            flash("Perfil actualizado.", "success")
        except sqlite3.IntegrityError:
            flash("Ese nombre de usuario ya está en uso.", "danger")
        return redirect(url_for("perfil"))
    return render_template("perfil.html", user=user)

@app.route("/quiz/<subject>")
@login_required
def quiz(subject):
    mapping = {"matematicas":"Matemáticas", "lenguaje":"Lenguaje y Español"}
    if subject not in mapping: abort(404)
    title = mapping[subject]
    questions = [{"id":i, "q":q[0], "options":q[1], "difficulty":q[4]} for i,q in enumerate(QUIZZES[title])]
    random.shuffle(questions)
    return render_template("quiz.html", user=current_user(), subject=title, slug=subject, questions=questions)

@app.route("/api/submit-quiz", methods=["POST"])
@login_required
def submit_quiz():
    data = request.get_json(silent=True) or {}
    subject = data.get("subject")
    answers = data.get("answers", {})
    if subject not in QUIZZES or not isinstance(answers, dict): return jsonify({"error":"Solicitud no válida"}), 400
    questions = QUIZZES[subject]
    score, details = 0, []
    for idx, item in enumerate(questions):
        selected = answers.get(str(idx))
        is_correct = isinstance(selected, int) and 0 <= selected < len(item[1]) and selected == item[2]
        score += int(is_correct)
        details.append({"question":item[0], "selected":item[1][selected] if isinstance(selected,int) and 0 <= selected < len(item[1]) else "Sin responder",
                        "correct_answer":item[1][item[2]], "correct":is_correct, "explanation":item[3]})
    base_xp = score * 5 + (50 if score == 20 else 0)
    with db() as con:
        con.execute("INSERT INTO quiz_results(user_id,subject,score,total,xp_earned,details,created_at) VALUES(?,?,?,?,?,?,?)",
                    (current_user()["id"], subject, score, 20, base_xp, json.dumps(details, ensure_ascii=False), datetime.now().isoformat(timespec="seconds")))
        con.execute("UPDATE users SET xp=xp+? WHERE id=?", (base_xp, current_user()["id"]))
        total_quizzes = con.execute("SELECT COUNT(*) n FROM quiz_results WHERE user_id=?", (current_user()["id"],)).fetchone()["n"]
        total_correct = con.execute("SELECT SUM(score) n FROM quiz_results WHERE user_id=?", (current_user()["id"],)).fetchone()["n"] or 0
        bonus = award_achievement(con, current_user()["id"], "first_quiz") if total_quizzes == 1 else 0
        if total_correct >= 10: bonus += award_achievement(con, current_user()["id"], "ten_correct")
        if score == 20:
            bonus += award_achievement(con, current_user()["id"], "perfect")
            if subject == "Matemáticas": bonus += award_achievement(con, current_user()["id"], "math_master")
        if total_quizzes >= 5: bonus += award_achievement(con, current_user()["id"], "five_quizzes")
    return jsonify({"score":score, "total":20, "xp":base_xp+bonus, "details":details, "result_url":url_for("results")})

@app.route("/resultados")
@login_required
def results():
    with db() as con:
        rows = con.execute("SELECT * FROM quiz_results WHERE user_id=? ORDER BY id DESC LIMIT 30", (current_user()["id"],)).fetchall()
    return render_template("resultados.html", user=current_user(), results=rows)

@app.route("/biblioteca")
@login_required
def biblioteca():
    return render_template("biblioteca.html", user=current_user(), readings=READINGS)

@app.route("/lectura/<reading_id>")
@login_required
def lectura(reading_id):
    item = next((r for r in READINGS if r["id"] == reading_id), None)
    if not item: abort(404)
    return render_template("lectura.html", user=current_user(), reading=item)

@app.route("/api/reading-complete", methods=["POST"])
@login_required
def reading_complete():
    reading_id = (request.get_json(silent=True) or {}).get("reading_id")
    if reading_id not in [r["id"] for r in READINGS]: return jsonify({"error":"Lectura no válida"}), 400
    with db() as con:
        cur = con.execute("INSERT OR IGNORE INTO reading_completions(user_id,reading_id,created_at) VALUES(?,?,?)",
                          (current_user()["id"], reading_id, datetime.now().isoformat(timespec="seconds")))
        xp = 20 if cur.rowcount else 0
        if xp: con.execute("UPDATE users SET xp=xp+? WHERE id=?", (xp, current_user()["id"]))
        count = con.execute("SELECT COUNT(*) n FROM reading_completions WHERE user_id=?", (current_user()["id"],)).fetchone()["n"]
        if count >= 3: xp += award_achievement(con, current_user()["id"], "five_readings")
    return jsonify({"xp":xp, "already_completed":cur.rowcount == 0})

@app.route("/recompensas")
@login_required
def rewards():
    user = current_user()
    with db() as con:
        earned = {r["code"] for r in con.execute("SELECT code FROM achievements WHERE user_id=?", (user["id"],)).fetchall()}
    rank, floor, nxt = rank_for(user["xp"])
    return render_template("recompensas.html", user=user, ranks=RANKS, rank=rank, earned=earned, achievements=ACHIEVEMENTS)

@app.errorhandler(413)
def too_large(_):
    flash("La imagen supera el límite de 3 MB.", "danger")
    return redirect(url_for("perfil"))

if __name__ == "__main__":
    app.run(debug=True)
