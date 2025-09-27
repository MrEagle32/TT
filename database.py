# Модуль для БД: Здесь все операции с SQLite (создание, добавление, чтение).
import sqlite3
import os
import tkinter as tk  # Импортируем весь tkinter как tk, чтобы tk.END работал
from tkinter import messagebox, ttk

class Database:
    def connect_db(self, tournament_name):
        db_filename = f"{tournament_name}.db"
        conn = sqlite3.connect(db_filename)
        self.create_tables(conn)
        return conn

    def create_tables(self, conn):
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS players (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            name TEXT UNIQUE,
                            rating INTEGER DEFAULT 1000,
                            stats TEXT DEFAULT '0/0'
                        )''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS matches (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            player1_id INTEGER,
                            player2_id INTEGER,
                            score1 INTEGER,
                            score2 INTEGER,
                            date TEXT,
                            FOREIGN KEY(player1_id) REFERENCES players(id),
                            FOREIGN KEY(player2_id) REFERENCES players(id)
                        )''')
        conn.commit()

    def add_player(self, name, conn):
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM players WHERE name = ?", (name,))
        if cursor.fetchone():
            messagebox.showinfo("Инфо", "Игрок уже существует в БД")  # Показываем сообщение, как в оригинале
            return True  # Возвращаем True, чтобы добавить в список, если его там нет
        cursor.execute("INSERT INTO players (name) VALUES (?)", (name,))
        conn.commit()
        return True

    def load_players_from_db(self, players_list, listbox, conn):
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM players")
        db_players = [row[0] for row in cursor.fetchall()]
        for player in db_players:
            if player not in players_list:
                players_list.append(player)
                listbox.insert(tk.END, player)  # Теперь tk.END работает

    def get_player_id(self, name, conn):
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM players WHERE name = ?", (name,))
        row = cursor.fetchone()
        return row[0] if row else None

    def get_player_rating(self, name, conn):
        cursor = conn.cursor()
        cursor.execute("SELECT rating FROM players WHERE name = ?", (name,))
        row = cursor.fetchone()
        return row[0] if row else 1000

    def update_rating(self, name, new_rating, conn):
        cursor = conn.cursor()
        cursor.execute("UPDATE players SET rating = ? WHERE name = ?", (new_rating, name))
        conn.commit()

    def insert_match(self, player1_id, player2_id, score1, score2, conn):
        from datetime import datetime
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO matches (player1_id, player2_id, score1, score2, date) VALUES (?, ?, ?, ?, ?)",
                       (player1_id, player2_id, score1, score2, date))
        conn.commit()

    def view_rankings(self, root, conn):
        # Подключаемся к глобальной базе данных
        global_conn = self.connect_global_db()
        cursor = global_conn.cursor()
        cursor.execute("SELECT name, rating FROM players ORDER BY rating DESC")
        rankings = cursor.fetchall()
        global_conn.close()  # Закрываем соединение после использования
        
        if not rankings:
            messagebox.showinfo("Рейтинги", "Нет игроков в глобальной базе")
            return
        
        ranking_window = tk.Toplevel(root)
        ranking_window.title("Таблица глобальных рейтингов")
        tree = ttk.Treeview(ranking_window, columns=("Rank", "Name", "Rating"), show="headings")
        tree.heading("Rank", text="Место")
        tree.heading("Name", text="Имя")
        tree.heading("Rating", text="Рейтинг")
        for idx, (name, rating) in enumerate(rankings, 1):
            tree.insert("", tk.END, values=(idx, name, rating))
        tree.pack()

    def view_history(self, root, conn):
        if not conn:
            return
        cursor = conn.cursor()
        cursor.execute('''SELECT p1.name, p2.name, m.score1, m.score2, m.date
                          FROM matches m
                          JOIN players p1 ON m.player1_id = p1.id
                          JOIN players p2 ON m.player2_id = p2.id
                          ORDER BY m.date DESC''')
        history = cursor.fetchall()
        if not history:
            messagebox.showinfo("История", "Нет матчей в БД")
            return
        history_window = tk.Toplevel(root)
        history_window.title("История матчей")
        tree = ttk.Treeview(history_window, columns=("Player1", "Player2", "Score1", "Score2", "Date"), show="headings")
        tree.heading("Player1", text="Игрок 1")
        tree.heading("Player2", text="Игрок 2")
        tree.heading("Score1", text="Счет 1")
        tree.heading("Score2", text="Счет 2")
        tree.heading("Date", text="Дата")
        for p1, p2, s1, s2, date in history:
            tree.insert("", tk.END, values=(p1, p2, s1, s2, date))
        tree.pack()

    def connect_global_db(self):
        conn = sqlite3.connect('global_ratings.db')
        self.create_global_tables(conn)
        return conn

    def create_global_tables(self, conn):
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS players (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            name TEXT UNIQUE,
                            rating INTEGER DEFAULT 1000,
                            stats TEXT DEFAULT '0/0'
                        )''')
        conn.commit()

    def add_player_global(self, name, conn):
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM players WHERE name = ?", (name,))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO players (name) VALUES (?)", (name,))
            conn.commit()

    def get_global_rating(self, name, conn):
        cursor = conn.cursor()
        cursor.execute("SELECT rating FROM players WHERE name = ?", (name,))
        row = cursor.fetchone()
        return row[0] if row else 1000

    def update_global_rating(self, name, new_rating, conn):
        cursor = conn.cursor()
        cursor.execute("UPDATE players SET rating = ? WHERE name = ?", (new_rating, name))
        conn.commit()

    def update_player(self, old_name, new_name, new_rating, new_stats, conn):
        cursor = conn.cursor()
        cursor.execute("UPDATE players SET name = ?, rating = ?, stats = ? WHERE name = ?", (new_name, new_rating, new_stats, old_name))
        conn.commit()

    def delete_player(self, name, conn):
        cursor = conn.cursor()
        player_id = self.get_player_id(name, conn)
        if player_id:
            cursor.execute("DELETE FROM players WHERE name = ?", (name,))
            cursor.execute("DELETE FROM matches WHERE player1_id = ? OR player2_id = ?", (player_id, player_id))
            conn.commit()