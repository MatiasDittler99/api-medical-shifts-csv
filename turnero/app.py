# Nombre y apellido de los integrantes del grupo: Matías Emanuel Coronel Dittler, Miqueas Hugo Ezequiel Correa y Wanda Yasmin Suárez

from flask import Flask
from controladores.medicos import medicos_bp
from controladores.pacientes import pacientes_bp
from controladores.turnos import turnos_bp
from controladores.agenda_medicos import agenda_medicos_bp
from modelos.agenda_medicos_modelo import inicializar_agenda
from modelos.medicos_modelo import cargar_medicos
from modelos.pacientes_modelo import cargar_pacientes
from modelos.turnos_modelo import cargar_turnos

app = Flask(__name__)

inicializar_agenda()
cargar_medicos()
cargar_pacientes()
cargar_turnos()


# Registrar los blueprints
app.register_blueprint(medicos_bp, url_prefix='/api')
app.register_blueprint(pacientes_bp, url_prefix='/api')
app.register_blueprint(turnos_bp, url_prefix='/api')
app.register_blueprint(agenda_medicos_bp, url_prefix='/api')

if __name__ == '__main__':
    app.run(debug=True)