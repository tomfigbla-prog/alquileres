import unicodedata

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

from modelos import MAX_DUENOS_BASE, MAX_DUENOS_LOCAL, Dueno, Edificio, Local


def _texto_orden(texto):
  """Normaliza tildes y pasa a minúsculas para ordenar alfabéticamente."""
  normalizado = unicodedata.normalize("NFKD", texto or "")
  sin_tildes = "".join(c for c in normalizado if not unicodedata.combining(c))
  return sin_tildes.strip().lower()


class RegistroWin(QWidget):

  def __init__(
      self,
      base_duenos=None,
      edificios=None,
      gastos=None,
      ingresos=None,
      meses_cerrados=None,
  ):
    """Ventana de registro y edición de dueños, edificios y unidades."""
    super().__init__()

    self.base_duenos = base_duenos if base_duenos is not None else {}
    self.edificios = edificios if edificios is not None else {}
    self.gastos = gastos if gastos is not None else []
    self.ingresos = ingresos if ingresos is not None else []
    self.meses_cerrados = meses_cerrados if meses_cerrados is not None else set()

    self.unidad_borrador = None
    self._mapa_combo_a_clave = {}

    self.initUI()
    self.connects()
    self.set_appear()
    self.show()

  def set_appear(self):
    self.setWindowTitle("Registro y Edición - Inmuebles")
    self.resize(1080, 820)
    self.move(80, 40)

  def _configurar_combo(self, combo, ancho_caja=280, ancho_lista=350):
    combo.setMinimumWidth(ancho_caja)
    combo.setSizeAdjustPolicy(QComboBox.AdjustToContents)
    combo.view().setMinimumWidth(ancho_lista)

  def initUI(self):
    """Crea elementos gráficos."""
    # 1. Registro y edición de dueño / cliente
    self.lbl_titulo_dueno = QLabel(
        f"1. Registro / Edición de Dueño (máx. {MAX_DUENOS_BASE})"
    )
    self.combo_editar_dueno = QComboBox()
    self._configurar_combo(self.combo_editar_dueno)
    self.btn_cargar_dueno = QPushButton("Cargar dueño para editar")

    self.line_nombre = QLineEdit()
    self.line_nombre.setPlaceholderText("Nombre")
    self.line_nombre.setMinimumWidth(280)

    self.line_apellido = QLineEdit()
    self.line_apellido.setPlaceholderText("Apellido")
    self.line_apellido.setMinimumWidth(280)

    self.line_correo = QLineEdit()
    self.line_correo.setPlaceholderText("Correo")
    self.line_correo.setMinimumWidth(280)

    self.line_telefono = QLineEdit()
    self.line_telefono.setPlaceholderText("Teléfono")
    self.line_telefono.setMinimumWidth(280)

    self.line_pct_admin = QLineEdit()
    self.line_pct_admin.setPlaceholderText(
        "% administración del cliente (ej. 10 u 8)"
    )
    self.line_pct_admin.setMinimumWidth(280)

    self.btn_guardar_dueno = QPushButton("Guardar / actualizar dueño")

    # 2. Registro de edificio
    self.lbl_titulo_edificio = QLabel("2. Registrar Edificio")
    self.line_nombre_edif = QLineEdit()
    self.line_nombre_edif.setPlaceholderText("Nombre del edificio")
    self.line_nombre_edif.setMinimumWidth(280)

    self.line_ubicacion_edif = QLineEdit()
    self.line_ubicacion_edif.setPlaceholderText("Ubicación del edificio")
    self.line_ubicacion_edif.setMinimumWidth(280)

    self.btn_guardar_edificio = QPushButton("Guardar edificio")

    # 3. Registro y edición de unidad
    self.lbl_titulo_unidad = QLabel("3. Registro / Edición de Unidad")

    self.lbl_sel_edif = QLabel("Edificio al que pertenece:")
    self.combo_edificios = QComboBox()
    self._configurar_combo(self.combo_edificios)
    self.combo_edificios.addItem("-- Sin edificios registrados --")

    self.combo_unidades_guardadas = QComboBox()
    self._configurar_combo(self.combo_unidades_guardadas)
    self.combo_unidades_guardadas.addItem("-- Sin unidades guardadas --")
    self.btn_cargar_unidad = QPushButton("Cargar unidad para editar")

    self.lbl_tipo_unidad = QLabel("Tipo de unidad:")
    self.radio_local = QRadioButton("Local comercial")
    self.radio_apartamento = QRadioButton("Apartamento")
    self.radio_local.setChecked(True)

    self.line_codigo_unidad = QLineEdit()
    self.line_codigo_unidad.setPlaceholderText(
        "Código de la unidad (ej. Apto 3-B o Local 01)"
    )
    self.line_codigo_unidad.setMinimumWidth(280)

    self.line_area = QLineEdit()
    self.line_area.setPlaceholderText("Área en m2 (ej. 120.0)")
    self.line_area.setMinimumWidth(280)

    self.lbl_sel_dueno = QLabel("Propietario:")
    self.combo_duenos = QComboBox()
    self._configurar_combo(self.combo_duenos)

    self.line_porcentaje = QLineEdit()
    self.line_porcentaje.setPlaceholderText("Porcentaje del dueño (ej. 50)")
    self.line_porcentaje.setMinimumWidth(280)

    self.btn_agregar_dueno_unidad = QPushButton("Agregar / actualizar dueño")
    self.btn_quitar_dueno_unidad = QPushButton(
        "Quitar dueño seleccionado de unidad"
    )
    self.btn_guardar_unidad = QPushButton("Guardar unidad")

    # Navegación entre ventanas
    self.btn_ir_ingresos = QPushButton("Ir a Registro de Ingresos")
    self.btn_ir_gastos = QPushButton("Ir a Registro de Gastos")
    self.btn_ir_reporte = QPushButton("Ir a Reporte por Dueño")

    # Panel derecho
    self.lbl_estado = QLabel(
        f"Estado: Listo ({len(self.base_duenos)}/{MAX_DUENOS_BASE} dueños |"
        f" {len(self.edificios)} edificios)."
    )

    self._cargar_combos_iniciales()

    self.l_line = QVBoxLayout()
    self.l_line.setSpacing(4)
    self.r_line = QVBoxLayout()
    self.h_line = QHBoxLayout()

    self.l_line.addWidget(self.lbl_titulo_dueno, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.combo_editar_dueno, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_cargar_dueno, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_nombre, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_apellido, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_correo, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_telefono, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_pct_admin, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_guardar_dueno, alignment=Qt.AlignLeft)

    self.l_line.addWidget(self.lbl_titulo_edificio, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_nombre_edif, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_ubicacion_edif, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_guardar_edificio, alignment=Qt.AlignLeft)

    self.l_line.addWidget(self.lbl_titulo_unidad, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.lbl_sel_edif, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.combo_edificios, alignment=Qt.AlignLeft)
    self.l_line.addWidget(
        self.combo_unidades_guardadas, alignment=Qt.AlignLeft
    )
    self.l_line.addWidget(self.btn_cargar_unidad, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.lbl_tipo_unidad, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.radio_local, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.radio_apartamento, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_codigo_unidad, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_area, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.lbl_sel_dueno, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.combo_duenos, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_porcentaje, alignment=Qt.AlignLeft)
    self.l_line.addWidget(
        self.btn_agregar_dueno_unidad, alignment=Qt.AlignLeft
    )
    self.l_line.addWidget(
        self.btn_quitar_dueno_unidad, alignment=Qt.AlignLeft
    )
    self.l_line.addWidget(self.btn_guardar_unidad, alignment=Qt.AlignLeft)

    self.l_line.addWidget(self.btn_ir_ingresos, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_ir_gastos, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_ir_reporte, alignment=Qt.AlignLeft)

    self.r_line.addWidget(self.lbl_estado, alignment=Qt.AlignTop)

    self.h_line.addLayout(self.l_line)
    self.h_line.addLayout(self.r_line)
    self.setLayout(self.h_line)

  def _claves_duenos_ordenadas(self):
    """Ordena los dueños primero por nombre y luego por apellido."""
    return sorted(
        self.base_duenos.keys(),
        key=lambda clave: (
            _texto_orden(self.base_duenos[clave].nombre),
            _texto_orden(self.base_duenos[clave].apellido),
            _texto_orden(clave),
        ),
    )

  def _etiqueta_dueno(self, clave):
    dueno = self.base_duenos[clave]
    nombre_ap = dueno.nombre_completo()
    if dueno.correo and dueno.correo.lower() != nombre_ap.lower():
      return f"{nombre_ap} ({dueno.correo})"
    return nombre_ap

  def _refrescar_combos_duenos(self):
    """Recarga ambos combos de dueños ordenados y los deja en blanco."""
    self.combo_duenos.blockSignals(True)
    self.combo_editar_dueno.blockSignals(True)

    self.combo_duenos.clear()
    self.combo_editar_dueno.clear()
    self._mapa_combo_a_clave.clear()

    self.combo_duenos.addItem("")
    self.combo_editar_dueno.addItem("")

    for clave_dueno in self._claves_duenos_ordenadas():
      etiqueta = self._etiqueta_dueno(clave_dueno)
      self._mapa_combo_a_clave[etiqueta] = clave_dueno
      self.combo_duenos.addItem(etiqueta)
      self.combo_editar_dueno.addItem(etiqueta)

    self.combo_duenos.setCurrentIndex(0)
    self.combo_editar_dueno.setCurrentIndex(0)

    self.combo_duenos.blockSignals(False)
    self.combo_editar_dueno.blockSignals(False)

  def _clave_desde_combo(self, combo):
    texto = combo.currentText().strip()
    if not texto:
      return None
    if texto in self._mapa_combo_a_clave:
      return self._mapa_combo_a_clave[texto]
    if texto in self.base_duenos:
      return texto
    return None

  def _tipo_seleccionado(self):
    return (
        "Apartamento"
        if self.radio_apartamento.isChecked()
        else "Local comercial"
    )

  def _cargar_combos_iniciales(self):
    if self.edificios:
      self.combo_edificios.clear()
      for nombre_edif in self.edificios:
        self.combo_edificios.addItem(nombre_edif)
      self._actualizar_combo_unidades()

    self._refrescar_combos_duenos()

  def _actualizar_combo_unidades(self):
    self.combo_unidades_guardadas.clear()
    nombre_edif = self.combo_edificios.currentText()
    edificio = self.edificios.get(nombre_edif)
    if edificio and edificio.locales:
      for cod_unidad, unidad in edificio.locales.items():
        self.combo_unidades_guardadas.addItem(
            f"{cod_unidad} ({unidad.tipo_unidad})"
        )
    else:
      self.combo_unidades_guardadas.addItem("-- Sin unidades guardadas --")

  def connects(self):
    self.btn_cargar_dueno.clicked.connect(self.cargar_dueno_para_editar)
    self.btn_guardar_dueno.clicked.connect(self.guardar_dueno)
    self.btn_guardar_edificio.clicked.connect(self.guardar_edificio)
    self.combo_edificios.currentTextChanged.connect(
        self._actualizar_combo_unidades
    )
    self.btn_cargar_unidad.clicked.connect(self.cargar_unidad_para_editar)
    self.btn_agregar_dueno_unidad.clicked.connect(self.agregar_dueno_unidad)
    self.btn_quitar_dueno_unidad.clicked.connect(self.quitar_dueno_unidad)
    self.btn_guardar_unidad.clicked.connect(self.guardar_unidad)
    self.btn_ir_ingresos.clicked.connect(self.ir_a_ingresos)
    self.btn_ir_gastos.clicked.connect(self.ir_a_gastos)
    self.btn_ir_reporte.clicked.connect(self.ir_a_reporte)

  def cargar_dueno_para_editar(self):
    clave = self._clave_desde_combo(self.combo_editar_dueno)
    dueno = self.base_duenos.get(clave) if clave else None
    if not dueno:
      self.lbl_estado.setText(
          "Despliega la lista de dueños y selecciona uno para cargar."
      )
      return

    self.line_nombre.setText(dueno.nombre)
    self.line_apellido.setText(dueno.apellido)
    self.line_correo.setText(dueno.correo)
    self.line_telefono.setText(dueno.telefono)
    self.line_pct_admin.setText(f"{dueno.pct_admin}")
    self.lbl_estado.setText(
        f"Editando dueño: {dueno.resumen()}\n"
        "Modifica los campos (incluyendo % administración) y presiona"
        " 'Guardar / actualizar dueño'."
    )

  def guardar_dueno(self):
    nombre = self.line_nombre.text().strip()
    apellido = self.line_apellido.text().strip()
    correo = self.line_correo.text().strip()
    telefono = self.line_telefono.text().strip()
    texto_admin = self.line_pct_admin.text().strip().replace(",", ".")

    if not nombre or not apellido:
      self.lbl_estado.setText("Escribe al menos nombre y apellido.")
      return

    try:
      pct_admin = float(texto_admin) if texto_admin else 0.0
      if pct_admin < 0 or pct_admin > 100:
        self.lbl_estado.setText(
            "El % de administración debe estar entre 0 y 100."
        )
        return
    except ValueError:
      self.lbl_estado.setText(
          "El % de administración debe ser un número válido."
      )
      return

    clave = correo if correo else f"{nombre} {apellido}"

    if (
        len(self.base_duenos) >= MAX_DUENOS_BASE
        and clave not in self.base_duenos
    ):
      self.lbl_estado.setText(
          f"Límite alcanzado: solo se permiten hasta {MAX_DUENOS_BASE}"
          " posibles dueños."
      )
      return

    es_nuevo = clave not in self.base_duenos
    self.base_duenos[clave] = Dueno(
        nombre, apellido, correo, telefono, pct_admin=pct_admin
    )

    self._refrescar_combos_duenos()

    accion = "guardado" if es_nuevo else "actualizado"
    self.lbl_estado.setText(
        f"Dueño {accion}: {self.base_duenos[clave].resumen()}\n"
        f"Dueños en base: {len(self.base_duenos)}/{MAX_DUENOS_BASE}"
    )
    self.line_nombre.clear()
    self.line_apellido.clear()
    self.line_correo.clear()
    self.line_telefono.clear()
    self.line_pct_admin.clear()

  def guardar_edificio(self):
    nombre_edif = self.line_nombre_edif.text().strip()
    ubicacion = self.line_ubicacion_edif.text().strip()

    if not nombre_edif or not ubicacion:
      self.lbl_estado.setText("Completa el nombre y la ubicación del edificio.")
      return

    if nombre_edif in self.edificios:
      self.lbl_estado.setText(f'El edificio "{nombre_edif}" ya existe.')
      return

    if len(self.edificios) == 0:
      self.combo_edificios.clear()

    self.edificios[nombre_edif] = Edificio(nombre_edif, ubicacion)
    self.combo_edificios.addItem(nombre_edif)
    self.combo_edificios.setCurrentText(nombre_edif)
    self._actualizar_combo_unidades()

    self.lbl_estado.setText(
        f"Edificio registrado: {self.edificios[nombre_edif].resumen()}\n"
        f"Total de edificios: {len(self.edificios)}"
    )
    self.line_nombre_edif.clear()
    self.line_ubicacion_edif.clear()

  def cargar_unidad_para_editar(self):
    nombre_edif = self.combo_edificios.currentText()
    edificio = self.edificios.get(nombre_edif)
    if not edificio or not edificio.locales:
      self.lbl_estado.setText(
          "No hay unidades guardadas en este edificio para editar."
      )
      return

    texto_unidad = self.combo_unidades_guardadas.currentText()
    cod_unidad = texto_unidad.split(" (")[0].strip()
    unidad_guardada = edificio.locales.get(cod_unidad)
    if not unidad_guardada:
      self.lbl_estado.setText("Selecciona una unidad válida para cargar.")
      return

    self.unidad_borrador = unidad_guardada.clonar()
    self.line_codigo_unidad.setText(unidad_guardada.codigo)
    self.line_area.setText(f"{unidad_guardada.area}")
    if unidad_guardada.tipo_unidad == "Apartamento":
      self.radio_apartamento.setChecked(True)
    else:
      self.radio_local.setChecked(True)

    self.lbl_estado.setText(
        f"Cargada para edición: {unidad_guardada.tipo_unidad}"
        f" {unidad_guardada.codigo} ({nombre_edif})\n"
        f"Área: {unidad_guardada.area} m2 | Dueños actuales:"
        f" {unidad_guardada.duenos}\n"
        "Puedes agregar/actualizar porcentajes, quitar dueños y luego"
        " presionar 'Guardar unidad'."
    )

  def _preparar_borrador_unidad(self):
    if not self.edificios:
      return None, "Primero debes crear al menos un edificio en el paso 2."

    nombre_edif = self.combo_edificios.currentText()
    if nombre_edif not in self.edificios:
      return None, "Solo puedes guardar unidades en edificios ya creados."

    codigo = self.line_codigo_unidad.text().strip()
    if not codigo:
      return None, "Escribe el código de la unidad."

    try:
      area = float(self.line_area.text().strip().replace(",", "."))
      if area <= 0:
        return None, "El área debe ser mayor que 0."
    except ValueError:
      return None, "El área debe ser un número válido."

    tipo_unidad = self._tipo_seleccionado()

    if (
        self.unidad_borrador is None
        or self.unidad_borrador.nombre_edificio != nombre_edif
        or self.unidad_borrador.codigo != codigo
    ):
      self.unidad_borrador = Local(
          codigo, area, nombre_edif, tipo_unidad=tipo_unidad
      )
    else:
      self.unidad_borrador.area = area
      self.unidad_borrador.tipo_unidad = tipo_unidad

    return self.unidad_borrador, ""

  def agregar_dueno_unidad(self):
    if not self.base_duenos:
      self.lbl_estado.setText(
          "Primero registra al menos un dueño en el paso 1."
      )
      return

    unidad, err = self._preparar_borrador_unidad()
    if unidad is None:
      self.lbl_estado.setText(err)
      return

    dueno_ref = self._clave_desde_combo(self.combo_duenos)
    if not dueno_ref or dueno_ref not in self.base_duenos:
      self.lbl_estado.setText(
          "Despliega la lista de propietario y selecciona uno."
      )
      return

    try:
      porcentaje = float(self.line_porcentaje.text().strip().replace(",", "."))
    except ValueError:
      self.lbl_estado.setText("El porcentaje debe ser un número válido.")
      return

    ok, msg = unidad.agregar_dueno(dueno_ref, porcentaje)
    if not ok:
      self.lbl_estado.setText(msg)
      return

    suma = unidad.suma_porcentajes()
    restante = max(0.0, 100.0 - suma)
    estado_pct = (
        "100.00% completo -> Ya puedes presionar 'Guardar unidad'."
        if unidad.es_cien_por_ciento()
        else f"Acumulado: {suma:.2f}% | Falta: {restante:.2f}%"
    )

    self.line_porcentaje.clear()
    self.combo_duenos.setCurrentIndex(0)
    self.lbl_estado.setText(
        f"{msg}\n"
        f"Borrador: {unidad.tipo_unidad} {unidad.codigo} | Edificio:"
        f" {unidad.nombre_edificio} | Área: {unidad.area} m2\n"
        f"Dueños ({len(unidad.duenos)}/{MAX_DUENOS_LOCAL}): {unidad.duenos}\n"
        f"{estado_pct}"
    )

  def quitar_dueno_unidad(self):
    unidad, err = self._preparar_borrador_unidad()
    if unidad is None:
      self.lbl_estado.setText(err)
      return

    dueno_ref = self._clave_desde_combo(self.combo_duenos)
    if not dueno_ref:
      self.lbl_estado.setText(
          "Despliega la lista de propietario y selecciona el dueño a quitar."
      )
      return

    ok, msg = unidad.quitar_dueno(dueno_ref)
    if not ok:
      self.lbl_estado.setText(msg)
      return

    suma = unidad.suma_porcentajes()
    restante = max(0.0, 100.0 - suma)
    self.combo_duenos.setCurrentIndex(0)
    self.lbl_estado.setText(
        f"{msg}\n"
        f"Borrador: {unidad.tipo_unidad} {unidad.codigo} | Área:"
        f" {unidad.area} m2\n"
        f"Dueños ({len(unidad.duenos)}/{MAX_DUENOS_LOCAL}): {unidad.duenos}\n"
        f"Acumulado: {suma:.2f}% | Falta: {restante:.2f}%"
    )

  def guardar_unidad(self):
    if not self.edificios:
      self.lbl_estado.setText(
          "No hay edificios creados. Crea un edificio en el paso 2 primero."
      )
      return

    nombre_edif = self.combo_edificios.currentText()
    if nombre_edif not in self.edificios:
      self.lbl_estado.setText(
          "Solo puedes guardar unidades en edificios ya creados."
      )
      return

    unidad, err = self._preparar_borrador_unidad()
    if unidad is None:
      self.lbl_estado.setText(err)
      return

    if not unidad.duenos:
      self.lbl_estado.setText(
          "Agrega al menos un propietario y su porcentaje antes de guardar la"
          " unidad."
      )
      return

    if not unidad.es_cien_por_ciento():
      suma = unidad.suma_porcentajes()
      self.lbl_estado.setText(
          f"No se puede guardar la unidad: la participación suma {suma:.2f}%"
          " y debe completar el 100%."
      )
      return

    edificio = self.edificios[nombre_edif]
    edificio.locales[unidad.codigo] = unidad
    self._actualizar_combo_unidades()

    self.lbl_estado.setText(
        "Unidad guardada / actualizada con éxito.\n"
        f"Edificio: {edificio.nombre} ({edificio.ubicacion})\n"
        f"Tipo: {unidad.tipo_unidad} | Código: {unidad.codigo} | Área:"
        f" {unidad.area} m2\n"
        f"Propietarios: {unidad.duenos} (100.00%)\n"
        f"Unidades en {edificio.nombre}: {len(edificio.locales)}"
    )

    self.unidad_borrador = None
    self.line_codigo_unidad.clear()
    self.line_area.clear()
    self.line_porcentaje.clear()
    self.combo_duenos.setCurrentIndex(0)

  def ir_a_ingresos(self):
    from ingresos_win import IngresosWin

    self.hide()
    self.ing_win = IngresosWin(
        base_duenos=self.base_duenos,
        edificios=self.edificios,
        gastos=self.gastos,
        ingresos=self.ingresos,
        meses_cerrados=self.meses_cerrados,
    )

  def ir_a_gastos(self):
    from gastos_win import GastosWin

    self.hide()
    self.g_win = GastosWin(
        base_duenos=self.base_duenos,
        edificios=self.edificios,
        gastos=self.gastos,
        ingresos=self.ingresos,
        meses_cerrados=self.meses_cerrados,
    )

  def ir_a_reporte(self):
    from reporte_win import ReporteWin

    self.hide()
    self.rep_win = ReporteWin(
        base_duenos=self.base_duenos,
        edificios=self.edificios,
        gastos=self.gastos,
        ingresos=self.ingresos,
        meses_cerrados=self.meses_cerrados,
    )