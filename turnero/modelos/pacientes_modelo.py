import csv
import requests

ARCHIVO_PACIENTES = 'datos/pacientes.csv'
API_PACIENTES_URL = 'https://randomuser.me/api/?format=csv'
lista_turnos = []
ARCHIVO_TURNOS = 'datos/turnos.csv'

def cargar_pacientes():
    try:
        with open(ARCHIVO_PACIENTES, mode='r', newline='') as file:
            reader = csv.DictReader(file)
            return list(reader)
    except FileNotFoundError:
        # Si el archivo no existe, realizar la consulta a la API y almacenar los datos
        pacientes = obtener_datos_pacientes_api()
        guardar_pacientes(pacientes)
        return pacientes

def obtener_datos_pacientes_api(cantidad=10):
    # Realizar la consulta a la API y obtener los datos de los pacientes
    response = requests.get(f'{API_PACIENTES_URL}?results={cantidad}')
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
        print(f"Error en la solicitud a la API: {response.status_code}")
        data = []
    
    contador = 1
    pacientes = []

    for paciente_data in data:
        print(paciente_data.keys())
        # Obtener un ID personalizado
        id_paciente = f'{contador}'

        # Obtener el valor del DNI del médico
        dni_paciente = paciente_data.get('id', {}).get('value', 'DNI Desconocido')

        paciente = {
            'id': id_paciente,
            'dni': dni_paciente,
            'nombre': paciente_data.get('name', {}).get('first', 'Nombre Desconocido'),
            'apellido': paciente_data.get('name', {}).get('last', 'Apellido Desconocido'),
            'telefono': paciente_data.get('phone', 'Teléfono Desconocido'),
            'email': paciente_data.get('email', 'Email Desconocido'),
            'direccion_calle': paciente_data.get('location', {}).get('street', {}).get('name', 'Calle Desconocida'),
            'direccion_numero': paciente_data.get('location', {}).get('street', {}).get('number', 'Número Desconocido'),

        }
        contador += 1
        pacientes.append(paciente)

    return pacientes

def modificar_pacientes(id, dni, nombre, apellido, telefono, email, direccion_calle, direccion_numero):
    lista_pacientes = cargar_pacientes()
    for paciente in lista_pacientes:
        if paciente['id'] == str(id):
            paciente['dni'] = dni
            paciente['nombre'] = nombre
            paciente['apellido'] = apellido
            paciente['telefono'] = telefono
            paciente['email'] = email
            paciente['direccion_calle'] = direccion_calle
            paciente['direccion_numero'] = direccion_numero
            guardar_pacientes(lista_pacientes)
            return paciente
    return None

def guardar_pacientes(pacientes):
    with open(ARCHIVO_PACIENTES, mode='w', newline='', encoding='utf-8') as file:
        fieldnames = ['id', 'dni', 'nombre', 'apellido', 'telefono', 'email', 'direccion_calle', 'direccion_numero']
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        
        # Filtrar los campos del diccionario antes de escribir en el archivo
        writer.writerows({k: v for k, v in paciente.items() if k in fieldnames} for paciente in pacientes)

def obtener_paciente_por_id(id_paciente):
    lista_pacientes = cargar_pacientes()
    for paciente in lista_pacientes:
        if paciente['id'] == str(id_paciente):
            return paciente
    return None

def eliminar_paciente_por_id(id_paciente):
    lista_pacientes = cargar_pacientes()
    paciente_encontrado = None

    # Verificamos si el paciente existe
    for paciente in lista_pacientes:
        if str(paciente['id']) == str(id_paciente):
            paciente_encontrado = paciente
            break

    if paciente_encontrado is None:
        return {'error': 'El paciente no existe.'}, 400

    # Verificamos si el paciente tiene un turno pendiente antes de eliminarlo
    if turnos_pendientes(id_paciente):
        return {'error': 'El paciente tiene turnos pendientes. No se puede eliminar.'}, 400
    else:
        lista_pacientes.remove(paciente_encontrado)
        guardar_pacientes(lista_pacientes)
        return paciente_encontrado

# Hacemos la funcion existe_turnos_csv para evitar el error de importaciones circulares
def existe_turnos_csv():
    global lista_turnos
    try:
        with open(ARCHIVO_TURNOS, mode='r', newline='') as file:
            reader = csv.DictReader(file)
            # Cargamos turnos en memoria
            lista_turnos = list(reader)
            return True
    except FileNotFoundError:
        return False
    
def turnos_pendientes(id_paciente):
    if existe_turnos_csv():
        for turno in lista_turnos:
            if turno['id_paciente'] == str(id_paciente):
                return True
    else:
        return False