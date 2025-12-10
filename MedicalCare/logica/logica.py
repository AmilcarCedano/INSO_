import uuid
from datetime import datetime
from . import conexion

def obtener_metricas(id_paciente):
    conn = conexion.conectar()
    if not conn:
        return (0, 0, '--')
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM Cita WHERE idPaciente = %s AND estado IN ('Reprogramada','Pagada')", (id_paciente,))
    pendientes = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM Cita WHERE idPaciente = %s AND estado = 'Completada'", (id_paciente,))
    completadas = cursor.fetchone()[0]
    cursor.execute("\n            SELECT fecha, hora FROM Cita\n            WHERE idPaciente = %s \n            AND estado IN ('Reprogramada','Pagada')\n            ORDER BY fecha ASC, hora ASC LIMIT 1\n        ", (id_paciente,))
    prox = cursor.fetchone()
    texto_prox = 'Sin citas'
    if prox:
        fecha_obj = prox[0]
        hora_obj = (datetime.min + prox[1]).time()
        meses = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']
        texto_prox = f"{fecha_obj.day} {meses[fecha_obj.month - 1]}, {hora_obj.strftime('%H:%M')}"
    conn.close()
    return (pendientes, completadas, texto_prox)

def obtener_lista_citas(id_paciente):
    conn = conexion.conectar()
    citas = []
    if conn:
        cursor = conn.cursor()
        cursor.execute("\n                SELECT C.idCita, M.especialidad, M.nombre, C.fecha, C.hora, C.estado, C.idMedico, CO.idComprobante\n                FROM Cita C\n                JOIN Medico M ON C.idMedico = M.idMedico\n                LEFT JOIN Comprobante CO ON C.idCita = CO.idCita\n                WHERE C.idPaciente = %s AND C.estado IN ('Reprogramada','Pagada')\n                ORDER BY C.fecha ASC\n            ", (id_paciente,))
        citas = cursor.fetchall()
        conn.close()
    return citas

def cancelar_cita_bd(id_cita):
    conn = conexion.conectar()
    if not conn:
        return False
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT idMedico, fecha, hora FROM Cita WHERE idCita=%s', (id_cita,))
        previa = cursor.fetchone()
        if not previa:
            conn.close()
            return False
        prev_medico, prev_fecha, prev_hora = previa
        cursor.execute("UPDATE Cita SET estado = 'Cancelada' WHERE idCita = %s", (id_cita,))
        cursor.execute('UPDATE HorariosDisponibles SET disponible=1 WHERE idMedico=%s AND fecha=%s AND hora=%s', (prev_medico, prev_fecha, prev_hora))
        conn.commit()
        conn.close()
        return True
    except Exception as exc:
        print(f'Error al cancelar: {exc}')
        conn.rollback()
        conn.close()
        return False

def obtener_medicos_disponibles():
    conn = conexion.conectar()
    medicos = []
    mapa = {}
    if conn:
        cursor = conn.cursor()
        cursor.execute('SELECT idMedico, nombre, especialidad FROM Medico')
        for med_id, nombre, especialidad in cursor.fetchall():
            texto = f'{nombre} - {especialidad}'
            medicos.append(texto)
            mapa[texto] = med_id
        conn.close()
    return (medicos, mapa)

def obtener_horarios_medico(id_medico):
    conn = conexion.conectar()
    horarios = []
    mapa = {}
    if conn:
        cursor = conn.cursor()
        cursor.execute('SELECT idHorario, fecha, hora FROM HorariosDisponibles WHERE idMedico=%s AND disponible=1', (id_medico,))
        for h_id, fecha, hora in cursor.fetchall():
            texto = f'{fecha} a las {hora}'
            horarios.append(texto)
            mapa[texto] = {'id_horario': h_id, 'fecha': fecha, 'hora': hora}
        conn.close()
    return (horarios, mapa)

def registrar_nueva_cita(id_paciente, id_medico, datos_horario):
    conn = conexion.conectar()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute('SELECT disponible FROM HorariosDisponibles WHERE idHorario=%s FOR UPDATE', (datos_horario['id_horario'],))
            slot = cursor.fetchone()
            if not slot or not slot[0]:
                conn.close()
                return None
            id_nueva_cita = str(uuid.uuid4())
            cursor.execute("\n                    INSERT INTO Cita (idCita, fecha, hora, estado, idPaciente, idMedico)\n                    VALUES (%s, %s, %s, 'Pendiente', %s, %s)\n                ", (id_nueva_cita, datos_horario['fecha'], datos_horario['hora'], id_paciente, id_medico))
            cursor.execute('UPDATE HorariosDisponibles SET disponible=0 WHERE idHorario=%s', (datos_horario['id_horario'],))
            conn.commit()
            conn.close()
            return id_nueva_cita
        except Exception as exc:
            print(f'Error al agendar: {exc}')
            conn.rollback()
            conn.close()
            return None
    return None

