import csv
import requests
from datetime import datetime, timedelta
from modelos.medicos_modelo import obtener_medico_por_id
from modelos.pacientes_modelo import obtener_paciente_por_id
from modelos.agenda_medicos_modelo import obtener_datos_agenda_medicos

ARCHIVO_TURNOS = 'datos/turnos.csv'
API_TURNOS_URL = 'https://randomuser.me/api/'
lista_turnos = []

def cargar_turnos():
    global lista_turnos

    try:
        with open(ARCHIVO_TURNOS, mode='r', newline='') as file:
            lista_turnos = list(csv.DictReader(file))
    except FileNotFoundError:
        # Si el archivo no existe, realizar la consulta a la API y almacenar los datos
        lista_turnos = obtener_nuevos_turnoss_api()

def obtener_listas_turnos():
    return lista_turnos

def exportar_datos_a_csv():
    global lista_turnos
    """
    Exporta los datos de agenda a un archivo CSV.
    """
    # Verificar si lista_turnos tiene datos antes de continuar
    if lista_turnos is None:
        print("Error: lista_turnos es None. No hay datos para exportar.")
        return

    with open(ARCHIVO_TURNOS, 'w', newline='') as csvfile:
        campo_nombres = ['id_medico', 'id_paciente', 'hora_turno', 'fecha_solicitud']
        writer = csv.DictWriter(csvfile, fieldnames=campo_nombres)
        writer.writeheader()
        for turno in lista_turnos:
            writer.writerow(turno)

def obtener_nuevos_turnoss_api():
    global lista_turnos
    # Realizar la consulta a la API y obtener los datos de los turnos
    response = requests.get(API_TURNOS_URL)

    if response.status_code == 200:
        # Obtener el tipo de contenido de la respuesta
        content_type = response.headers.get('Content-Type', '')

        # Verificar el tipo de contenido
        if 'application/json' in content_type:
            # La respuesta es de tipo JSON
            data = response.json().get('results', [])
            print("Respuesta JSON:", data)
        elif 'text/html' in content_type:
            # La respuesta es de tipo HTML
            html_data = response.text
            print("Respuesta HTML:", html_data)
        elif 'application/xml' in content_type or 'text/xml' in content_type:
            # La respuesta es de tipo XML
            print(f'Respuesta XML: {response.text}, deber ser un dato JSON.')
        else:
            # Otro tipo de contenido
            print(f"Tipo de contenido no manejado: {content_type}")
    else:
        print(f"Error en la solicitud. Código de estado: {response.status_code}")
        data = []

    for turnos_data in data:
        # Acceder a las claves correctas según la estructura de tu data
        id_medico = turnos_data.get('id', {}).get('value', '')
        id_paciente = turnos_data.get('id', {}).get('name', '')
        
        # Aquí asumí que 'dob' es la clave que contiene la fecha y hora
        fecha_solicitud_hora_turno = turnos_data.get('dob', {}).get('date', '')
        fecha_solicitud, hora_turno = fecha_solicitud_hora_turno.split('T') if fecha_solicitud_hora_turno else ('', '')

        turno = {
            'id_medico': id_medico,
            'id_paciente': id_paciente,
            'hora_turno': hora_turno,
            'fecha_solicitud': fecha_solicitud
        }
        lista_turnos.append(turno)

    exportar_datos_a_csv()   

def obtener_turno_por_id(id_medico):
    return [turno for turno in lista_turnos if turno['id_medico'] == str(id_medico)]

def validar_fecha_turno(fecha_turno):
    if fecha_turno > (datetime.now() + timedelta(days=30)):
        return {'mensaje': 'La fecha del turno debe estar dentro de los próximos 30 días'}, 400
    return None

def validar_medico(id_medico):
    medico = obtener_medico_por_id(id_medico)
    if medico is None:
        return {'mensaje': 'El médico no existe'}, 400
    if not medico['habilitado']:
        return {'mensaje': 'El médico no está habilitado para dar turnos'}, 400
    return None

def validar_paciente(id_paciente):
    paciente = obtener_paciente_por_id(id_paciente)
    if paciente is None:
        return {'mensaje': 'El paciente no existe'}, 400
    return None

