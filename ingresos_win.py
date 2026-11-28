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

from modelos import Ingreso, extraer_anio_mes


def _texto_orden(texto):
  normalizado = unicodedata.normalize("NFKD", texto or "")
  sin_tildes = "".join(c for c in normalizado if not unicodedata.combining(c))
  return sin_tildes.strip().lower()


class IngresosWin(QWidget):

  def __init__(
      self,
      base_duenos=None,
      edificios=None,
      gastos=None,
      ingresos=None,
      meses_cerrados=None,
  ):
    """Ventana para registrar ingresos de unidad (alquiler) o ingresos personales/de cliente."""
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
    self.setWindowTitle("Registro de Ingresos - Inmuebles")
    self.resize(1040, 760)
    self.move(110, 70)

  def _configurar_combo(self, combo, ancho_caja=280, ancho_lista=350):
    combo.setMinimumWidth(ancho_caja)
    combo.setSizeAdjustPolicy(QComboBox.AdjustToContents)
    combo.view().setMinimumWidth(ancho_lista)

  def initUI(self):
    """Crea elementos gráficos."""
    self.lbl_titulo = QLabel("Registro de Ingresos")

    self.lbl_origen = QLabel("Tipo de ingreso:")
    self.radio_ingreso_unidad = QRadioButton("Ingreso de unidad (alquiler)")
    self.radio_ingreso_cliente = QRadioButton(
        "Ingreso personal / del cliente (servicio o venta)"
    )
    self.radio_ingreso_unidad.setChecked(True)

    self.lbl_edif = QLabel("Edificio:")
    self.combo_edificios = QComboBox()
    self._configurar_combo(self.combo_edificios)

    self.lbl_unidad = QLabel("Unidad (Local / Apartamento):")
    self.combo_unidades = QComboBox()
    self._configurar_combo(self.combo_unidades)

    self.lbl_cliente = QLabel("Cliente / Dueño (para ingreso personal):")
    self.combo_clientes = QComboBox()
    self._configurar_combo(self.combo_clientes)
    self._cargar_clientes()

    self.lbl_fecha = QLabel("Fecha de cobro:")
    self.line_fecha = QLineEdit(date.today().isoformat())
    self.line_fecha.setPlaceholderText(
        "Fecha de cobro (AAAA-MM-DD, ej. 2026-10-15)"
    )
    self.line_fecha.setMinimumWidth(280)

    self.lbl_modalidad = QLabel("Clasificación del alquiler (si es unidad):")
    self.radio_mensual = QRadioButton(
        "Alquiler mensual (contrato / adelantado / atrasado)"
    )
    self.radio_por_dia = QRadioButton("Alquiler por día (temporada)")
    self.radio_mensual.setChecked(True)

    self.line_dias = QLineEdit()
    self.line_dias.setPlaceholderText(
        "Cantidad de días (si es por día, ej. 5)"
    )
    self.line_dias.setMinimumWidth(280)

    self.lbl_tipo_pago = QLabel("Referencia / tipo:")
    self.combo_tipo_pago = QComboBox()
    self._configurar_combo(self.combo_tipo_pago)
    self.combo_tipo_pago.addItems([
        "Pago mensual al día",
        "Pago atrasado",
        "Pago adelantado / contrato largo",
        "Alquiler por día / temporada",
        "Servicio aparte / venta",
    ])

    self.line_detalle = QLineEdit()
    self.line_detalle.setPlaceholderText(
        "Descripción (ej. Venta realizada o Pago de julio cobrado en octubre)"
    )
    self.line_detalle.setMinimumWidth(280)

    self.line_monto = QLineEdit()
    self.line_monto.setPlaceholderText("Monto cobrado (ej. 850.00)")
    self.line_monto.setMinimumWidth(280)

    self.btn_guardar_ingreso = QPushButton("Guardar ingreso")

    self.btn_volver_registro = QPushButton("Volver a Registro")
    self.btn_ir_gastos = QPushButton("Ir a Registro de Gastos")
    self.btn_ir_reporte = QPushButton("Ir a Reporte por Dueño")

    self.lbl_estado = QLabel(
        f"Total de ingresos registrados: {len(self.ingresos)}"
    )
    self.lbl_lista_ingresos = QLabel(self._texto_ingresos())

    self._cargar_edificios()
    self._actualizar_visibilidad_campos()

    self.l_line = QVBoxLayout()
    self.l_line.setSpacing(4)
    self.r_line = QVBoxLayout()
    self.h_line = QHBoxLayout()

    self.l_line.addWidget(self.lbl_titulo, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.lbl_origen, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.radio_ingreso_unidad, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.radio_ingreso_cliente, alignment=Qt.AlignLeft)

    self.l_line.addWidget(self.lbl_edif, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.combo_edificios, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.lbl_unidad, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.combo_unidades, alignment=Qt.AlignLeft)

    self.l_line.addWidget(self.lbl_cliente, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.combo_clientes, alignment=Qt.AlignLeft)

    self.l_line.addWidget(self.lbl_fecha, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_fecha, alignment=Qt.AlignLeft)

    self.l_line.addWidget(self.lbl_modalidad, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.radio_mensual, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.radio_por_dia, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_dias, alignment=Qt.AlignLeft)

    self.l_line.addWidget(self.lbl_tipo_pago, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.combo_tipo_pago, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_detalle, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_monto, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_guardar_ingreso, alignment=Qt.AlignLeft)

    self.l_line.addWidget(self.btn_volver_registro, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_ir_gastos, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_ir_reporte, alignment=Qt.AlignLeft)

    self.r_line.addWidget(self.lbl_estado, alignment=Qt.AlignTop)
    self.r_line.addWidget(self.lbl_lista_ingresos, alignment=Qt.AlignTop)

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
    self.combo_edificios.blockSignals(True)
    self.combo_edificios.clear()
    self.combo_edificios.addItem("")
    for nombre_edif in self.edificios:
      self.combo_edificios.addItem(nombre_edif)
    self.combo_edificios.setCurrentIndex(0)
    self.combo_edificios.blockSignals(False)

    self._cargar_unidades_edificio()

  def _cargar_unidades_edificio(self):
    self.combo_unidades.clear()
    nombre_edif = self.combo_edificios.currentText().strip()
    edificio = self.edificios.get(nombre_edif)
    self.combo_unidades.addItem("")
    if edificio and edificio.locales:
      for cod_unidad, unidad in edificio.locales.items():
        self.combo_unidades.addItem(f"{cod_unidad} ({unidad.tipo_unidad})")
    self.combo_unidades.setCurrentIndex(0)

  def _actualizar_visibilidad_campos(self):
    es_cliente = self.radio_ingreso_cliente.isChecked()
    self.lbl_edif.setVisible(not es_cliente)
    self.combo_edificios.setVisible(not es_cliente)
    self.lbl_unidad.setVisible(not es_cliente)
    self.combo_unidades.setVisible(not es_cliente)
    self.lbl_modalidad.setVisible(not es_cliente)
    self.radio_mensual.setVisible(not es_cliente)
    self.radio_por_dia.setVisible(not es_cliente)
    self.line_dias.setVisible(not es_cliente)

    self.lbl_cliente.setVisible(es_cliente)
    self.combo_clientes.setVisible(es_cliente)

  def _texto_ingresos(self):
    if not self.ingresos:
      return "\nAún no hay ingresos registrados."
    lineas = ["\n--- Ingresos Registrados ---"]
    for idx, ing in enumerate(self.ingresos, start=1):
      lineas.append(f"{idx}. {ing.resumen()}")
    return "\n".join(lineas)

  def connects(self):
    self.radio_ingreso_unidad.toggled.connect(
        self._actualizar_visibilidad_campos
    )
    self.radio_ingreso_cliente.toggled.connect(
        self._actualizar_visibilidad_campos
    )
    self.combo_edificios.currentTextChanged.connect(
        self._cargar_unidades_edificio
    )
    self.btn_guardar_ingreso.clicked.connect(self.guardar_ingreso)
    self.btn_volver_registro.clicked.connect(self.volver_registro)
    self.btn_ir_gastos.clicked.connect(self.ir_a_gastos)
    self.btn_ir_reporte.clicked.connect(self.ir_a_reporte)

  def guardar_ingreso(self):
    fecha = self.line_fecha.text().strip()
    anio, mes = extraer_anio_mes(fecha)
    if anio is None or mes is None or not (1 <= mes <= 12):
      self.lbl_estado.setText(
          "Usa una fecha válida (ej. 2026-10-15 o 15/10/2026)."
      )
      return

    etiqueta_pago = self.combo_tipo_pago.currentText()
    texto_libre = self.line_detalle.text().strip()
    detalle = (
        f"{etiqueta_pago}: {texto_libre}" if texto_libre else etiqueta_pago
    )

    try:
      monto = float(self.line_monto.text().strip().replace(",", "."))
      if monto <= 0:
        self.lbl_estado.setText("El monto del ingreso debe ser mayor que 0.")
        return
    except ValueError:
      self.lbl_estado.setText("El monto debe ser un número válido.")
      return

    if self.radio_ingreso_cliente.isChecked():
      texto_cli = self.combo_clientes.currentText().strip()
      clave_cli = self._mapa_combo_a_clave.get(texto_cli) or (
          texto_cli if texto_cli in self.base_duenos else None
      )
      if not clave_cli:
        self.lbl_estado.setText(
            "Despliega la lista de Cliente / Dueño y selecciona uno."
        )
        return

      ingreso = Ingreso(
          nombre_edificio="PERSONAL",
          codigo_unidad="CLIENTE",
          modalidad="Ingreso personal / cliente",
          detalle=detalle,
          monto=monto,
          fecha=fecha,
          dias=0,
          clave_dueno=clave_cli,
      )
      self.combo_clientes.setCurrentIndex(0)
    else:
      nombre_edif = self.combo_edificios.currentText().strip()
      edificio = self.edificios.get(nombre_edif)
      if not edificio or not edificio.locales:
        self.lbl_estado.setText(
            "Selecciona un edificio que tenga unidades registradas."
        )
        return

      texto_unidad = self.combo_unidades.currentText().strip()
      cod_unidad = texto_unidad.split(" (")[0].strip()
      if not cod_unidad or cod_unidad not in edificio.locales:
        self.lbl_estado.setText("Selecciona una unidad válida.")
        return

      es_por_dia = self.radio_por_dia.isChecked()
      modalidad = "Alquiler por día" if es_por_dia else "Alquiler mensual"

      dias = 0
      if es_por_dia:
        texto_dias = self.line_dias.text().strip()
        if texto_dias:
          try:
            dias = int(texto_dias)
            if dias <= 0:
              self.lbl_estado.setText(
                  "La cantidad de días debe ser mayor que 0."
              )
              return
          except ValueError:
            self.lbl_estado.setText(
                "La cantidad de días debe ser un número entero."
            )
            return

      ingreso = Ingreso(
          nombre_edif,
          cod_unidad,
          modalidad,
          detalle,
          monto,
          fecha=fecha,
          dias=dias,
      )
      self.combo_unidades.setCurrentIndex(0)

    self.ingresos.append(ingreso)

    self.line_detalle.clear()
    self.line_monto.clear()
    self.line_dias.clear()

    self.lbl_estado.setText(
        f"Ingreso guardado ({fecha}).\n"
        f"Total de ingresos registrados: {len(self.ingresos)}"
    )
    self.lbl_lista_ingresos.setText(self._texto_ingresos())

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