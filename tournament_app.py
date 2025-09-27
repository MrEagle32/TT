import tkinter as tk
from tkinter import messagebox, filedialog, ttk, simpledialog
import os
from .database import Database
from .tournament_logic import TournamentLogic
from .visualization import Visualization
from .utils import save_to_json, load_from_json

class TournamentApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Турнир по настольному теннису (Круговая система)")
        
        # Инициализация модулей
        self.db = Database()
        self.global_db_conn = self.db.connect_global_db()
        self.logic = TournamentLogic(self)
        self.vis = Visualization(self)
        
        # Данные турнира
        self.players = []
        self.round_robin_schedule = []  # Только круговая
        self.current_round = 0
        self.results = {}
        self.db_conn = None
        self.tournament_name = None
        
        # Интерфейс
        self.label = tk.Label(root, text="Управление турниром")
        self.label.pack()

        self.add_player_entry = tk.Entry(root)
        self.add_player_entry.pack()
        self.add_player_btn = tk.Button(root, text="Добавить игрока", command=self.add_player)
        self.add_player_btn.pack()

        self.players_listbox = tk.Listbox(root)
        self.players_listbox.pack()

        self.start_tournament_btn = tk.Button(root, text="Начать турнир", command=self.start_tournament)
        self.start_tournament_btn.pack()

        self.match_label = tk.Label(root, text="")
        self.match_label.pack()

        self.score_entry1 = tk.Entry(root)
        self.score_entry2 = tk.Entry(root)
        self.submit_score_btn = tk.Button(root, text="Ввести результат", command=self.submit_score)

        self.view_rankings_btn = tk.Button(root, text="Просмотреть таблицу рейтингов", command=self.view_rankings)
        self.view_rankings_btn.pack()

        self.view_history_btn = tk.Button(root, text="Просмотреть историю матчей", command=self.view_history)
        self.view_history_btn.pack()

        self.view_standings_btn = tk.Button(root, text="Просмотреть таблицу очков", command=lambda: self.logic.show_standings())
        self.view_standings_btn.pack()

        self.visualize_players_btn = tk.Button(root, text="Визуализировать игроков", command=self.visualize_players)
        self.visualize_players_btn.pack()

        self.visualize_history_btn = tk.Button(root, text="Визуализировать историю матчей", command=self.visualize_match_history)
        self.visualize_history_btn.pack()

        self.edit_player_btn = tk.Button(root, text="Редактировать игрока", command=self.edit_player)
        self.edit_player_btn.pack()

        self.delete_player_btn = tk.Button(root, text="Удалить игрока", command=self.delete_player)
        self.delete_player_btn.pack()

        self.save_btn = tk.Button(root, text="Сохранить турнир", command=self.save_tournament)
        self.save_btn.pack()
        self.load_btn = tk.Button(root, text="Загрузить турнир", command=self.load_tournament)
        self.load_btn.pack()

    def add_player(self):
        if not self.db_conn:
            messagebox.showwarning("Ошибка", "Сначала начните турнир")
            return
        player_name = self.add_player_entry.get().strip()
        if not player_name:
            messagebox.showwarning("Ошибка", "Введите имя игрока")
            return
        added = self.db.add_player(player_name, self.db_conn)
        self.db.add_player_global(player_name, self.global_db_conn)
        if added and player_name not in self.players:
            self.players.append(player_name)
            self.players_listbox.insert(tk.END, player_name)
        self.add_player_entry.delete(0, tk.END)

    def start_tournament(self):
        if self.tournament_name is None:
            self.tournament_name = simpledialog.askstring("Название турнира", "Введите название турнира:")
            if not self.tournament_name:
                messagebox.showerror("Ошибка", "Название турнира не может быть пустым")
                return
            self.db_conn = self.db.connect_db(self.tournament_name)
            self.db.load_players_from_db(self.players, self.players_listbox, self.db_conn)

        if len(self.players) < 3:
            messagebox.showwarning("Ошибка", "Нужно минимум 3 игрока для круговой системы")
            return
        
        # Загружаем глобальный рейтинг
        self.players_with_ratings = [(player, self.db.get_global_rating(player, self.global_db_conn)) 
                                    for player in self.players]
        self.players_with_ratings.sort(key=lambda x: x[1], reverse=True)
        self.players = [player for player, _ in self.players_with_ratings]
        
        self.logic.start_round_robin(self.players)
        self.show_next_match()

    def show_next_match(self):
        self.current_match = None
        self.logic.show_next_round_robin_match(self)

    def submit_score(self):
        if not self.current_match:
            messagebox.showwarning("Ошибка", "Нет текущего матча")
            return
        try:
            score1 = int(self.score_entry1.get())
            score2 = int(self.score_entry2.get())
            player1, player2 = self.current_match
            self.logic.submit_score_logic(player1, player2, score1, score2, self.db, self.db_conn, self.results)
            self.show_next_match()
            self.score_entry1.delete(0, tk.END)
            self.score_entry2.delete(0, tk.END)
        except ValueError:
            messagebox.showwarning("Ошибка", "Введите числа для счета")

    def view_rankings(self):
        self.db.view_rankings(self.root, self.db_conn)

    def view_history(self):
        self.db.view_history(self.root, self.db_conn)

    def visualize_players(self):
        self.vis.visualize_players()

    def visualize_match_history(self):
        self.vis.visualize_match_history()

    def save_tournament(self):
        if not self.tournament_name:
            messagebox.showwarning("Ошибка", "Сначала начните турнир")
            return
        data = {
            "players": self.players,
            "round_robin_schedule": self.round_robin_schedule,
            "results": self.results,
            "current_round": self.current_round
        }
        filename = save_to_json(self.tournament_name, data)
        messagebox.showinfo("Сохранение", f"Турнир сохранён в {filename}")

    def load_tournament(self):
        file = filedialog.askopenfilename(filetypes=[("JSON Files", "*.json")])
        if file:
            data = load_from_json(file)
            self.tournament_name = data.get("tournament_name", os.path.splitext(os.path.basename(file))[0])
            self.db_conn = self.db.connect_db(self.tournament_name)
            self.players = data["players"]
            self.round_robin_schedule = data["round_robin_schedule"]
            self.results = data["results"]
            self.current_round = data["current_round"]
            self.players_listbox.delete(0, tk.END)
            for p in self.players:
                self.players_listbox.insert(tk.END, p)
            self.show_next_match()

    def edit_player(self):
        if not self.players:
            messagebox.showwarning("Ошибка", "Нет игроков для редактирования")
            return
        selected_player = self.players_listbox.get(tk.ACTIVE)
        if not selected_player:
            messagebox.showwarning("Ошибка", "Выберите игрока из списка")
            return
        
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Редактировать игрока")

        tk.Label(edit_window, text="Имя:").pack()
        new_name = tk.Entry(edit_window)
        new_name.insert(0, selected_player)
        new_name.pack()

        tk.Label(edit_window, text="Рейтинг:").pack()
        new_rating = tk.Entry(edit_window)
        current_rating = self.db.get_global_rating(selected_player, self.global_db_conn)
        new_rating.insert(0, current_rating)
        new_rating.pack()

        tk.Label(edit_window, text="Статистика (например, победы/поражения):").pack()
        new_stats = tk.Entry(edit_window)
        new_stats.insert(0, "0/0")  # По умолчанию
        new_stats.pack()

        def save_changes():
            new_player_name = new_name.get().strip()
            try:
                new_player_rating = int(new_rating.get())
                new_player_stats = new_stats.get().strip()
                if new_player_name and new_player_rating >= 0:
                    self.db.update_player(selected_player, new_player_name, new_player_rating, new_player_stats, self.db_conn)
                    self.db.update_player(selected_player, new_player_name, new_player_rating, new_player_stats, self.global_db_conn)
                    self.players_listbox.delete(tk.ACTIVE)
                    self.players_listbox.insert(tk.ACTIVE, new_player_name)
                    self.players[self.players.index(selected_player)] = new_player_name
                    edit_window.destroy()
                else:
                    messagebox.showwarning("Ошибка", "Имя не может быть пустым, а рейтинг — отрицательным")
            except ValueError:
                messagebox.showwarning("Ошибка", "Рейтинг должен быть числом")

        tk.Button(edit_window, text="Сохранить", command=save_changes).pack()

    def update_player(self, old_name, new_name, new_rating, new_stats, conn):
        cursor = conn.cursor()
        cursor.execute("UPDATE players SET name = ?, rating = ?, stats = ? WHERE name = ?", (new_name, new_rating, new_stats, old_name))
        conn.commit()

    def delete_player(self):
        if not self.players:
            messagebox.showwarning("Ошибка", "Нет игроков для удаления")
            return
        selected_player = self.players_listbox.get(tk.ACTIVE)
        if not selected_player:
            messagebox.showwarning("Ошибка", "Выберите игрока из списка")
            return
        if messagebox.askyesno("Подтверждение", f"Удалить игрока {selected_player}?"):
            # Удаление из локальной базы (включая matches, если таблица существует)
            if self.db_conn:
                self.db.delete_player(selected_player, self.db_conn)
            # Удаление только из players в глобальной базе (без matches)
            cursor = self.global_db_conn.cursor()
            cursor.execute("DELETE FROM players WHERE name = ?", (selected_player,))
            self.global_db_conn.commit()
            self.players_listbox.delete(tk.ACTIVE)
            self.players.remove(selected_player)

    def __del__(self):
        if self.db_conn:
            self.db_conn.close()
        if self.global_db_conn:
            self.global_db_conn.close()