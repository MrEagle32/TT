# Визуализация: Графики и таблицы.
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))  # Для Pylance
import tkinter as tk
from tkinter import messagebox, ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
import sys
sys.path.append("..")  # Временное решение для Pylance
from app.database import Database  # Абсолютный импорт

class Visualization:
    def __init__(self, app):
        self.app = app
        self.db = Database()

    def visualize_players(self):
        global_conn = self.db.connect_global_db()
        cursor = global_conn.cursor()
        cursor.execute("SELECT name, rating FROM players ORDER BY rating DESC")
        players = cursor.fetchall()
        global_conn.close()
        if not players:
            messagebox.showinfo("Игроки", "Нет игроков в глобальной базе")
            return
        names, ratings = zip(*players)
        print(f"Получено игроков: {len(players)}, имена: {names}, рейтинги: {ratings}")  # Отладочный вывод

        # Настройка шрифтов (Arial для Windows, поддерживает русский)
        plt.rcParams['font.family'] = 'Arial'

        # Создаём фигуру и оси
        fig, ax = plt.subplots(figsize=(10, max(6, len(players) * 0.5)))  # Динамическая высота под игроков
        bars = ax.barh(range(len(names)), ratings, color="skyblue", height=0.9)  # Столбцы по номерам (не именам)
        #ax.set_xlabel("Рейтинг", fontsize=14, fontweight='bold')
        #ax.set_ylabel("Место", fontsize=14, fontweight='bold')  # Подпись "Место"
        ax.set_title("Рейтинги игроков (все турниры)", fontsize=16, fontweight='bold')

        # Вторая шкала сверху
        ax2 = ax.twiny()
        ax2.set_xlim(ax.get_xlim())
        #ax2.set_xlabel("Рейтинг", fontsize=14, fontweight='bold')

        # Переворачиваем ось Y (высокий рейтинг сверху)
        ax.invert_yaxis()

        # Убираем метки слева
        ax.set_yticklabels([])

        # Номера мест слева
        for i, bar in enumerate(bars):
            y_pos = bar.get_y() + bar.get_height() / 2
            ax.text(-20, y_pos, str(i + 1), ha='right', va='center', fontsize=12, fontweight='bold')

        # Имя и рейтинг через тире в начале столбцов
        for i, (bar, name, rating) in enumerate(zip(bars, names, ratings)):
            width = bar.get_width()
            y_pos = bar.get_y() + bar.get_height() / 2
            # Создаём текст с именем (чёрный) и рейтингом (золотистый)
            ax.text(20, y_pos, name, ha='left', va='center', color='black', fontsize=16)
            # Смещаем рейтинг относительно конца имени (точнее с множителем 10)
            ax.text(20 + len(name) * 20, y_pos, f" >> {int(rating)} >>", ha='left', va='center', color="#D44047", fontsize=16)

        # Устанавливаем цвет фона графика (например, светло-серый)
        ax.set_facecolor("#dfd4d4")

        # Окно с правильной прокруткой
        player_window = tk.Toplevel(self.app.root)
        player_window.title("Визуализация игроков")

        # Фрейм для прокрутки
        main_frame = tk.Frame(player_window)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Tkinter Canvas для скролла
        tk_canvas = tk.Canvas(main_frame)
        tk_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Полоса прокрутки
        scrollbar = tk.Scrollbar(main_frame, orient=tk.VERTICAL, command=tk_canvas.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tk_canvas.configure(yscrollcommand=scrollbar.set)

        # Внутренний фрейм для графика
        inner_frame = tk.Frame(tk_canvas)
        tk_canvas.create_window((0, 0), window=inner_frame, anchor="nw")

        # Matplotlib холст внутри внутреннего фрейма
        canvas = FigureCanvasTkAgg(fig, master=inner_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Обновляем scrollregion после рендеринга
        inner_frame.bind("<Configure>", lambda e: tk_canvas.configure(scrollregion=tk_canvas.bbox("all")))

        # Фиксируем размер окна
        player_window.geometry("700x500")

        plt.close(fig)

    def visualize_match_history(self):
        matches = self.db.get_all_matches()
        if not matches:
            messagebox.showinfo("История", "Нет матчей в базах данных")
            return
        history_window = tk.Toplevel(self.app.root)
        history_window.title("История матчей (все турниры)")
        tree = ttk.Treeview(history_window, columns=("Player1", "Player2", "Score1", "Score2", "Date"), show="headings")
        tree.heading("Player1", text="Игрок 1")
        tree.heading("Player2", text="Игрок 2")
        tree.heading("Score1", text="Счет 1")
        tree.heading("Score2", text="Счет 2")
        tree.heading("Date", text="Дата")
        for p1, p2, s1, s2, date in matches:
            tree.insert("", tk.END, values=(p1, p2, s1, s2, date))
        tree.pack()