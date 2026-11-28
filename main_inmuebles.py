import sys
from PyQt5.QtWidgets import QApplication

from registro_win import RegistroWin

if __name__ == "__main__":
  app = QApplication(sys.argv)
  win = RegistroWin()
  sys.exit(app.exec_())