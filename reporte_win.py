from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from modelos import ultimo_dia_del_mes


class ReporteWin(QWidget):

  def __init__(
      self,
      base_duenos=None,
      edificios=None,
      gastos=None,
      ingresos=None,
      meses_cerrados=None,
  ):
    """Ventana para consultar reportes mensuales por dueño y por unidad."""
    super().__init__()

    self.base_duenos = base_duenos if base_duenos is not None else {}
    self.edificios = edificios if edificios is not None else {}
    self.gastos = gastos if gastos is not None else []
    self.ingresos = ingresos if ingresos is not None else []
    self.meses_cerrados = meses_cerrados if meses_cerrados is not None else set()

    self.initUI()
    self.connects()
    self.set_appear()
    self.show()

  def set_appear(self):
    self.setWindowTitle("Reporte Mensual por Dueño - Inmuebles")
    self.resize(1000, 740)
    self.move(130, 80)

  def initUI(self):
    """Crea elementos gráficos."""
    self.lbl_titulo = QLabel("Reporte Mensual y Balance por Dueño")

    self.lbl_buscar = QLabel("Buscar dueño (nombre, apellido o correo):")
    self.line_buscar_dueno = QLineEdit()
    self.line_buscar_dueno.setPlaceholderText(
        "Ej. Carlos Pérez o carlos@correo.com"
    )

    self.lbl_periodo = QLabel(
        "Mes (1-12) y Año a reportar (ej. mes 11, año 2026):"
    )
    self.line_mes = QLineEdit("11")
    self.line_mes.setPlaceholderText("Mes (1 a 12, ej. 1 para enero)")

    self.line_anio = QLineEdit("2026")
    self.line_anio.setPlaceholderText("Año (ej. 2026)")

    self.btn_cerrar_mes = QPushButton("Cerrar mes seleccionado (último día)")
    self.btn_generar_reporte = QPushButton("Generar reporte mensual")

    self.btn_volver_ingresos = QPushButton("Volver a Ingresos")
    self.btn_volver_gastos = QPushButton("Volver a Gastos")
    self.btn_volver_registro = QPushButton("Volver a Registro")

    self.lbl_reporte = QLabel(
        "Indica el dueño, el mes y el año, y presiona 'Generar reporte"
        " mensual'."
    )

    self.l_line = QVBoxLayout()
    self.r_line = QVBoxLayout()
    self.h_line = QHBoxLayout()

    self.l_line.addWidget(self.lbl_titulo, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.lbl_buscar, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_buscar_dueno, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.lbl_periodo, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_mes, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.line_anio, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_cerrar_mes, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_generar_reporte, alignment=Qt.AlignLeft)

    self.l_line.addWidget(self.btn_volver_ingresos, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_volver_gastos, alignment=Qt.AlignLeft)
    self.l_line.addWidget(self.btn_volver_registro, alignment=Qt.AlignLeft)

    self.r_line.addWidget(self.lbl_reporte, alignment=Qt.AlignTop)

    self.h_line.addLayout(self.l_line)
    self.h_line.addLayout(self.r_line)
    self.setLayout(self.h_line)

  def connects(self):
    self.btn_cerrar_mes.clicked.connect(self.cerrar_mes)
    self.btn_generar_reporte.clicked.connect(self.generar_reporte)
    self.btn_volver_ingresos.clicked.connect(self.volver_ingresos)
    self.btn_volver_gastos.clicked.connect(self.volver_gastos)
    self.btn_volver_registro.clicked.connect(self.volver_registro)

  def _leer_periodo(self):
    try:
      mes = int(self.line_mes.text().strip())
      anio = int(self.line_anio.text().strip())
      if not (1 <= mes <= 12) or anio < 1900:
        return None, None, "Ingresa un mes válido (1-12) y un año válido."
      return anio, mes, ""
    except ValueError:
      return None, None, "El mes y el año deben ser números enteros."

  def cerrar_mes(self):
    anio, mes, err = self._leer_periodo()
    if anio is None:
      self.lbl_reporte.setText(err)
      return

    ultimo_dia = ultimo_dia_del_mes(anio, mes)
    fecha_cierre = f"{anio:04d}-{mes:02d}-{ultimo_dia:02d}"
    self.meses_cerrados.add((anio, mes))

    self.lbl_reporte.setText(
        f"Cierre mensual registrado para {mes:02d}/{anio:04d}.\n"
        f"Fecha de cierre de mes (último día): {fecha_cierre}"
    )

  def _buscar_dueno(self, texto):
    consulta = texto.strip().lower()
    if not consulta:
      return None, None

    if texto.strip() in self.base_duenos:
      clave = texto.strip()
      return clave, self.base_duenos[clave]

    for clave, dueno in self.base_duenos.items():
      if (
          consulta in clave.lower()
          or consulta in dueno.nombre_completo().lower()
          or consulta in dueno.correo.lower()
      ):
        return clave, dueno

    return None, None

  def generar_reporte(self):
    texto = self.line_buscar_dueno.text().strip()
    if not texto:
      self.lbl_reporte.setText(
          "Por favor escribe el nombre o correo del dueño en la línea."
      )
      return

    anio, mes, err = self._leer_periodo()
    if anio is None:
      self.lbl_reporte.setText(err)
      return

    clave_dueno, dueno = self._buscar_dueno(texto)
    if dueno is None:
      self.lbl_reporte.setText(
          f'No se encontró ningún dueño que coincida con "{texto}".'
      )
      return

    ultimo_dia = ultimo_dia_del_mes(anio, mes)
    fecha_cierre = f"{anio:04d}-{mes:02d}-{ultimo_dia:02d}"
    estado_cierre = (
        f"Cerrado al {fecha_cierre}"
        if (anio, mes) in self.meses_cerrados
        else f"Cierre de mes correspondiente: {fecha_cierre}"
    )

    lineas_salida = [
        "=== REPORTE MENSUAL DE LIQUIDACIÓN Y BALANCE ===",
        f"Período reportado: Mes {mes:02d} / Año {anio:04d} ({estado_cierre})",
        f"Propietario: {dueno.nombre_completo()}",
        f"Correo: {dueno.correo} | Teléfono: {dueno.telefono}",
        f"% Administración del cliente: {dueno.pct_admin:.2f}%",
        "",
        "--- Unidades / Locales y Participación ---",
    ]

    participaciones = []
    for nombre_edif, edificio in self.edificios.items():
      for cod_unidad, unidad in edificio.locales.items():
        if clave_dueno in unidad.duenos:
          pct = unidad.duenos[clave_dueno]
          participaciones.append((nombre_edif, cod_unidad, unidad, pct))
          lineas_salida.append(
              f"• {nombre_edif} | {unidad.tipo_unidad} {cod_unidad} "
              f"({unidad.area} m2): {pct:.2f}%"
          )

    if not participaciones:
      lineas_salida.append("Este dueño aún no tiene unidades asignadas.")

    # Ingresos de unidades + ingresos personales del cliente
    lineas_salida.append(f"\n--- Ingresos del Mes {mes:02d}/{anio:04d} ---")
    total_ingresos_unidad = 0.0
    total_ingresos_personales = 0.0
    total_admin_dueno = 0.0
    ingresos_por_unidad = {}

    for ing in self.ingresos:
      ing_anio, ing_mes = ing.anio_mes()
      if ing_anio == anio and ing_mes == mes:
        if ing.es_de_cliente():
          if ing.clave_dueno == clave_dueno:
            total_ingresos_personales += ing.monto
            lineas_salida.append(
                f"• [{ing.fecha}] [Ingreso personal/cliente] "
                f"{ing.detalle}: +${ing.monto:.2f}"
            )
        else:
          for nombre_edif, cod_unidad, unidad, pct in participaciones:
            if (
                ing.nombre_edificio == nombre_edif
                and ing.codigo_unidad == cod_unidad
            ):
              ingreso_parte = ing.monto * (pct / 100.0)
              admin_parte = ingreso_parte * (dueno.pct_admin / 100.0)
              total_ingresos_unidad += ingreso_parte
              total_admin_dueno += admin_parte

              clave_u = f"{nombre_edif} - {cod_unidad}"
              ingresos_por_unidad[clave_u] = (
                  ingresos_por_unidad.get(clave_u, 0.0) + ingreso_parte
              )

              info_dias = (
                  f" - {ing.dias} días"
                  if ing.modalidad == "Alquiler por día" and ing.dias > 0
                  else ""
              )
              lineas_salida.append(
                  f"• [{ing.fecha}] [{ing.modalidad}{info_dias}] "
                  f"{ing.detalle} ({cod_unidad}): Total ${ing.monto:.2f} -> "
                  f"Su parte ({pct:.2f}%): ${ingreso_parte:.2f} "
                  f"(Admin {dueno.pct_admin:.2f}%: ${admin_parte:.2f})"
              )

    total_ingresos_dueno = total_ingresos_unidad + total_ingresos_personales
    if total_ingresos_dueno == 0.0:
      lineas_salida.append("Sin ingresos registrados en este mes.")

    # Gastos de unidades + gastos personales del cliente + administración
    lineas_salida.append(f"\n--- Gastos y Administración del Mes {mes:02d}/{anio:04d} ---")
    total_gastos_unidad = 0.0
    total_gastos_personales = 0.0
    gastos_por_unidad = {}

    for gasto in self.gastos:
      g_anio, g_mes = gasto.anio_mes()
      if g_anio == anio and g_mes == mes:
        if gasto.es_de_cliente():
          if gasto.clave_dueno == clave_dueno:
            total_gastos_personales += gasto.monto
            lineas_salida.append(
                f"• [{gasto.fecha}] [Gasto personal/cliente] "
                f"{gasto.concepto}: -${gasto.monto:.2f}"
            )
        else:
          for nombre_edif, cod_unidad, unidad, pct in participaciones:
            mismo_edif = gasto.nombre_edificio == nombre_edif
            aplica_unidad = (
                gasto.codigo_unidad.upper() == "GENERAL"
                or gasto.codigo_unidad == cod_unidad
            )
            if mismo_edif and aplica_unidad:
              gasto_parte = gasto.monto * (pct / 100.0)
              total_gastos_unidad += gasto_parte

              clave_u = f"{nombre_edif} - {cod_unidad}"
              gastos_por_unidad[clave_u] = (
                  gastos_por_unidad.get(clave_u, 0.0) + gasto_parte
              )

              lineas_salida.append(
                  f"• [{gasto.fecha}] Gasto unidad - {gasto.concepto} "
                  f"({cod_unidad}): Total ${gasto.monto:.2f} -> "
                  f"Su parte ({pct:.2f}%): ${gasto_parte:.2f}"
              )

    if total_admin_dueno > 0.0:
      lineas_salida.append(
          f"• Comisión de administración ({dueno.pct_admin:.2f}% sobre sus"
          f" alquileres del mes): -${total_admin_dueno:.2f}"
      )

    total_gastos_dueno = total_gastos_unidad + total_gastos_personales
    if total_gastos_dueno == 0.0 and total_admin_dueno == 0.0:
      lineas_salida.append("Sin gastos ni comisiones en este mes.")

    lineas_salida.append(
        f"\n--- Resumen por Unidad / Local ({mes:02d}/{anio:04d}) ---"
    )
    if participaciones:
      for nombre_edif, cod_unidad, unidad, pct in participaciones:
        clave_u = f"{nombre_edif} - {cod_unidad}"
        ing_u = ingresos_por_unidad.get(clave_u, 0.0)
        gas_u = gastos_por_unidad.get(clave_u, 0.0)
        adm_u = ing_u * (dueno.pct_admin / 100.0)
        neto_u = ing_u - gas_u - adm_u
        lineas_salida.append(
            f"• {unidad.tipo_unidad} {cod_unidad} ({nombre_edif}): "
            f"Ing ${ing_u:.2f} | Gas ${gas_u:.2f} | Adm ${adm_u:.2f} | "
            f"Neto ${neto_u:.2f}"
        )

    balance_neto = (
        total_ingresos_dueno - total_gastos_dueno - total_admin_dueno
    )
    lineas_salida.append(f"\n--- BALANCE MENSUAL ({mes:02d}/{anio:04d}) ---")
    lineas_salida.append(
        f"Ingresos de Unidades: +${total_ingresos_unidad:.2f}"
    )
    lineas_salida.append(
        f"Ingresos Personales / Cliente: +${total_ingresos_personales:.2f}"
    )
    lineas_salida.append(f"Gastos de Unidades: -${total_gastos_unidad:.2f}")
    lineas_salida.append(
        f"Gastos Personales / Cliente: -${total_gastos_personales:.2f}"
    )
    lineas_salida.append(f"Total Administración: -${total_admin_dueno:.2f}")
    lineas_salida.append(f"NETO CORRESPONDIENTE AL DUEÑO: ${balance_neto:.2f}")

    self.lbl_reporte.setText("\n".join(lineas_salida))

  def volver_ingresos(self):
    from ingresos_win import IngresosWin

    self.hide()
    self.ing_win = IngresosWin(
        base_duenos=self.base_duenos,
        edificios=self.edificios,
        gastos=self.gastos,
        ingresos=self.ingresos,
        meses_cerrados=self.meses_cerrados,
    )

  def volver_gastos(self):
    from gastos_win import GastosWin

    self.hide()
    self.g_win = GastosWin(
        base_duenos=self.base_duenos,
        edificios=self.edificios,
        gastos=self.gastos,
        ingresos=self.ingresos,
        meses_cerrados=self.meses_cerrados,
    )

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