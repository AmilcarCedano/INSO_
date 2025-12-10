import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk
import os
import sys
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)
from logica import logica
COLOR_FONDO = '#F4F6F8'
COLOR_BLANCO = '#FFFFFF'
COLOR_AZUL_BTN = '#2E64FE'
COLOR_VERDE_BTN = '#28A745'
COLOR_AZUL_CLARO = '#EBF5FB'
COLOR_ROJO = '#DC3545'
COLOR_NARANJA = '#E67E22'

class SistemaCitasApp:

    def __init__(self, root):
        self.root = root
        self.root.title('MediCare - Portal de Paciente')
        self.root.geometry('1100x750')
        self.root.configure(bg=COLOR_FONDO)
        self.id_paciente = '1111-1111'
        self.modo_historial = False
        self.search_var = tk.StringVar()
        self.search_var.trace_add('write', lambda *_: self.actualizar_lista())
        logica.inicializar_tabla_comprobantes()
        self.construir_interfaz()
        self.actualizar_datos()

    def construir_interfaz(self):
        header = tk.Frame(self.root, bg=COLOR_BLANCO, height=60)
        header.pack(fill='x', side='top')
        tk.Label(header, text='Panel de Paciente', font=('Arial', 16, 'bold'), bg=COLOR_BLANCO, fg='#2C3E50').pack(side='left', padx=20, pady=15)
        tk.Label(header, text='Juan Perez', font=('Arial', 12), bg=COLOR_BLANCO, fg=COLOR_AZUL_BTN).pack(side='right', padx=20)
        self.main_frame = tk.Frame(self.root, bg=COLOR_FONDO)
        self.main_frame.pack(fill='both', expand=True, padx=30, pady=20)
        self.frame_kpis = tk.Frame(self.main_frame, bg=COLOR_FONDO)
        self.frame_kpis.pack(fill='x', pady=(0, 20))
        self.lbl_pendientes = self.crear_tarjeta_base(self.frame_kpis, 'Citas Pendientes', '#007BFF')
        self.lbl_completadas = self.crear_tarjeta_base(self.frame_kpis, 'Citas Completadas', '#28A745')
        self.lbl_proxima = self.crear_tarjeta_base(self.frame_kpis, 'Proxima Cita', '#6F42C1')
        botones_frame = tk.Frame(self.main_frame, bg=COLOR_FONDO)
        botones_frame.pack(fill='x', pady=10)
        btn_reservar = tk.Button(botones_frame, text='Reservar Nueva Cita', bg=COLOR_AZUL_BTN, fg='white', font=('Arial', 12, 'bold'), relief='flat', padx=20, pady=10, cursor='hand2', command=self.abrir_ventana_reserva)
        btn_reservar.pack(side='left', fill='x', expand=True, padx=(0, 10))
        self.btn_historial = tk.Button(botones_frame, text='Ver Historial', bg=COLOR_VERDE_BTN, fg='white', font=('Arial', 12, 'bold'), relief='flat', padx=20, pady=10, cursor='hand2', command=self.toggle_historial)
        self.btn_historial.pack(side='left', fill='x', expand=True, padx=(10, 0))
        list_header = tk.Frame(self.main_frame, bg=COLOR_FONDO)
        list_header.pack(fill='x', pady=(20, 10))
        self.lbl_titulo_lista = tk.Label(list_header, text='Proximas Citas', font=('Arial', 15, 'bold'), bg=COLOR_FONDO, fg='#333')
        self.lbl_titulo_lista.pack(side='left')
        search_frame = tk.Frame(list_header, bg=COLOR_FONDO)
        search_frame.pack(side='right')
        tk.Label(search_frame, text='Buscar por especialidad', font=('Arial', 12), bg=COLOR_FONDO, fg='#333').pack(side='left', padx=(0, 6))
        tk.Entry(search_frame, textvariable=self.search_var, width=32, font=('Arial', 11)).pack(side='left')
        self.lista_container = tk.Frame(self.main_frame, bg=COLOR_FONDO)
        self.lista_container.pack(fill='both', expand=True)
        self.canvas = tk.Canvas(self.lista_container, bg=COLOR_FONDO, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.lista_container, orient='vertical', command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=COLOR_FONDO)
        self.scrollable_frame.bind('<Configure>', lambda e: self.canvas.configure(scrollregion=self.canvas.bbox('all')))
        self.scrollable_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor='nw')
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.bind('<Configure>', lambda e: self.canvas.itemconfig(self.scrollable_window, width=e.width))
        self.canvas.pack(side='left', fill='both', expand=True)
        self.scrollbar.pack(side='right', fill='y')
        self.canvas.bind_all('<MouseWheel>', self._on_mousewheel)

    def crear_tarjeta_base(self, parent, titulo, color):
        card = tk.Frame(parent, bg=COLOR_BLANCO, highlightbackground='#DDD', highlightthickness=1)
        card.pack(side='left', fill='x', expand=True, padx=5, ipady=10)
        tk.Label(card, text=titulo, bg=COLOR_BLANCO, fg='#666').pack(anchor='w', padx=15, pady=(5, 0))
        lbl_valor = tk.Label(card, text='--', font=('Arial', 22, 'bold'), bg=COLOR_BLANCO, fg=color)
        lbl_valor.pack(side='left', padx=15)
        return lbl_valor

    def toggle_historial(self):
        self.modo_historial = not self.modo_historial
        self.btn_historial.config(text='Ver Proximas' if self.modo_historial else 'Ver Historial')
        self.actualizar_lista()

    def actualizar_datos(self):
        pend, comp, prox_txt = logica.obtener_metricas(self.id_paciente)
        self.lbl_pendientes.config(text=str(pend))
        self.lbl_completadas.config(text=str(comp))
        self.lbl_proxima.config(text=prox_txt)
        self.actualizar_lista()

    def actualizar_lista(self):
        citas = logica.obtener_historial_citas(self.id_paciente) if self.modo_historial else logica.obtener_lista_citas(self.id_paciente)
        self.lbl_titulo_lista.config(text='Historial de Citas' if self.modo_historial else 'Proximas Citas')
        filtro = self.search_var.get().strip().lower()
        if filtro:
            citas = [c for c in citas if filtro in c[1].lower()]
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.canvas.yview_moveto(0)
        if not citas:
            texto = 'No hay citas en el historial' if self.modo_historial else 'No hay citas proximas'
            tk.Label(self.scrollable_frame, text=texto, bg=COLOR_FONDO).pack(pady=10)
            if self.modo_historial:
                self.agregar_boton_pdf()
            return
        for cita in citas:
            if self.modo_historial:
                self.dibujar_item_historial(cita)
            else:
                self.dibujar_item_cita(cita)
        if self.modo_historial:
            self.agregar_boton_pdf()

    def dibujar_item_cita(self, datos_cita):
        id_cita, especialidad, medico, fecha, hora, estado, id_medico, id_comprobante = datos_cita
        fecha_str = fecha.strftime('%d/%m/%Y')
        hora_str = (datetime.min + hora).time().strftime('%I:%M %p')
        row = tk.Frame(self.scrollable_frame, bg=COLOR_AZUL_CLARO, pady=2)
        row.pack(fill='x', pady=5)
        inner = tk.Frame(row, bg=COLOR_BLANCO)
        inner.pack(fill='x')
        tk.Frame(inner, bg=COLOR_AZUL_BTN, width=4).pack(side='left', fill='y')
        info = tk.Frame(inner, bg=COLOR_BLANCO, padx=14, pady=12)
        info.pack(side='left', fill='both', expand=True)
        tk.Label(info, text=f'{especialidad} - {medico}', font=('Arial', 12, 'bold'), bg=COLOR_BLANCO).pack(anchor='w')
        tk.Label(info, text=f'{fecha_str} a las {hora_str}', font=('Arial', 11), fg='#666', bg=COLOR_BLANCO).pack(anchor='w')
        if estado == 'Reprogramada':
            tk.Label(info, text='Reprogramada', font=('Arial', 10, 'bold'), fg=COLOR_NARANJA, bg=COLOR_BLANCO).pack(anchor='w', pady=(4, 0))
        actions = tk.Frame(inner, bg=COLOR_BLANCO, padx=10)
        actions.pack(side='right')
        if id_comprobante:
            lbl_ver = tk.Label(actions, text='Ver Comprobante', fg=COLOR_AZUL_BTN, bg=COLOR_BLANCO, font=('Arial', 10, 'bold'), cursor='hand2')
            lbl_ver.pack(pady=(0, 5))
            lbl_ver.bind('<Button-1>', lambda event: self.abrir_ventana_comprobante(id_cita))
        lbl_reprogramar = tk.Label(actions, text='Reprogramar', fg=COLOR_NARANJA, bg=COLOR_BLANCO, font=('Arial', 10, 'bold'), cursor='hand2')
        lbl_reprogramar.pack()
        lbl_reprogramar.bind('<Button-1>', lambda event: self.abrir_ventana_reprogramar(id_cita, id_medico))
        lbl_cancelar = tk.Label(actions, text='Cancelar', fg=COLOR_ROJO, bg=COLOR_BLANCO, font=('Arial', 10, 'bold'), cursor='hand2')
        lbl_cancelar.pack(pady=(4, 0))
        lbl_cancelar.bind('<Button-1>', lambda event: self.accion_cancelar(id_cita))

    def dibujar_item_historial(self, datos_cita):
        id_cita, especialidad, medico, fecha, hora, estado, _id_medico, id_comprobante = datos_cita
        fecha_str = fecha.strftime('%d/%m/%Y')
        hora_str = (datetime.min + hora).time().strftime('%I:%M %p')
        row = tk.Frame(self.scrollable_frame, bg=COLOR_AZUL_CLARO, pady=2)
        row.pack(fill='x', pady=5)
        inner = tk.Frame(row, bg=COLOR_BLANCO)
        inner.pack(fill='x')
        tk.Frame(inner, bg='#6c757d', width=4).pack(side='left', fill='y')
        info = tk.Frame(inner, bg=COLOR_BLANCO, padx=14, pady=12)
        info.pack(side='left', fill='both', expand=True)
        tk.Label(info, text=f'{especialidad} - {medico}', font=('Arial', 12, 'bold'), bg=COLOR_BLANCO).pack(anchor='w')
        tk.Label(info, text=f'{fecha_str} a las {hora_str}', font=('Arial', 11), fg='#666', bg=COLOR_BLANCO).pack(anchor='w')
        texto_estado = 'Pagada' if estado == 'Pagada' else 'Completada' if estado == 'Completada' else estado
        color_estado = COLOR_ROJO if estado == 'Cancelada' else COLOR_NARANJA if estado == 'Reprogramada' else '#28A745'
        tk.Label(info, text=f'Estado: {texto_estado}', font=('Arial', 11, 'bold'), fg=color_estado, bg=COLOR_BLANCO).pack(anchor='w', pady=(5, 0))
        if id_comprobante:
            actions = tk.Frame(inner, bg=COLOR_BLANCO, padx=10)
            actions.pack(side='right', fill='y')
            lbl_ver = tk.Label(actions, text='Ver Comprobante', fg=COLOR_AZUL_BTN, bg=COLOR_BLANCO, font=('Arial', 10, 'bold'), cursor='hand2')
            lbl_ver.pack(pady=10)
            lbl_ver.bind('<Button-1>', lambda event: self.abrir_ventana_comprobante(id_cita))

    def agregar_boton_pdf(self):
        separador = tk.Frame(self.scrollable_frame, bg=COLOR_FONDO, height=10)
        separador.pack(fill='x')
        contenedor = tk.Frame(self.scrollable_frame, bg=COLOR_FONDO)
        contenedor.pack(fill='x', pady=(8, 4))
        tk.Button(contenedor, text='Exportar historial a PDF', bg=COLOR_AZUL_BTN, fg='white', font=('Arial', 12, 'bold'), padx=14, pady=10, relief='flat', cursor='hand2', command=self.generar_pdf_historial).pack(side='right', padx=6, pady=(0, 10))

    def generar_pdf_historial(self):
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import letter
            from reportlab.pdfgen import canvas as pdf_canvas
        except ImportError:
            messagebox.showerror('Dependencia faltante', 'Para generar el PDF instala reportlab:\npip install reportlab')
            return
        historial = logica.obtener_historial_citas(self.id_paciente)
        ruta = filedialog.asksaveasfilename(title='Guardar historial en PDF', defaultextension='.pdf', filetypes=[('Archivo PDF', '*.pdf')], initialfile='historial_citas.pdf')
        if not ruta:
            return
        try:
            pdf = pdf_canvas.Canvas(ruta, pagesize=letter)
            width, height = letter
            pdf.setTitle('Historial de Citas')
            pdf.setFont('Helvetica-Bold', 16)
            pdf.drawString(40, height - 40, 'Historial de Citas')
            pdf.setFont('Helvetica', 11)
            pdf.drawString(40, height - 60, f'Paciente: {self.id_paciente}')
            y = height - 90
            margen_x = 40
            ancho_caja = width - margen_x * 2
            alto_caja = 78
            espacio = 12
            if not historial:
                pdf.setFont('Helvetica', 11)
                pdf.drawString(40, y, 'No hay citas en el historial.')
            else:
                colores_estado = {'Cancelada': colors.HexColor(COLOR_ROJO), 'Reprogramada': colors.HexColor(COLOR_NARANJA), 'Completada': colors.HexColor('#28A745'), 'Pagada': colors.HexColor('#28A745'), 'Pendiente': colors.HexColor('#2E64FE')}
                gris_claro = colors.HexColor('#F7F9FC')
                texto_principal = ('Helvetica-Bold', 12)
                texto_secundario = ('Helvetica', 10)
                for idx, cita in enumerate(historial, 1):
                    _id_cita, especialidad, medico, fecha, hora, estado, _id_medico, id_comprobante = cita
                    hora_str = (datetime.min + hora).time().strftime('%I:%M %p')
                    if y - alto_caja < 50:
                        pdf.showPage()
                        pdf.setFont('Helvetica-Bold', 16)
                        pdf.drawString(40, height - 40, 'Historial de Citas')
                        pdf.setFont('Helvetica', 11)
                        pdf.drawString(40, height - 60, f'Paciente: {self.id_paciente}')
                        y = height - 90
                    caja_y = y - alto_caja
                    pdf.setFillColor(gris_claro)
                    pdf.roundRect(margen_x, caja_y, ancho_caja, alto_caja, radius=8, stroke=0, fill=1)
                    pdf.setFillColor(colores_estado.get(estado, colors.HexColor(COLOR_AZUL_BTN)))
                    pdf.rect(margen_x, caja_y, 8, alto_caja, stroke=0, fill=1)
                    pdf.setFillColor(colors.black)
                    pdf.setFont(*texto_principal)
                    pdf.drawString(margen_x + 16, y - 22, f'{idx}. {especialidad} - {medico}')
                    pdf.setFont(*texto_secundario)
                    pdf.setFillColor(colors.HexColor('#444444'))
                    pdf.drawString(margen_x + 16, y - 38, f"{fecha.strftime('%d/%m/%Y')} a las {hora_str}")
                    pdf.setFillColor(colores_estado.get(estado, colors.HexColor('#555555')))
                    pdf.setFont('Helvetica-Bold', 10)
                    pdf.drawString(margen_x + 16, y - 54, f'Estado: {estado}')
                    y = caja_y - espacio
            pdf.save()
            messagebox.showinfo('PDF generado', f'Historial exportado en:\n{ruta}')
        except Exception as exc:
            messagebox.showerror('Error al generar PDF', f'Ocurrio un problema al exportar:\n{exc}')

    def _on_mousewheel(self, event):
        if hasattr(self, 'canvas'):
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), 'units')

    def accion_cancelar(self, id_cita):
        if messagebox.askyesno('Confirmar', 'Desea cancelar esta cita?'):
            if logica.cancelar_cita_bd(id_cita):
                messagebox.showinfo('Exito', 'Cita cancelada')
                self.actualizar_datos()
            else:
                messagebox.showerror('Error', 'No se pudo cancelar')

    def abrir_ventana_reserva(self):
        lista_medicos_txt, mapa_medicos_ids = logica.obtener_medicos_disponibles()
        mapa_especialidad_medicos = {}
        mapa_nombre_to_id = {}
        for texto in lista_medicos_txt:
            if ' - ' in texto:
                nombre_txt, especialidad = texto.rsplit(' - ', 1)
            else:
                nombre_txt = texto
                especialidad = ''
            mapa_especialidad_medicos.setdefault(especialidad, []).append(nombre_txt)
            mapa_nombre_to_id[nombre_txt] = mapa_medicos_ids.get(texto)
        lista_especialidades = sorted(mapa_especialidad_medicos.keys())

        def abrir_modal_especialidad():
            v = tk.Toplevel(self.root)
            v.title('Elija Especialidad')
            v.geometry('380x160')
            v.configure(bg=COLOR_BLANCO)
            tk.Label(v, text='Seleccione Especialidad', font=('Arial', 12, 'bold'), bg=COLOR_BLANCO).pack(pady=8)
            combo = ttk.Combobox(v, values=lista_especialidades, state='readonly')
            combo.pack(fill='x', padx=20, pady=(0, 10))

            def siguiente():
                esp = combo.get()
                if not esp:
                    messagebox.showwarning('Faltan datos', 'Seleccione una especialidad')
                    return
                v.destroy()
                abrir_modal_medico(esp)
            tk.Button(v, text='Siguiente', bg=COLOR_AZUL_BTN, fg='white', command=siguiente).pack(pady=8)

        def abrir_modal_medico(especialidad):
            v = tk.Toplevel(self.root)
            v.title('Elija Médico')
            v.geometry('380x180')
            v.configure(bg=COLOR_BLANCO)
            tk.Label(v, text=f'Especialidad: {especialidad}', font=('Arial', 11), bg=COLOR_BLANCO).pack(pady=6)
            med_list = mapa_especialidad_medicos.get(especialidad, [])
            combo = ttk.Combobox(v, values=med_list, state='readonly')
            combo.pack(fill='x', padx=20, pady=(0, 10))

            def siguiente_med():
                nombre_med = combo.get()
                if not nombre_med:
                    messagebox.showwarning('Faltan datos', 'Seleccione un médico')
                    return
                id_med = mapa_nombre_to_id.get(nombre_med)
                v.destroy()
                abrir_modal_horario(id_med)
            tk.Button(v, text='Siguiente', bg=COLOR_AZUL_BTN, fg='white', command=siguiente_med).pack(pady=8)

        def abrir_modal_horario(id_medico):
            v = tk.Toplevel(self.root)
            v.title('Elija Horario')
            v.geometry('380x220')
            v.configure(bg=COLOR_BLANCO)
            tk.Label(v, text='Seleccione Horario', font=('Arial', 12, 'bold'), bg=COLOR_BLANCO).pack(pady=8)
            lista_h, mapa_h = logica.obtener_horarios_medico(id_medico)
            combo = ttk.Combobox(v, values=lista_h, state='readonly')
            combo.pack(fill='x', padx=20, pady=(0, 10))

            def confirmar_final():
                txt_hor = combo.get()
                if not txt_hor:
                    messagebox.showwarning('Faltan datos', 'Seleccione un horario')
                    return
                datos_h = mapa_h.get(txt_hor)
                if not datos_h:
                    messagebox.showerror('Error', 'Horario inválido')
                    return
                id_nueva_cita = logica.registrar_nueva_cita(self.id_paciente, id_medico, datos_h)
                if id_nueva_cita:
                    v.destroy()
                    self.actualizar_datos()
                    self.abrir_ventana_pago(id_nueva_cita)
                else:
                    messagebox.showerror('Error', 'No se pudo agendar la cita')
            tk.Button(v, text='Confirmar', bg=COLOR_AZUL_BTN, fg='white', command=confirmar_final).pack(pady=8)
        abrir_modal_especialidad()

    def abrir_ventana_reprogramar(self, id_cita, id_medico_actual):
        ventana = tk.Toplevel(self.root)
        ventana.title('Reprogramar Cita')
        ventana.geometry('400x320')
        ventana.configure(bg=COLOR_BLANCO)
        tk.Label(ventana, text='Reprogramar Cita', font=('Arial', 14, 'bold'), bg=COLOR_BLANCO, fg=COLOR_NARANJA).pack(pady=15)
        form = tk.Frame(ventana, bg=COLOR_BLANCO, padx=20)
        form.pack(fill='both')
        tk.Label(form, text='Horario:', bg=COLOR_BLANCO).pack(anchor='w')
        combo_horarios = ttk.Combobox(form, state='readonly')
        combo_horarios.pack(fill='x', pady=(0, 20))
        lista_h, mapa_h = logica.obtener_horarios_medico(id_medico_actual)
        self.mapa_horarios_actual = mapa_h
        combo_horarios['values'] = lista_h

        def confirmar():
            txt_hor = combo_horarios.get()
            if not txt_hor:
                messagebox.showwarning('Faltan datos', 'Seleccione horario')
                return
            datos_h = self.mapa_horarios_actual.get(txt_hor)
            if not datos_h:
                messagebox.showerror('Error', 'Seleccione un horario valido')
                return
            exito = logica.reprogramar_cita(id_cita, datos_h)
            if exito:
                messagebox.showinfo('Exito', 'Cita reprogramada')
                ventana.destroy()
                self.actualizar_datos()
            else:
                messagebox.showerror('Error', 'No se pudo reprogramar')
        tk.Button(ventana, text='GUARDAR CAMBIO', bg=COLOR_NARANJA, fg='white', font=('Arial', 10, 'bold'), command=confirmar).pack(fill='x', padx=20, pady=10)

    def abrir_ventana_pago(self, id_cita):
        ventana = tk.Toplevel(self.root)
        ventana.title('Realizar Pago')
        ventana.geometry('400x450')
        ventana.configure(bg=COLOR_BLANCO)
        tk.Label(ventana, text='Pago de Consulta', font=('Arial', 14, 'bold'), bg=COLOR_BLANCO, fg=COLOR_AZUL_BTN).pack(pady=15)
        form = tk.Frame(ventana, bg=COLOR_BLANCO, padx=20)
        form.pack(fill='both')
        tk.Label(form, text='Monto a Pagar:', bg=COLOR_BLANCO, font=('Arial', 10, 'bold')).pack(anchor='w')
        tk.Label(form, text='$50.00', bg=COLOR_BLANCO, font=('Arial', 12), fg=COLOR_VERDE_BTN).pack(anchor='w', pady=(0, 10))
        tk.Label(form, text='Numero de Tarjeta:', bg=COLOR_BLANCO).pack(anchor='w')
        tk.Entry(form, width=30).pack(fill='x', pady=(0, 10))
        tk.Label(form, text='Nombre en la Tarjeta:', bg=COLOR_BLANCO).pack(anchor='w')
        tk.Entry(form, width=30).pack(fill='x', pady=(0, 10))
        row = tk.Frame(form, bg=COLOR_BLANCO)
        row.pack(fill='x')
        tk.Label(row, text='Exp (MM/YY):', bg=COLOR_BLANCO).pack(side='left')
        tk.Entry(row, width=10).pack(side='left', padx=5)
        tk.Label(row, text='CVV:', bg=COLOR_BLANCO).pack(side='left', padx=(10, 0))
        tk.Entry(row, width=5).pack(side='left', padx=5)

        def procesar_pago():
            if logica.registrar_comprobante(id_cita, 50.0):
                messagebox.showinfo('Pago Exitoso', 'El pago se ha registrado correctamente.')
                ventana.destroy()
                self.abrir_ventana_comprobante(id_cita)
                self.actualizar_datos()
            else:
                messagebox.showerror('Error', 'No se pudo procesar el pago.')
        tk.Button(ventana, text='PAGAR $50.00', bg=COLOR_VERDE_BTN, fg='white', font=('Arial', 12, 'bold'), command=procesar_pago).pack(fill='x', padx=20, pady=20)

    def abrir_ventana_comprobante(self, id_cita):
        comp = logica.obtener_comprobante(id_cita)
        if not comp:
            messagebox.showerror('Error', 'No se encontro comprobante.')
            return
        id_comp, fecha, monto = comp
        ventana = tk.Toplevel(self.root)
        ventana.title('Comprobante de Pago')
        ventana.geometry('350x400')
        ventana.configure(bg=COLOR_BLANCO)
        tk.Label(ventana, text='Comprobante de Pago', font=('Arial', 16, 'bold'), bg=COLOR_BLANCO, fg='#333').pack(pady=20)
        info = tk.Frame(ventana, bg=COLOR_AZUL_CLARO, padx=20, pady=20)
        info.pack(fill='both', padx=20)
        tk.Label(info, text='Monto Pagado:', bg=COLOR_AZUL_CLARO, fg='#666').pack(anchor='w')
        tk.Label(info, text=f'${monto}', bg=COLOR_AZUL_CLARO, font=('Arial', 18, 'bold'), fg=COLOR_VERDE_BTN).pack(anchor='w', pady=(0, 10))
        tk.Label(info, text='Fecha:', bg=COLOR_AZUL_CLARO, fg='#666').pack(anchor='w')
        tk.Label(info, text=str(fecha), bg=COLOR_AZUL_CLARO, font=('Arial', 10)).pack(anchor='w', pady=(0, 10))
        tk.Label(info, text='ID Comprobante:', bg=COLOR_AZUL_CLARO, fg='#666').pack(anchor='w')
        tk.Label(info, text=id_comp, bg=COLOR_AZUL_CLARO, font=('Arial', 8), wraplength=250).pack(anchor='w')
        tk.Button(ventana, text='Cerrar', command=ventana.destroy, bg='#333', fg='white').pack(pady=20)
if __name__ == '__main__':
    root = tk.Tk()
    app = SistemaCitasApp(root)
    root.mainloop()