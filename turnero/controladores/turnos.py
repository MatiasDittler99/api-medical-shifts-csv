from flask import Blueprint, jsonify, request
from modelos.turnos_modelo import obtener_listas_turnos, obtener_turno_por_id, validar_y_añadir_turnos_para_modificar, eliminar_turno

# Crear un Blueprint para turnos
turnos_bp = Blueprint('turnos', __name__)

@turnos_bp.route('/turnos/cargar', methods=['GET'])
def obtener_lista_turnos():
    # Cargar la lista completa de turnos
    lista_completa_turnos = obtener_listas_turnos()

    return jsonify(lista_completa_turnos)

@turnos_bp.route('/turnos/<int:id_medico>', methods=['GET'])
def obtener_detalle_turnos(id_medico):
    turno = obtener_turno_por_id(id_medico)
    if turno != None:
        # Devolvemos el turno encontrado
        return jsonify(turno), 200
    else:
        # Devolvemos un error si no se ha encontrado ningun turno con ese ID
        return jsonify({"error": "No existe una turno con ese ID"}), 404

@turnos_bp.route('/turnos', methods=['POST'])
def añadir_turno_json():
    # Verificamos que se envie un JSON
    if request.is_json:
        # Verificamos que el JSON tenga los campos obligatorios
        if "id_medico" in request.json and "id_paciente" in request.json and "hora_turno" in request.json and "fecha_solicitud":
            # Obtenemos los datos de los turnos
            nuevos_turnos = request.get_json()
            turno_añadido = validar_y_añadir_turnos_para_modificar(nuevos_turnos)
            # Si los turnos se ha añadido correctamente, devolvemos el turno en un formato JSON
            return jsonify(turno_añadido)
        else: # Si no, devolvemos un error
            return jsonify({'error': 'Faltan datos'}), 400
    else: # Si no, devolvemos un error
        return jsonify({'error': 'JSON no válido'}), 400

@turnos_bp.route('/turnos/anular/<int:id_paciente>', methods=['DELETE'])
def anular_turno(id_paciente):
    # Eliminamos al turno por id_paciente
    turno = eliminar_turno(id_paciente)
    # si lo tiene notificamos el problema
    if turno != None:
        # Devolvemos el turno que se elimino
        return jsonify({'Turno': 'Eliminado con exito'}), 200
    else: # Si no se encontro
        return({'error': 'Turno no encontrada'}), 404
