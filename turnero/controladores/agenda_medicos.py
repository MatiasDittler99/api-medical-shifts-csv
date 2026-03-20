from flask import Blueprint, jsonify, request
from modelos.agenda_medicos_modelo import obtener_datos_agenda_medicos, obtener_agenda_medicos_id_agenda, añadir_agenda, modificar_agenda, eliminar_agenda, validar_dia_para_modificar

# Crear un Blueprint para agenda_medicos
agenda_medicos_bp = Blueprint('agenda_medicos', __name__)

@agenda_medicos_bp.route('/agenda_medicos', methods=['GET'])
def obtener_agenda_medicos():
    return jsonify(obtener_datos_agenda_medicos())

@agenda_medicos_bp.route('/agenda_medicos/<int:dia_numero>', methods=['GET'])
def obtener_agenda_medicos_id(dia_numero):
    agenda = obtener_agenda_medicos_id_agenda(dia_numero)
    if agenda != None:
        # Devolvemos la agenda encontrada
        return jsonify(agenda), 200
    else:
        # Devolvemos un error si no se ha encontrado ninguna agenda con ese ID
        return jsonify({"error": "No existe una agenda con ese ID"}), 404
    
@agenda_medicos_bp.route('/agenda_medicos', methods=['POST'])
def añadir_agenda_json():
    # Verificamos que se envie un JSON
    if request.is_json:
        # Verificamos que el JSON tenga los campos obligatorios
        if "id_medico" in request.json and "dia_numero" in request.json and "hora_inicio" in request.json and "hora_fin" in request.json and "fecha_actualizacion" in request.json:
            # Obtenemos los datos de la agenda
            nuevaAgenda = request.get_json()
            if validar_dia_para_modificar(nuevaAgenda["dia_numero"]):
                # Añadimos una agenda nueva a la lista de agendas
                agendaAniadida = añadir_agenda(nuevaAgenda['id_medico'], nuevaAgenda["dia_numero"], nuevaAgenda["hora_inicio"], nuevaAgenda["hora_fin"], nuevaAgenda["fecha_actualizacion"])
                # Si la agenda se ha añadido correctamente, devolvemos la persona en un formato JSON
                return jsonify(agendaAniadida), 201
            else:
                return jsonify({"error": "Solamente se pueden modificar dias lunes y miercoles, gracias"}), 400
        else: # Si no, devolvemos un error
            return jsonify({'error': 'Faltan datos'}), 400
    else: # Si no, devolvemos un error
        return jsonify({'error': 'JSON no válido'}), 400

@agenda_medicos_bp.route('/agenda_medicos/<int:id_agenda>', methods=['PUT'])
def modificar_agenda_medicos_json(id_agenda):
    # Verificamos que se envíe un JSON
    if request.is_json:
        # Verificamos que el JSON tenga los campos obligatorios
        if "dia_numero" in request.json and "hora_inicio" in request.json and "hora_fin" in request.json and "fecha_actualizacion" in request.json:
            # Obtenemos los datos de la agenda
            agenda = request.get_json()
            # Obtenemos la persona por id
            agenda_a_modificar = modificar_agenda(id_agenda, agenda["dia_numero"], agenda["hora_inicio"], agenda["hora_fin"], agenda["fecha_actualizacion"])
            # Si la agenda existe
            if agenda_a_modificar!= None:
                if agenda_a_modificar != 1:
                    # Devolvemos la agenda en un formato JSON
                    return jsonify(agenda_a_modificar), 200
                else:
                    # si es igual a1 significa que hay un error en el horario
                    return jsonify({'error': 'Debe cumplir con un rango de horario cada paciente'}), 400
            else: # Si no, devolvemos un error
                return jsonify({'error': 'agenda no encontrado'}), 404
        else: # Si no, devolvemos un error
            return jsonify({'error': 'Faltan datos'}), 400
    else: # Si no, devolvemos un error
        return jsonify({'error': 'JSON no válido'}), 400

@agenda_medicos_bp.route('/agenda_medicos/<int:id_agenda>', methods=['DELETE'])
def eliminar_agenda_json(id_agenda):
    # Eliminamos a la agenda por id_agenda
    agenda = eliminar_agenda(id_agenda)
    # si lo tiene notificamos el problema
    if agenda != None:
        # Devolvemos la agenda que se elimino
        return jsonify({'Agenda': 'Eliminada con exito'}), 200
    else: # Si no se encontro
        return({'error': 'Agenda no encontrada'}), 404