import sqlite3
from aiogram import types

db = sqlite3.connect('database.db')
cursor = db.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS Users (
id INTEGER PRIMARY KEY,
name TEXT NOT NULL,
type TEXT NOT NULL
)
''')
