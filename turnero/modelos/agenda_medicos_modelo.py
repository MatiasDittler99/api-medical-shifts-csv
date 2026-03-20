import csv, os
from datetime import datetime, timedelta
from modelos.medicos_modelo import validar_id_medico
ARCHIVO_AGENDA = 'datos/agenda_medicos.csv'
lista_agenda = []
id_agenda = 1

def inicializar_agenda():
    """
    Inicializa la lista de agendas.

    Si existe un archivo CSV con datos de agenda, los importa.
    """
    global id_agenda
    if os.path.exists(ARCHIVO_AGENDA):
        importar_datos_desde_csv()
    else:
        crear_archivo()

def crear_archivo():
    print('No existe archivo de agenda. Creando archivo vacío.')
    with open(ARCHIVO_AGENDA, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['id_medico', 'dia_numero', 'hora_inicio', 'hora_fin', 'fecha_actualizacion'])

def exportar_datos_a_csv():
    """
    Exporta los datos de agenda a un archivo CSV.
    """
    with open(ARCHIVO_AGENDA, 'w', newline='') as csvfile:
        campo_nombres = ['id_medico', 'dia_numero', 'hora_inicio','hora_fin', 'fecha_actualizacion']
        writer = csv.DictWriter(csvfile, fieldnames=campo_nombres)
        writer.writeheader()
        for agenda in lista_agenda:
            writer.writerow(agenda)

