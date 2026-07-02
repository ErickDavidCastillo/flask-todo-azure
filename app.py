import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# Instancia obligatoria llamada 'app' para compatibilidad con Azure App Service
app = Flask(__name__)

# Configuración de la base de datos
# Lee la cadena de conexión desde una variable de entorno 'DATABASE_URL'
# Si no está definida (desarrollo local), usa SQLite (sqlite:///tareas.db)
DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL:
    # Corrección para bases de datos PostgreSQL en la nube que usan postgres:// en lugar de postgresql://
    if DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tareas.db'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicialización de la base de datos y herramientas de migración
db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Modelo Tarea requerido por el profesor
class Tarea(db.Model):
    __tablename__ = 'Tarea' # Nombre exacto solicitado para la tabla
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(150), nullable=False)
    descripcion = db.Column(db.String(500), nullable=True)
    completada = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f'<Tarea {self.titulo}>'

# Ruta Principal (Home) - Lista las tareas creadas
@app.route('/')
def index():
    # Obtener todas las tareas de la base de datos
    tareas = Tarea.query.all()
    return render_template('index.html', tareas=tareas)

# Ruta para Crear una nueva Tarea
@app.route('/crear', methods=['POST'])
def crear():
    titulo = request.form.get('titulo')
    descripcion = request.form.get('descripcion')
    
    if titulo:
        nueva_tarea = Tarea(titulo=titulo, descripcion=descripcion, completada=False)
        db.session.add(nueva_tarea)
        db.session.commit()
    
    return redirect(url_for('index'))

# Ruta para cambiar el estado de Completada/Pendiente de una Tarea
@app.route('/completar/<int:id>', methods=['POST'])
def completar(id):
    tarea = Tarea.query.get_or_404(id)
    tarea.completada = not tarea.completada
    db.session.commit()
    return redirect(url_for('index'))

# Ruta para Eliminar una Tarea
@app.route('/eliminar/<int:id>', methods=['POST'])
def eliminar(id):
    tarea = Tarea.query.get_or_404(id)
    db.session.delete(tarea)
    db.session.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Ejecución en modo desarrollo
    app.run(debug=True)
