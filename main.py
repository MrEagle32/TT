# Это точка входа — как "старт" для всей программы. Здесь создаётся окно и запускается приложение.
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # Добавляем корневую папку в путь
import tkinter as tk
from app.tournament_app import TournamentApp

if __name__ == "__main__":
    root = tk.Tk()  # Создаём главное окно
    app = TournamentApp(root)  # Запускаем наше приложение
    root.mainloop()  # Держим окно открытым