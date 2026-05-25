[README.md](https://github.com/user-attachments/files/28230752/README.md)
# Documentacion del Portal de Paciente (MedicalCare)

## Estructura por capas
- `logica/`: capa de negocio y acceso a datos.
  - `__init__.py`: marca el paquete.
  - `conexion.py`: configura y abre la conexion MySQL (host/usuario/password/DB).
  - `logica.py`: funciones de negocio (metricas, listados, reservar, reprogramar, cancelar, pagos) y gestion de disponibilidad de horarios.
- `interfaz/`: capa grafica (Tkinter).
  - `interfaz.py`: ventana principal, renders de KPIs, proximas, historial, buscador y modales de reservar/reprogramar/pagar. Delegan a `logica.logica`.

## Flujo rapido de la aplicacion
1. La interfaz pide datos a `logica`:
   - `obtener_metricas` -> KPIs.
   - `obtener_lista_citas` -> proximas (Pendiente/Reprogramada).
   - `obtener_historial_citas` -> historial (Completada/Cancelada/Reprogramada/Pagada).
2. Acciones de usuario:
   - Reservar -> `registrar_nueva_cita` (bloquea el horario elegido y retorna ID).
   - Pagar -> `registrar_comprobante` (registra el pago tras la reserva).
   - Reprogramar -> `reprogramar_cita` (bloquea nuevo horario y libera el anterior).
   - Cancelar -> `cancelar_cita_bd` (libera el horario).
   - Ver Comprobante -> `obtener_comprobante` (muestra detalles del pago).

## Como filtra la busqueda
- En `interfaz/interfaz.py`, funcion `actualizar_lista`, la linea:
  ```python
  citas = [c for c in citas if filtro in c[1].lower()]
  ```
  filtra solo por especialidad (`c[1]`).  
- Si quieres buscar por fecha en lugar de especialidad, cambia esa linea a algo como:
  ```python
  citas = [c for c in citas if filtro in c[3].strftime("%Y-%m-%d")]
  ```
  y ajusta la etiqueta del campo de texto si es necesario.

## Como ejecutar
1. Asegura que MySQL este arriba con la BD `MedicalCareDB` y datos cargados.
2. Ajusta credenciales en `logica/conexion.py` si tu password/host cambian.
3. Desde el root del proyecto:
   ```bash
   python interfaz/interfaz.py
   ```
   (Si prefieres, tambien puedes usar `python -m interfaz.interfaz`, que carga el paquete de forma modular.)

## Notas de estados
- Estados usados: `Pendiente`, `Reprogramada`, `Completada`, `Cancelada`.
- En el historial, el estado `Completada` se visualiza como `Pagada`.
- Reprogramar vuelve a marcar la cita como `Reprogramada` y actualiza los horarios disponibles.
- El flujo de pago es obligatorio tras la reserva para completar el proceso, aunque la cita se guarda como `Pendiente` inicialmente.