def validar_dia_trabajo(id_medico, fecha_turno):
    dia_semana_turno = str(fecha_turno.weekday())
    agenda = obtener_datos_agenda_medicos()

    medico_trabaja = any(
        (dia_semana_turno in str(medico['dia_numero'])) and (id_medico == medico['id_medico'])
        for medico in agenda
    )

    if not medico_trabaja:
        return {'mensaje': 'El médico no trabaja en el día solicitado'}, 400
    return None

def validar_horario_turno(id_medico, hora_turno):
    agenda = obtener_datos_agenda_medicos()

    medico_deseado = None
    for elemento in agenda:
        if elemento['id_medico'] == id_medico:
            medico_deseado = elemento
            break

    if medico_deseado:
        hora_inicio = datetime.strptime(medico_deseado['hora_inicio'], '%H:%M').time()
        hora_fin = datetime.strptime(medico_deseado['hora_fin'], '%H:%M').time()

        if hora_inicio <= hora_turno <= hora_fin:
            return None  # La validación es exitosa
        else:
            return {'mensaje': 'El horario del turno está fuera del rango de atención del médico específico'}, 400

    return {'mensaje': 'No se encontró al médico especificado en la agenda'}, 404


def validar_turno_existente(id_medico, hora_turno, fecha_solicitud):
    turnos_medico = obtener_turnos_medico(id_medico, hora_turno, fecha_solicitud)
    if turnos_medico:
        return {'mensaje': 'Ya existe un turno para ese horario y fecha'}, 400
    return None

def registrar_turno(nuevos_turnos):
    lista_turnos.append(nuevos_turnos)
    exportar_datos_a_csv()
    return nuevos_turnos, 201

def validar_turno_repetido(id_medico, hora_turno, fecha_solicitud):
    for turno in lista_turnos:
        if (
            turno['id_medico'] == id_medico
            and turno['hora_turno'] == hora_turno
            and turno['fecha_solicitud'] == fecha_solicitud
        ):
            return True  # El turno ya existe

    return False  # El turno no existe

def validar_y_añadir_turnos_para_modificar(nuevos_turnos):
    fecha_turno = datetime.strptime(nuevos_turnos['fecha_solicitud'], '%Y-%m-%d')
    validacion_fecha = validar_fecha_turno(fecha_turno)
    if validacion_fecha:
        return validacion_fecha

    validacion_medico = validar_medico(nuevos_turnos['id_medico'])
    if validacion_medico:
        return validacion_medico

    validacion_paciente = validar_paciente(nuevos_turnos['id_paciente'])
    if validacion_paciente:
        return validacion_paciente

    validacion_dia_trabajo = validar_dia_trabajo(nuevos_turnos['id_medico'], fecha_turno)
    if validacion_dia_trabajo:
        return validacion_dia_trabajo

    hora_turno = datetime.strptime(nuevos_turnos['hora_turno'], '%H:%M').time()

    # Validar que el turno sea cada 15 minutos
    if hora_turno.minute % 15 != 0:
        return "El turno debe ser programado en intervalos de 15 minutos."

    validacion_horario_turno = validar_horario_turno(nuevos_turnos['id_medico'], hora_turno)
    if validacion_horario_turno:
        return validacion_horario_turno

    # Validar que no se pueda agregar más de una vez el mismo turno
    if validar_turno_repetido(nuevos_turnos['id_medico'], nuevos_turnos['hora_turno'], nuevos_turnos['fecha_solicitud']):
        return "Ya existe un turno programado para ese médico en esa fecha y hora."

    validacion_turno_existente = validar_turno_existente(nuevos_turnos['id_medico'], nuevos_turnos['hora_turno'], nuevos_turnos['fecha_solicitud'])
    if validacion_turno_existente:
        return validacion_turno_existente

    return registrar_turno(nuevos_turnos)

def obtener_turnos_medico(id_medico, hora_turno, fecha_solicitud):
    for turno in lista_turnos:
        if str(id_medico) == turno['id_medico'] and hora_turno == turno['hora_turno'] and fecha_solicitud == turno['fecha_solicitud']:
            return True  # Retorna True si encuentra un turno que coincide

    return False  # Retorna False si no se encuentra ningún turno que coincida

def eliminar_turno(id_paciente):
    global lista_turnos
    lista_turnos = [turno for turno in lista_turnos if turno['id_paciente']!= str(id_paciente)]
    exportar_datos_a_csv()
    return lista_turnos, 200