def obtener_historial_citas(id_paciente):
    conn = conexion.conectar()
    citas = []
    if conn:
        cursor = conn.cursor()
        cursor.execute("\n                SELECT C.idCita, M.especialidad, M.nombre, C.fecha, C.hora, C.estado, C.idMedico, CO.idComprobante\n                FROM Cita C\n                JOIN Medico M ON C.idMedico = M.idMedico\n                LEFT JOIN Comprobante CO ON C.idCita = CO.idCita\n                WHERE C.idPaciente = %s AND C.estado IN ('Completada', 'Reprogramada', 'Pagada')\n                ORDER BY C.fecha DESC, C.hora DESC\n            ", (id_paciente,))
        citas = cursor.fetchall()
        conn.close()
    return citas

def reprogramar_cita(id_cita, datos_horario):
    conn = conexion.conectar()
    if not conn:
        return False
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT idMedico, fecha, hora FROM Cita WHERE idCita=%s', (id_cita,))
        previa = cursor.fetchone()
        if not previa:
            conn.close()
            return False
        prev_medico, prev_fecha, prev_hora = previa
        cursor.execute('SELECT disponible FROM HorariosDisponibles WHERE idHorario=%s FOR UPDATE', (datos_horario['id_horario'],))
        slot = cursor.fetchone()
        if not slot or not slot[0]:
            conn.close()
            return False
        cursor.execute("\n                UPDATE Cita\n                SET fecha=%s, hora=%s, estado='Reprogramada'\n                WHERE idCita=%s\n            ", (datos_horario['fecha'], datos_horario['hora'], id_cita))
        cursor.execute('UPDATE HorariosDisponibles SET disponible=0 WHERE idHorario=%s', (datos_horario['id_horario'],))
        if not (prev_fecha == datos_horario['fecha'] and prev_hora == datos_horario['hora']):
            cursor.execute('UPDATE HorariosDisponibles SET disponible=1 WHERE idMedico=%s AND fecha=%s AND hora=%s', (prev_medico, prev_fecha, prev_hora))
        conn.commit()
        conn.close()
        return True
    except Exception as exc:
        print(f'Error al reprogramar: {exc}')
        conn.rollback()
        conn.close()
        return False

def inicializar_tabla_comprobantes():
    conn = conexion.conectar()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute('\n                CREATE TABLE IF NOT EXISTS Comprobante (\n                    idComprobante CHAR(36) PRIMARY KEY,\n                    fechaEmision DATETIME DEFAULT CURRENT_TIMESTAMP,\n                    monto DECIMAL(10, 2) NOT NULL,\n                    idCita CHAR(36) NOT NULL,\n                    FOREIGN KEY (idCita) REFERENCES Cita(idCita) ON DELETE CASCADE\n                )\n                ')
            conn.commit()
            conn.close()
            return True
        except Exception as exc:
            print(f'Error al inicializar tabla Comprobante: {exc}')
            conn.close()
            return False
    return False

def registrar_comprobante(id_cita, monto):
    conn = conexion.conectar()
    if conn:
        try:
            cursor = conn.cursor()
            id_comprobante = str(uuid.uuid4())
            cursor.execute('INSERT INTO Comprobante (idComprobante, monto, idCita) VALUES (%s, %s, %s)', (id_comprobante, monto, id_cita))
            try:
                cursor.execute("UPDATE Cita SET estado = 'Pagada' WHERE idCita = %s", (id_cita,))
            except Exception:
                pass
            conn.commit()
            conn.close()
            return True
        except Exception as exc:
            print(f'Error al registrar comprobante: {exc}')
            conn.rollback()
            conn.close()
            return False
    return False

def obtener_comprobante(id_cita):
    conn = conexion.conectar()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute('SELECT idComprobante, fechaEmision, monto FROM Comprobante WHERE idCita = %s', (id_cita,))
            row = cursor.fetchone()
            conn.close()
            return row
        except Exception as exc:
            print(f'Error al obtener comprobante: {exc}')
            conn.close()
            return None
    return None


class CitaManager:
    def __init__(self, conectar_func=None):
        self._conectar = conectar_func or conexion.conectar

    def obtener_metricas(self, id_paciente):
        return obtener_metricas(id_paciente)

    def obtener_lista_citas(self, id_paciente):
        return obtener_lista_citas(id_paciente)

    def registrar_nueva_cita(self, id_paciente, id_medico, datos_horario):
        return registrar_nueva_cita(id_paciente, id_medico, datos_horario)

    def registrar_comprobante(self, id_cita, monto):
        return registrar_comprobante(id_cita, monto)

    def obtener_comprobante(self, id_cita):
        return obtener_comprobante(id_cita)

    def cancelar_cita(self, id_cita):
        return cancelar_cita_bd(id_cita)

    def reprogramar_cita(self, id_cita, datos_horario):
        return reprogramar_cita(id_cita, datos_horario)
