from flask import Blueprint, jsonify, request
from modelos.medicos_modelo import cargar_medicos, guardar_medicos, obtener_medico_por_id, inhabilitar_medico, modificar_medicos, habilitar_medico

# Crear un Blueprint para médicos
medicos_bp = Blueprint('medicos', __name__)

@medicos_bp.route('/medicos', methods=['GET'])
def obtener_lista_medicos():
    # Cargar la lista completa de médicos
    lista_completa_medicos = cargar_medicos()

    # Limitar la respuesta a los primeros 10 médicos
    cantidad_a_mostrar = 10
    lista_limitada_medicos = lista_completa_medicos[:cantidad_a_mostrar]

    return jsonify(lista_limitada_medicos)

@medicos_bp.route('/medicos/<int:id>', methods=['GET'])
def obtener_detalle_medico(id):
    medico = obtener_medico_por_id(id)
    if medico:
        return jsonify(medico)
    return jsonify({'mensaje': 'Médico no encontrado'}), 404

@medicos_bp.route('/medicos', methods=['POST'])
def agregar_medico():
    if not request.is_json:
        return jsonify({'mensaje': 'Sólo se aceptan peticiones JSON'}), 400
    else:
        if 'dni' in request.json and 'nombre' in request.json and 'apellido' in request.json and 'matricula' in request.json and 'telefono' in request.json and 'email' in request.json and 'habilitado' in request.json:
            nuevo_medico = request.get_json()
            lista_medicos = cargar_medicos()
            nuevo_medico['id'] = len(lista_medicos) + 1
            lista_medicos.append(nuevo_medico)
            guardar_medicos(lista_medicos)
            return jsonify(nuevo_medico), 201
        else:
            return jsonify({'mensaje': 'Faltan datos necesarios para crear el médico'}), 400


@medicos_bp.route('/medicos/<id>', methods=['PUT'])
def actualizar_medico(id):
    if not request.is_json:
        return jsonify({'mensaje': 'Sólo se aceptan peticiones JSON'}), 400
    else:
        if 'dni' in request.json and 'nombre' in request.json and 'apellido' in request.json and 'telefono' in request.json and 'email' in request.json and 'habilitado' in request.json:
            medico_actualizado = request.get_json()
            lista_medicos = cargar_medicos()
            indice_medico = next((index for (index, m) in enumerate(lista_medicos) if m['id'] == id), None)
            if indice_medico is not None:
                lista_medicos[indice_medico] = medico_actualizado
                modificar_medicos(id, medico_actualizado['dni'],medico_actualizado['nombre'],medico_actualizado['apellido'],medico_actualizado['matricula'],medico_actualizado['telefono'],medico_actualizado['email'],medico_actualizado['habilitado'])
                return jsonify(medico_actualizado)
            else:
                return jsonify({'mensaje': 'Médico no encontrado'}), 404
        else:
            return jsonify({'mensaje': 'Faltan datos necesarios para actualizar el médico'}), 400

@medicos_bp.route('/medicos/<int:id>/inhabilitar', methods=['PUT'])
def inhabilitar_medico_endpoint(id):
    resultado = inhabilitar_medico(id)
    if resultado:
        return jsonify({'mensaje': 'Médico inhabilitado correctamente'})
    return jsonify({'mensaje': 'Médico no encontrado'}), 404

@medicos_bp.route('/medicos/<int:id>/habilitar', methods=['PUT'])
def habilitar_medico_endpoint(id):
    resultado = habilitar_medico(id)
    if resultado:
        return jsonify({'mensaje': 'Médico habilitado correctamente'})
    return jsonify({'mensaje': 'Médico no encontrado'}), 404
