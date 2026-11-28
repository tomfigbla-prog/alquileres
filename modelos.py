import calendar

MAX_DUENOS_BASE = 100
MAX_DUENOS_LOCAL = 10


def ultimo_dia_del_mes(anio, mes):
  """Devuelve el último día calendario del mes (considerando años bisiestos)."""
  return calendar.monthrange(int(anio), int(mes))[1]


def extraer_anio_mes(fecha_str):
  """Acepta 'AAAA-MM-DD' o 'DD/MM/AAAA' y devuelve (anio_int, mes_int) o (None, None)."""
  texto = fecha_str.strip()
  if "-" in texto:
    partes = texto.split("-")
    if len(partes) == 3 and len(partes[0]) == 4:
      try:
        return int(partes[0]), int(partes[1])
      except ValueError:
        return None, None
  elif "/" in texto:
    partes = texto.split("/")
    if len(partes) == 3 and len(partes[2]) == 4:
      try:
        return int(partes[2]), int(partes[1])
      except ValueError:
        return None, None
  return None, None


class Dueno:

  def __init__(self, nombre, apellido, correo, telefono, pct_admin=0.0):
    """Guarda los datos básicos y el % de administración del propietario."""
    self.nombre = nombre
    self.apellido = apellido
    self.correo = correo
    self.telefono = telefono
    self.pct_admin = float(pct_admin)

  def nombre_completo(self):
    return f"{self.nombre} {self.apellido}".strip()

  def resumen(self):
    return (
        f"{self.nombre} {self.apellido} | {self.correo} | {self.telefono} | "
        f"Admin: {self.pct_admin:.2f}%"
    )


class Edificio:

  def __init__(self, nombre, ubicacion):
    """Representa un edificio con nombre, ubicación y diccionario de unidades."""
    self.nombre = nombre
    self.ubicacion = ubicacion
    self.locales = {}

  def resumen(self):
    return f"{self.nombre} ({self.ubicacion}) - {len(self.locales)} unidades"


class Local:

  def __init__(
      self, codigo, area, nombre_edificio, tipo_unidad="Local comercial"
  ):
    """Representa una unidad (local comercial o apartamento) en un edificio."""
    self.codigo = codigo
    self.area = area
    self.nombre_edificio = nombre_edificio
    self.tipo_unidad = tipo_unidad
    self.duenos = {}

  def clonar(self):
    """Devuelve una copia del local para editar sin dañar el guardado hasta confirmar."""
    copia = Local(
        self.codigo,
        self.area,
        self.nombre_edificio,
        tipo_unidad=self.tipo_unidad,
    )
    copia.duenos = dict(self.duenos)
    return copia

  def suma_porcentajes(self):
    return sum(self.duenos.values())

  def es_cien_por_ciento(self):
    return abs(self.suma_porcentajes() - 100.0) < 1e-6

  def agregar_dueno(self, clave_dueno, porcentaje):
    porcentaje = float(porcentaje)
    if porcentaje <= 0:
      return False, "El porcentaje debe ser mayor que 0."

    if len(self.duenos) >= MAX_DUENOS_LOCAL and clave_dueno not in self.duenos:
      return False, f"Máximo {MAX_DUENOS_LOCAL} dueños por unidad."

    if self.es_cien_por_ciento() and clave_dueno not in self.duenos:
      return False, "Esta unidad ya alcanzó el 100% de participación."

    anterior = self.duenos.get(clave_dueno, 0.0)
    nuevo_total = self.suma_porcentajes() - anterior + porcentaje

    if nuevo_total - 100.0 > 1e-6:
      disponible_real = 100.0 - (self.suma_porcentajes() - anterior)
      return (
          False,
          f"Te pasas del 100%. Máximo disponible para este dueño:"
          f" {disponible_real:.2f}%.",
      )

    self.duenos[clave_dueno] = porcentaje
    return True, "Dueño asignado / actualizado correctamente."

  def quitar_dueno(self, clave_dueno):
    if clave_dueno not in self.duenos:
      return False, "Ese dueño no está asignado en esta unidad."
    del self.duenos[clave_dueno]
    return True, "Dueño retirado de la unidad."


class Gasto:

  def __init__(
      self,
      nombre_edificio,
      codigo_unidad,
      concepto,
      monto,
      fecha="2026-11-28",
      clave_dueno=None,
  ):
    """Representa un gasto de unidad/edificio o un gasto personal/del cliente."""
    self.nombre_edificio = nombre_edificio
    self.codigo_unidad = codigo_unidad
    self.concepto = concepto
    self.monto = float(monto)
    self.fecha = fecha
    self.clave_dueno = clave_dueno

  def es_de_cliente(self):
    return bool(self.clave_dueno)

  def anio_mes(self):
    return extraer_anio_mes(self.fecha)

  def resumen(self):
    if self.es_de_cliente():
      return (
          f"[{self.fecha}] [Cliente: {self.clave_dueno}] "
          f"{self.concepto}: ${self.monto:.2f}"
      )
    return (
        f"[{self.fecha}] [{self.nombre_edificio} | {self.codigo_unidad}] "
        f"{self.concepto}: ${self.monto:.2f}"
    )


class Ingreso:

  def __init__(
      self,
      nombre_edificio,
      codigo_unidad,
      modalidad,
      detalle,
      monto,
      fecha="2026-11-28",
      dias=0,
      clave_dueno=None,
  ):
    """Representa un ingreso de unidad (alquiler) o un ingreso personal/del cliente."""
    self.nombre_edificio = nombre_edificio
    self.codigo_unidad = codigo_unidad
    self.modalidad = modalidad
    self.detalle = detalle
    self.monto = float(monto)
    self.fecha = fecha
    self.dias = int(dias)
    self.clave_dueno = clave_dueno

  def es_de_cliente(self):
    return bool(self.clave_dueno)

  def anio_mes(self):
    return extraer_anio_mes(self.fecha)

  def resumen(self):
    if self.es_de_cliente():
      return (
          f"[{self.fecha}] [Cliente: {self.clave_dueno}] "
          f"{self.modalidad} - {self.detalle}: ${self.monto:.2f}"
      )
    extra_dias = (
        f" ({self.dias} días)"
        if self.modalidad == "Alquiler por día" and self.dias > 0
        else ""
    )
    return (
        f"[{self.fecha}] [{self.nombre_edificio} | {self.codigo_unidad}] "
        f"{self.modalidad}{extra_dias} - {self.detalle}: ${self.monto:.2f}"
    )