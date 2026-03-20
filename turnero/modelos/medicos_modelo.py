import csv
import requests

ARCHIVO_MEDICOS = 'datos/medicos.csv'
API_MEDICOS_URL = 'https://randomuser.me/api/?format=csv'

def cargar_medicos():
    try:
        with open(ARCHIVO_MEDICOS, mode='r', newline='') as file:
            reader = csv.DictReader(file)
            return list(reader)
    except FileNotFoundError:
        medicos = obtener_datos_medicos_api()
        guardar_medicos(medicos)
        return medicos

def obtener_datos_medicos_api(cantidad=10):
    response = requests.get(f'{API_MEDICOS_URL}?results={cantidad}')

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
            print("Respuesta HTML:", html_data, " deber ser un dato JSON.")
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
    medicos = []

    for medico_data in data:
        print(medico_data.keys())
        # Obtener un ID personalizado
        id_medico = f'{contador}'

        # Utilizar el valor de 'login'->'password' como matrícula si está presente
        password = medico_data.get('login', {}).get('password')

        # Asignar 'password' directamente como matrícula, o un valor por defecto si es None
        matricula = password or 'Sin matrícula'

        # Obtener el valor del DNI del médico
        dni_medico = medico_data.get('id', {}).get('value', 'DNI Desconocido')

        # Filtrar los campos del diccionario antes de agregarlo a la lista
        medico = {
            'id': id_medico,
            'dni': dni_medico,
            'nombre': medico_data.get('name', {}).get('first', 'Nombre Desconocido'),
            'apellido': medico_data.get('name', {}).get('last', 'Apellido Desconocido'),
            'matricula': matricula,
            'telefono': medico_data.get('phone', 'Teléfono Desconocido'),
            'email': medico_data.get('email', 'Email Desconocido'),
            'habilitado': True
        }
        contador += 1
        medicos.append(medico)

    return medicos

def modificar_medicos(id, dni, nombre, apellido, matricula, telefono, email, habilitado):
    lista_medicos = cargar_medicos()
    for medico in lista_medicos:
        if medico['id'] == str(id):
            medico['dni'] = dni
            medico['nombre'] = nombre
            medico['apellido'] = apellido
            medico['matricula'] = matricula
            medico['telefono'] = telefono
            medico['email'] = email
            medico['habilitado'] = habilitado
            guardar_medicos(lista_medicos)
            return medico
    return None

def guardar_medicos(medicos):
    with open(ARCHIVO_MEDICOS, mode='w', newline='', encoding='utf-8') as file:
        fieldnames = ['id', 'dni', 'nombre', 'apellido', 'matricula', 'telefono', 'email', 'habilitado']
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        
        # Filtrar los campos del diccionario antes de escribir en el archivo
        writer.writerows({k: v for k, v in medico.items() if k in fieldnames} for medico in medicos)

def obtener_medico_por_id(id_medico):
    lista_medicos = cargar_medicos()
    for medico in lista_medicos:
        if medico['id'] == str(id_medico):
            return medico
    return None

def inhabilitar_medico(id_medico):
    lista_medicos = cargar_medicos()
    for medico in lista_medicos:
        if medico['id'] == str(id_medico):
            medico['habilitado'] = False
            guardar_medicos(lista_medicos)
            return True
    return False

def habilitar_medico(id_medico):
    lista_medicos = cargar_medicos()
    for medico in lista_medicos:
        if medico['id'] == str(id_medico):
            medico['habilitado'] = True
            guardar_medicos(lista_medicos)
            return True
    return False

def validar_id_medico(id_medico):
    """
    Verifica si el ID de médico existe.
    """
    lista_medicos = cargar_medicos()
    for medico in lista_medicos:
        if medico['id'] == str(id_medico):
            return True
    return False