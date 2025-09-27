# Логика турнира: Здесь жеребьевка, матчи, ELO. Только круговая система.
import random
from tkinter import messagebox
from .utils import calculate_elo

class TournamentLogic:
    def __init__(self, app):
        self.app = app
        # Таблицы из PDF для круговой (3-12 игроков)
        self.round_robin_tables = {
            (3,4): [
                [(1,4), (2,3)],
                [(3,1), (4,2)],
                [(1,2), (3,4)]
            ],
            (5,6): [
                [(1,6), (2,5), (3,4)],
                [(5,1), (6,4), (2,3)],
                [(1,4), (5,3), (6,2)],
                [(3,1), (4,2), (5,6)],
                [(1,2), (3,6), (4,5)]
            ],
            (7,8): [
                [(1,8), (2,7), (3,6), (4,5)],
                [(7,1), (8,6), (2,5), (3,4)],
                [(1,6), (7,5), (8,4), (2,3)],
                [(5,1), (6,4), (7,3), (8,2)],
                [(1,4), (5,3), (6,2), (7,8)],
                [(3,1), (4,2), (5,8), (6,7)],
                [(1,2), (3,8), (4,7), (5,6)]
            ],
            (9,10): [
                [(1,10), (2,9), (3,8), (4,7), (5,6)],
                [(9,1), (10,8), (2,7), (3,6), (4,5)],
                [(1,8), (9,7), (10,6), (2,5), (3,4)],
                [(7,1), (8,6), (9,5), (10,4), (2,3)],
                [(1,6), (7,5), (8,4), (9,3), (10,2)],
                [(5,1), (6,4), (7,3), (8,2), (9,10)],
                [(1,4), (5,3), (6,2), (7,10), (8,9)],
                [(3,1), (4,2), (5,10), (6,9), (7,8)],
                [(1,2), (3,10), (4,9), (5,8), (6,7)]
            ],
            (11,12): [
                [(1,12), (2,11), (3,10), (4,9), (5,8), (6,7)],
                [(11,1), (12,10), (2,9), (3,8), (4,7), (5,6)],
                [(1,10), (11,9), (12,8), (2,7), (3,6), (4,5)],
                [(9,1), (10,8), (11,7), (12,6), (2,5), (3,4)],
                [(1,8), (9,7), (10,6), (11,5), (12,4), (2,3)],
                [(7,1), (8,6), (9,5), (10,4), (11,3), (12,2)],
                [(1,6), (7,5), (8,4), (9,3), (10,2), (11,12)],
                [(5,1), (6,4), (7,3), (8,2), (9,12), (10,11)],
                [(1,4), (5,3), (6,2), (7,12), (8,11), (9,10)],
                [(3,1), (4,2), (5,12), (6,11), (7,10), (8,9)],
                [(1,2), (3,12), (4,11), (5,10), (6,9), (7,8)]
            ]
        }

    def start_round_robin(self, players):
        n = len(players)
        key = next((k for k in self.round_robin_tables if k[0] <= n <= k[1]), None)
        if not key:
            messagebox.showwarning("Ошибка", f"Круговая система поддерживается для 3-12 игроков. Для {n} — нет таблицы.")
            return
        # Сортируем игроков по рейтингу из базы данных через app
        players.sort(key=lambda p: self.app.db.get_player_rating(p, self.app.db_conn), reverse=True)
        player_map = {i+1: players[i] for i in range(n)}
        schedule = []
        for round_num, matches in enumerate(self.round_robin_tables[key], 1):
            round_matches = []
            for p1_num, p2_num in matches:
                if p1_num <= n and p2_num <= n:
                    round_matches.append((player_map[p1_num], player_map[p2_num]))
            schedule.append(round_matches)
        self.app.round_robin_schedule = schedule
        self.app.current_round = 0
        self.app.current_match_index = 0
        self.app.results = {}

    def show_next_round_robin_match(self, app):
        if app.current_round >= len(app.round_robin_schedule):
            messagebox.showinfo("Конец", "Все круги завершены.")
            return
        current_round_matches = app.round_robin_schedule[app.current_round]
        if app.current_match_index >= len(current_round_matches):
            app.current_round += 1
            app.current_match_index = 0
            self.show_next_round_robin_match(app)
            return
        app.current_match = current_round_matches[app.current_match_index]
        app.match_label.config(text=f"Круг {app.current_round + 1}: {app.current_match[0]} vs {app.current_match[1]}")
        app.score_entry1.pack()
        app.score_entry2.pack()
        app.submit_score_btn.pack()

    def submit_score_logic(self, player1, player2, score1, score2, db, conn, results):
        key = f"{player1} vs {player2}"
        results[key] = (score1, score2)
        p1_id = db.get_player_id(player1, conn)
        p2_id = db.get_player_id(player2, conn)
        db.insert_match(p1_id, p2_id, score1, score2, conn)
        # ELO обновление
        rating1 = db.get_player_rating(player1, conn)
        rating2 = db.get_player_rating(player2, conn)
        winner = 1 if score1 > score2 else 0 if score1 < score2 else 0.5  # Ничья — 0.5
        new_rating1, new_rating2 = calculate_elo(rating1, rating2, winner)
        db.update_rating(player1, new_rating1, conn)
        db.update_rating(player2, new_rating2, conn)
        # Обновляем глобальный рейтинг (через app.global_db_conn)
        self.app.db.update_global_rating(player1, new_rating1, self.app.global_db_conn)
        self.app.db.update_global_rating(player2, new_rating2, self.app.global_db_conn)
        # Переход к следующему матчу
        self.app.current_match_index += 1  # Используем self.app вместо app
        self.show_next_round_robin_match(self.app)  # Передаем self.app
    
    def calculate_standings(self):
        # Словарь для хранения очков и результатов каждого игрока
        standings = {player: {"points": 0, "wins": 0, "losses": 0, "score_diff": 0, "matches": []} 
                    for player in self.app.players}
        
        # Подсчет очков по результатам матчей
        for key, (score1, score2) in self.app.results.items():
            # Разделяем ключ на имена игроков
            player1, player2 = key.split(" vs ")
            
            # Определяем победителя
            if score1 > score2:
                standings[player1]["points"] += 2  # 2 очка за победу
                standings[player2]["points"] += 1  # 1 очко за поражение
                standings[player1]["wins"] += 1
                standings[player2]["losses"] += 1
            elif score2 > score1:
                standings[player2]["points"] += 2
                standings[player1]["points"] += 1
                standings[player2]["wins"] += 1
                standings[player1]["losses"] += 1
            else:  # Ничья (если предусмотрена)
                standings[player1]["points"] += 1
                standings[player2]["points"] += 1
        
            # Разница очков (сумма набранных минус пропущенных)
            standings[player1]["score_diff"] += score1 - score2
            standings[player2]["score_diff"] += score2 - score1
            # Сохраняем матч для анализа личных встреч
            standings[player1]["matches"].append((player2, score1, score2))
            standings[player2]["matches"].append((player1, score2, score1))

        # Сортировка для определения мест
        sorted_standings = sorted(standings.items(), key=lambda x: (
            x[1]["points"],  # Сначала по очкам
            sum(1 for p2, s1, s2 in x[1]["matches"] if s1 > s2),  # Количество побед в личных встречах
            x[1]["score_diff"]  # Разница очков
        ), reverse=True)

        return sorted_standings

    def show_standings(self):
        standings = self.calculate_standings()
        # Создаем окно для отображения таблицы
        import tkinter as tk
        from tkinter import ttk
        standings_window = tk.Toplevel(self.app.root)
        standings_window.title("Таблица результатов")
        
        tree = ttk.Treeview(standings_window, columns=("Place", "Player", "Points", "Wins", "Losses", "ScoreDiff"), show="headings")
        tree.heading("Place", text="Место")
        tree.heading("Player", text="Игрок")
        tree.heading("Points", text="Очки")
        tree.heading("Wins", text="Победы")
        tree.heading("Losses", text="Поражения")
        tree.heading("ScoreDiff", text="Разница очков")
        
        for place, (player, data) in enumerate(standings, 1):
            tree.insert("", tk.END, values=(place, player, data["points"], data["wins"], data["losses"], data["score_diff"]))
        
        tree.pack()    