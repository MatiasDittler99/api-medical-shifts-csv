from flask import Blueprint, jsonify, request
from modelos.pacientes_modelo import cargar_pacientes, guardar_pacientes, modificar_pacientes, obtener_paciente_por_id, eliminar_paciente_por_id

pacientes_bp = Blueprint('pacientes', __name__)

@pacientes_bp.route('/pacientes', methods=['GET'])
def obtener_lista_pacientes():
    # Cargar la lista completa de médicos
    lista_completa_pacientes = cargar_pacientes()

    # Limitar la respuesta a los primeros 10 médicos
    cantidad_a_mostrar = 10
    lista_limitada_pacientes = lista_completa_pacientes[:cantidad_a_mostrar]

    return jsonify(lista_limitada_pacientes)

@pacientes_bp.route('/pacientes/<int:id_paciente>', methods=['GET'])
def obtener_detalle_paciente(id_paciente):
    paciente = obtener_paciente_por_id(id_paciente)
    if paciente:
        return jsonify(paciente)
    return jsonify({'mensaje': 'Paciente no encontrado'}), 404

@pacientes_bp.route('/pacientes', methods=['POST'])
def agregar_paciente():
    if not request.is_json:
        return jsonify({'mensaje': 'Sólo se aceptan peticiones JSON'}), 400
    else:
        if 'dni' in request.json and 'nombre' in request.json and 'apellido' in request.json and 'telefono' in request.json and 'email' in request.json and 'direccion_calle' in request.json and 'direccion_numero' in request.json:
            nuevo_paciente = request.get_json()
            try:
                lista_pacientes = cargar_pacientes()
                nuevo_paciente['id'] = str(len(lista_pacientes) + 1)
                lista_pacientes.append(nuevo_paciente)
                guardar_pacientes(lista_pacientes)
                return jsonify({'mensaje': 'Paciente agregado correctamente'})
            except ValueError as e:
                return jsonify({'error': str(e)}), 400
        else:
            return jsonify({'mensaje': 'Faltan datos necesarios para crear el paciente'}), 400

@pacientes_bp.route('/pacientes/<int:id_paciente>', methods=['PUT'])
def actualizar_paciente(id_paciente):
    if not request.is_json:
        return jsonify({'mensaje': 'Sólo se aceptan peticiones JSON'}), 400
    else:
        if 'dni' in request.json and 'nombre' in request.json and 'apellido' in request.json and 'telefono' in request.json and 'email' in request.json and 'direccion_calle' in request.json and 'direccion_numero' in request.json:
            paciente_actualizado = request.get_json()
            lista_pacientes = cargar_pacientes()
            indice_paciente = next((index for (index, p) in enumerate(lista_pacientes) if p['id'] == str(id_paciente)), None)
            if indice_paciente is not None:
                lista_pacientes[indice_paciente] = paciente_actualizado
                modificar_pacientes(id_paciente, paciente_actualizado['dni'],paciente_actualizado['nombre'],paciente_actualizado['apellido'],paciente_actualizado['telefono'],paciente_actualizado['email'],paciente_actualizado['direccion_calle'],paciente_actualizado['direccion_numero'])
                return jsonify(paciente_actualizado)
            else:
                return jsonify({'mensaje': 'Paciente no encontrado'}), 404
        else:
            return jsonify({'mensaje': 'Faltan datos necesarios para actualizar el paciente'}), 400

@pacientes_bp.route('/pacientes/<int:id_paciente>', methods=['DELETE'])
def eliminar_paciente(id_paciente):
    # Eliminamos al paciente por id_paciente
    paciente = eliminar_paciente_por_id(id_paciente)
    # si lo tiene notificamos el problema
    return jsonify(paciente)