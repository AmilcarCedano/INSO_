import mysql.connector
from tkinter import messagebox
DB_CONFIG = {'host': 'localhost', 'user': 'root', 'password': 'Almi', 'database': 'MedicalCareDB'}

def conectar():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        print(f'Error de conexion: {err}')
        messagebox.showerror('Error BD', f'No se pudo conectar a la Base de Datos: {err}')
        return None