def importar_datos_desde_csv():
    """
    Importa los datos de agenda desde un archivo CSV.
    """
    global id_agenda
    global lista_agenda
    with open(ARCHIVO_AGENDA, newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            # Convertimos el ID de cadena a entero
            row['id_medico'] = int(row['id_medico'])
            lista_agenda.append(row) 
    if len(lista_agenda)>0:
        id_agenda= lista_agenda[-1]["id_medico"]+1
    else:
        id_agenda = 1

def obtener_datos_agenda_medicos():
    """
    Devuelve una lista con los datos de la agenda de médicos.
    """
    return lista_agenda

def obtener_agenda_medicos_id_agenda(dia_numero):
    """
    Devuelve los datos de una agenda de médicos dado su ID.
    """
    aux = []
    for agenda in lista_agenda:
        if agenda['dia_numero'] == dia_numero:
            aux.append(agenda)
    if len(aux)>0:
        return aux
    else: 
        return None

def validar_fecha_actualizacion(fecha_actualizacion):
    """
    Verifica si la fecha de actualización está dentro de un rango de 30 días desde la fecha actual.
    """
    print(f"Fecha original: {fecha_actualizacion}")
    
    # Obtener la fecha actual
    fecha_actual = datetime.utcnow().date()
    print(f"Fecha actual: {fecha_actual}")
    
    # Intentar convertir la fecha de actualización
    try:
        fecha_actualizacion = datetime.strptime(fecha_actualizacion, '%Y-%m-%d').date()
        print(f"Fecha convertida: {fecha_actualizacion}")
    except ValueError:
        return False
    
    # Calcular la fecha límite (30 días desde la fecha actual)
    fecha_limite = fecha_actual + timedelta(days=30)
    print(f"Fecha límite: {fecha_limite}")
    
    # Verificar si la fecha de actualización está dentro del rango
    result = fecha_actual <= fecha_actualizacion <= fecha_limite
    print(f"Resultado de la validación: {result}")
    
    return result

def validar_dia_para_modificar(dia_numero):
    """
    Verificamos si el día de hoy es lunes o miercoles, si es asi podemos modificar la agenda.
    """
    dia_actual = datetime.utcnow().weekday()
    if dia_actual == 0 or dia_actual == 2:
        return True
    else:
        return False
    
def añadir_agenda(id_medico, dias_numero, hora_inicio, hora_fin, fecha_actualizacion):
    """
    Añade una nueva agenda de médicos.
    """
    # Verificar si el ID de médico existe
    if not validar_id_medico(id_medico):
        return {'error': 'ID de médico no encontrado'}
    
    # Verificar si la fecha de actualización es válida
    if not validar_fecha_actualizacion(fecha_actualizacion):
        return {'error': 'Fecha de actualización no válida'}
    
    # Resto de tu función añadir_agenda...
    for dia_numero in dias_numero:
        # Crear diccionario con los datos de la agenda
        agenda = {
            'id_medico': id_medico,
            'dia_numero': dia_numero,
            'hora_inicio': hora_inicio,
            'hora_fin': hora_fin,
            'fecha_actualizacion': fecha_actualizacion
        }
        # Añadir la agenda a la lista de agendas
        lista_agenda.append(agenda)
    
    # Exportar los nuevos datos al archivo agenda_medicos.csv
    exportar_datos_a_csv()
    
    # Retornar la agenda nueva
    return agenda

def modificar_agenda(id_agenda, dias_numero, hora_inicio, hora_fin, fecha_actualizacion):
    """
    Modifica una agenda,
    retornando la agenda modificada.
    """
    # Verificar si el ID de médico existe
    if not validar_id_medico(id_agenda):
        return {'error': 'ID de médico no encontrado'}
    
    # Verificar si la fecha de actualización es válida
    if not validar_fecha_actualizacion(fecha_actualizacion):
        return {'error': 'Fecha de actualización no válida'}
    
    # Resto de tu función modificar_agenda...
    for agenda in lista_agenda:
        # Si el id del medico es igual al id_agenda pasado como parámetro
        if agenda['id_medico'] == id_agenda:
            if validar_horario(hora_inicio, hora_fin, id_agenda) == 0:
                # Eliminar las agendas existentes para este médico
                lista_agenda[:] = [x for x in lista_agenda if x['id_medico'] != id_agenda]
                
                # Agregar las nuevas agendas
                for dia_numero in dias_numero:
                    nueva_agenda = {
                        'id_medico': id_agenda,
                        'dia_numero': dia_numero,
                        'hora_inicio': hora_inicio,
                        'hora_fin': hora_fin,
                        'fecha_actualizacion': fecha_actualizacion
                    }
                    lista_agenda.append(nueva_agenda)
                
                # Exportar los nuevos datos al archivo agenda_medicos.csv
                exportar_datos_a_csv()
                
                # Retornar la agenda modificada
                return nueva_agenda
            else:
                return {'error': 'Debe cumplir con un rango de horario para cada paciente'}
    
    # Si no encontramos la agenda, retornar None
    return {'error': 'Agenda no encontrada'}

def validar_horario(hora_inicio, hora_fin, id_agenda):
    # 1 es error de horario
    # 0 es correcto
    # Validamos que la hora_inicio sea menor a la hora_fin
    if hora_inicio > hora_fin:
        return 1
    else:
        # Validamos que esté fuera del rango de una hora
        hora_inicio_split = hora_inicio.split(':')
        hora_fin_split = hora_fin.split(':')
        if int(hora_inicio_split[0]) > 23 or int(hora_fin_split[0]) > 23:
            return 1
        elif int(hora_inicio_split[1]) > 59 or int(hora_fin_split[1]) > 59:
            return 1
        elif (int(hora_inicio_split[0]) + 1 == int(hora_fin_split[0])) and (int(hora_inicio_split[1]) == int(hora_fin_split[1])):
            return 0 
        else:
            # Recorremos los demás horarios en lista_agenda y los comparamos
            for agenda in lista_agenda:
                # Verificamos que el id del medico no sea el mismo que se quiere modificar
                if agenda['id_medico'] != id_agenda:
                    agenda_hora_inicio_split = agenda['hora_inicio'].split(':')
                    agenda_hora_fin_split = agenda['hora_fin'].split(':')

                    if agenda['hora_inicio'] == hora_inicio and agenda['hora_fin'] == hora_fin:
                        return 1
                    elif agenda_hora_inicio_split[0] == hora_inicio_split[0] and agenda_hora_fin_split[0] == hora_fin_split[0]:
                        return 1
                    elif agenda_hora_inicio_split[1] != hora_inicio_split[1] and agenda_hora_fin_split[1] != hora_fin_split[1]:
                        return 1
                    elif (int(agenda_hora_inicio_split[0]) + 1 == int(hora_fin_split[0])) and (int(hora_inicio_split[1]) == int(hora_fin_split[1])):
                        return 0
                    else:
                        return 1
                    
def eliminar_agenda(id_agenda):
    """
    Elimina una agenda por su ID.

    Parameters:
    id_agenda (int): El id_agenda de la agenda a eliminar.
    """
    global lista_agenda
    # Crea una nueva lista sin la agenda a eliminar
    lista_agenda = [agenda for agenda in lista_agenda if agenda["id_medico"] != id_agenda]
    exportar_datos_a_csv()