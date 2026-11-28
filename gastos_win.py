from datetime import date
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

from modelos import Gasto, extraer_anio_mes


def _texto_orden(texto):
  normalizado = unicodedata.normalize("NFKD", texto or "")
  sin_tildes = "".join(c for c in normalizado if not unicodedata.combining(c))
  return sin_tildes.strip().lower()


class GastosWin(QWidget):

  def __init__(
      self,
      base_duenos=None,
      edificios=None,
      gastos=None,
      ingresos=None,
      meses_cerrados=None,
  ):
    """Ventana para registrar gastos de unidad o gastos personales de propietario."""
    super().__init__()

    self.base_duenos = base_duenos if base_duenos is not None else {}
    self.edificios = edificios if edificios is not None else {}
    self.gastos = gastos if gastos is not None else []
    self.ingresos = ingresos if ingresos is not None else []
    self.meses_cerrados = meses_cerrados if meses_cerrados is not None else set()

    self._mapa_combo_a_clave = {}

    self.initUI()
    self.connects()
    self.set_appear()
    self.show()

  def set_appear(self):
    self.setWindowTitle("Registro de Gastos - Inmuebles")
    self.resize(1040, 740)
    self.move(110, 70)

  def _configurar_combo(self, combo, ancho_caja=280, ancho_lista=350):
    combo.setMinimumWidth(ancho_caja)
    combo.setSizeAdjustPolicy(QComboBox.AdjustToContents)
    combo.view().setMinimumWidth(ancho_lista)

  def initUI(self):
    """Crea elementos gráficos."""
    self.lbl_titulo = QLabel("Registro de Gastos")

    # 1. Primero: seleccionar si es gasto de unidad o gasto personal
    self.lbl_tipo_gasto = QLabel("1. Selecciona el tipo de gasto:")
    self.radio_gasto_unidad = QRadioButton("Gasto de unidad")
    self.radio_gasto_cliente = QRadioButton("Gasto personal")
    self.radio_gasto_unidad.setChecked(True)

    # Campos para Gasto de unidad
    self.lbl_edif = QLabel("Edificio:")
    self.combo_edificios = QComboBox()
    self._configurar_combo(self.combo_edificios)

    self.lbl_unidad = QLabel("Unidad del edificio:")
    self.combo_unidades = QComboBox()
    self._configurar_combo(self.combo_unidades)

    # Campos para Gasto personal (propietario registrado)
    self.lbl_cliente = QLabel("Propietario:")
    self.combo_clientes = QComboBox()
    self._configurar_combo(self.combo_clientes)
    self._cargar_clientes()

    # Fecha (por defecto la del sistema, editable), concepto y monto
    self.lbl_fecha = QLabel("Fecha del gasto:")
    self.line_fecha = QLineEdit(date.today().isoformat())
    self.line_fecha.setPlaceholderText(
        "Fecha del gasto (AAAA-MM-DD, ej. 2026-11-01)"
    )
    self.line_fecha.setMinimumWidth(280)

    self.line_concepto = QLineEdit()
    self.line_concepto.setPlaceholderText("Concepto del gasto")
    self.line_concepto.setMinimumWidth(280)

    self.line_monto = QLineEdit()
    self.line_monto.setPlaceholderText("Monto del gasto")
    self.line_monto.setMinimumWidth(280)

    self.btn_guardar_linea = QPushButton("Guardar gasto")

    self.btn_volver_registro = QPushButton("Volver a Registro")
    self.btn_ir_ingresos = QPushButton("Ir a Registro de Ingresos")
    self.btn_ir_reporte = QPushButton("Ir a Reporte por Dueño")

    self.lbl_estado = QLabel(
        f"Total de gastos registrados: {len(self.gastos)}"
    )
    self.lbl_lista_gastos = QLabel(self._texto_gastos())

    self._cargar_edificios()
    self._actualizar_estado_campos()

    self.l_line = QVBoxLayout()
    self.l_line.setSpacing(5)
    self.r_line = QVBoxLayout()
    self.h_line = QHBoxLayout()

    self.l_line.addWidget(self.lbl_titulo, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.lbl_tipo_gasto, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.radio_gasto_unidad, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.radio_gasto_cliente, alignment=Qt.AlignLeft)

    self.l_line.addWidget(self.lbl_edif, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.combo_edificios, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.lbl_unidad, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.combo_unidades, alignment=Qt.AlignLeft)

    self.l_line.addWidget(self.lbl_cliente, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.combo_clientes, alignment=Qt.AlignLeft)

    self.l_line.addWidget(self.lbl_fecha, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_fecha, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_concepto, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_monto, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_guardar_linea, alignment=Qt.AlignLeft)

    self.l_line.addWidget(self.btn_volver_registro, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_ir_ingresos, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_ir_reporte, alignment=Qt.AlignLeft)

    self.r_line.addWidget(self.lbl_estado, alignment=Qt.AlignTop)
    self.r_line.addWidget(self.lbl_lista_gastos, alignment=Qt.AlignTop)

    self.h_line.addLayout(self.l_line)
    self.h_line.addLayout(self.r_line)
    self.setLayout(self.h_line)

  def _cargar_clientes(self):
    self.combo_clientes.clear()
    self._mapa_combo_a_clave.clear()
    self.combo_clientes.addItem("")

    claves_ordenadas = sorted(
        self.base_duenos.keys(),
        key=lambda c: (
            _texto_orden(self.base_duenos[c].nombre),
            _texto_orden(self.base_duenos[c].apellido),
            _texto_orden(c),
        ),
    )
    for clave in claves_ordenadas:
      dueno = self.base_duenos[clave]
      nombre_ap = dueno.nombre_completo()
      etiqueta = (
          f"{nombre_ap} ({dueno.correo})"
          if dueno.correo and dueno.correo.lower() != nombre_ap.lower()
          else nombre_ap
      )
      self._mapa_combo_a_clave[etiqueta] = clave
      self.combo_clientes.addItem(etiqueta)

    self.combo_clientes.setCurrentIndex(0)

  def _cargar_edificios(self):
    """Carga los edificios sin seleccionar ninguno por defecto."""
    self.combo_edificios.blockSignals(True)
    self.combo_edificios.clear()
    self.combo_edificios.addItem("")
    for nombre_edif in self.edificios:
      self.combo_edificios.addItem(nombre_edif)
    self.combo_edificios.setCurrentIndex(0)
    self.combo_edificios.blockSignals(False)

    self._cargar_unidades_edificio()

  def _cargar_unidades_edificio(self):
    """Carga las unidades registradas del edificio seleccionado."""
    self.combo_unidades.clear()
    nombre_edif = self.combo_edificios.currentText().strip()
    edificio = self.edificios.get(nombre_edif)

    self.combo_unidades.addItem("")
    if edificio and edificio.locales:
      for cod_unidad, unidad in edificio.locales.items():
        self.combo_unidades.addItem(f"{cod_unidad} ({unidad.tipo_unidad})")
      self.combo_unidades.addItem("GENERAL (Todo el edificio)")
    elif edificio:
      self.combo_unidades.addItem("GENERAL (Todo el edificio)")

    self.combo_unidades.setCurrentIndex(0)

  def _actualizar_estado_campos(self):
    es_personal = self.radio_gasto_cliente.isChecked()

    # Desactivar y ocultar lo relacionado a unidades cuando es gasto personal
    for widget in (
        self.lbl_edif,
        self.combo_edificios,
        self.lbl_unidad,
        self.combo_unidades,
    ):
      widget.setEnabled(not es_personal)
      widget.setVisible(not es_personal)

    # Activar y mostrar la lista de propietarios cuando es gasto personal
    for widget in (self.lbl_cliente, self.combo_clientes):
      widget.setEnabled(es_personal)
      widget.setVisible(es_personal)

    if es_personal:
      self.combo_edificios.setCurrentIndex(0)
      self.combo_unidades.setCurrentIndex(0)
    else:
      self.combo_clientes.setCurrentIndex(0)

  def _texto_gastos(self):
    if not self.gastos:
      return "\nAún no hay gastos guardados."
    lineas = ["\n--- Gastos Guardados ---"]
    for idx, g in enumerate(self.gastos, start=1):
      lineas.append(f"{idx}. {g.resumen()}")
    return "\n".join(lineas)

  def connects(self):
    self.radio_gasto_unidad.toggled.connect(self._actualizar_estado_campos)
    self.radio_gasto_cliente.toggled.connect(self._actualizar_estado_campos)
    self.combo_edificios.currentTextChanged.connect(
        self._cargar_unidades_edificio
    )
    self.btn_guardar_linea.clicked.connect(self.guardar_linea)
    self.btn_volver_registro.clicked.connect(self.volver_registro)
    self.btn_ir_ingresos.clicked.connect(self.ir_a_ingresos)
    self.btn_ir_reporte.clicked.connect(self.ir_a_reporte)

  def guardar_linea(self):
    fecha = self.line_fecha.text().strip()
    anio, mes = extraer_anio_mes(fecha)
    if anio is None or mes is None or not (1 <= mes <= 12):
      self.lbl_estado.setText(
          "Usa una fecha válida (ej. 2026-11-01 o 01/11/2026)."
      )
      return

    concepto = self.line_concepto.text().strip()
    if not concepto:
      self.lbl_estado.setText("Escribe un concepto para el gasto.")
      return

    try:
      monto = float(self.line_monto.text().strip().replace(",", "."))
      if monto <= 0:
        self.lbl_estado.setText("El monto debe ser mayor que 0.")
        return
    except ValueError:
      self.lbl_estado.setText("El monto debe ser un número válido.")
      return

    if self.radio_gasto_cliente.isChecked():
      texto_cli = self.combo_clientes.currentText().strip()
      clave_cli = self._mapa_combo_a_clave.get(texto_cli) or (
          texto_cli if texto_cli in self.base_duenos else None
      )
      if not clave_cli:
        self.lbl_estado.setText(
            "Despliega la lista de Propietario y selecciona uno."
        )
        return
      gasto = Gasto(
          nombre_edificio="PERSONAL",
          codigo_unidad="CLIENTE",
          concepto=concepto,
          monto=monto,
          fecha=fecha,
          clave_dueno=clave_cli,
      )
      self.combo_clientes.setCurrentIndex(0)
    else:
      nombre_edif = self.combo_edificios.currentText().strip()
      if not nombre_edif or nombre_edif not in self.edificios:
        self.lbl_estado.setText(
            "Despliega la lista de Edificio y selecciona uno registrado."
        )
        return

      texto_unidad = self.combo_unidades.currentText().strip()
      if not texto_unidad:
        self.lbl_estado.setText(
            "Despliega la lista de Unidad y selecciona una unidad o GENERAL."
        )
        return

      codigo_unidad = (
          "GENERAL"
          if texto_unidad.startswith("GENERAL")
          else texto_unidad.split(" (")[0].strip()
      )
      gasto = Gasto(
          nombre_edif, codigo_unidad, concepto, monto, fecha=fecha
      )
      self.combo_unidades.setCurrentIndex(0)

    self.gastos.append(gasto)
    self.line_concepto.clear()
    self.line_monto.clear()

    self.lbl_estado.setText(
        f"Gasto guardado ({fecha}).\n"
        f"Total de gastos registrados: {len(self.gastos)}"
    )
    self.lbl_lista_gastos.setText(self._texto_gastos())

  def volver_registro(self):
    from registro_win import RegistroWin

    self.hide()
    self.reg_win = RegistroWin(
        base_duenos=self.base_duenos,
        edificios=self.edificios,
        gastos=self.gastos,
        ingresos=self.ingresos,
        meses_cerrados=self.meses_cerrados,
    )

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