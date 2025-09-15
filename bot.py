from telethon import TelegramClient, events, Button
import sqlite3, random, asyncio, datetime
from telethon.tl import functions

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
SESSION_NAME = os.getenv("SESSION_NAME", "userbot_session")
DB_FILE = "enemies.db"
AUTO_REPLY_TEXT = "👋 سلام! پیام شما دریافت شد."
ENEMY_REPLY_FILE = "enemy_replies.txt"
SHOW_CLOCK = True

client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

# ---------- پایگاه داده ----------
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS enemies (
        tg_id INTEGER UNIQUE, username TEXT, note TEXT, added_at TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS secretary (
        tg_id INTEGER UNIQUE, username TEXT, reply TEXT, added_at TEXT)""")
    conn.commit(); conn.close()

# ---------- دشمن ----------
def add_enemy(tg_id, username=None, note=""):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("INSERT OR REPLACE INTO enemies (tg_id, username, note, added_at) VALUES (?, ?, ?, datetime('now'))",
                (tg_id, username, note))
    conn.commit(); conn.close()

def remove_enemy(tg_id):
    conn = sqlite3.connect(DB_FILE); cur = conn.cursor()
    cur.execute("DELETE FROM enemies WHERE tg_id=?", (tg_id,))
    conn.commit(); ok = cur.rowcount > 0; conn.close(); return ok

def list_enemies():
    conn = sqlite3.connect(DB_FILE); cur = conn.cursor()
    cur.execute("SELECT tg_id, username, note, added_at FROM enemies")
    rows = cur.fetchall(); conn.close(); return rows

def is_enemy(tg_id):
    conn = sqlite3.connect(DB_FILE); cur = conn.cursor()
    cur.execute("SELECT 1 FROM enemies WHERE tg_id=?", (tg_id,))
    ok = cur.fetchone() is not None; conn.close(); return ok

# ---------- منشی ----------
def add_secretary(tg_id, username=None, reply=""):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("INSERT OR REPLACE INTO secretary (tg_id, username, reply, added_at) VALUES (?, ?, ?, datetime('now'))",
                (tg_id, username, reply))
    conn.commit(); conn.close()

def remove_secretary(tg_id):
    conn = sqlite3.connect(DB_FILE); cur = conn.cursor()
    cur.execute("DELETE FROM secretary WHERE tg_id=?", (tg_id,))
    conn.commit(); ok = cur.rowcount > 0; conn.close(); return ok

def get_secretary_reply(tg_id):
    conn = sqlite3.connect(DB_FILE); cur = conn.cursor()
    cur.execute("SELECT reply FROM secretary WHERE tg_id=?", (tg_id,))
    row = cur.fetchone(); conn.close()
    return row[0] if row else None

def list_secretaries():
    conn = sqlite3.connect(DB_FILE); cur = conn.cursor()
    cur.execute("SELECT tg_id, username, reply, added_at FROM secretary")
    rows = cur.fetchall(); conn.close(); return rows

# ---------- پاسخ‌های دشمن ----------
def load_enemy_replies():
    try:
        with open(ENEMY_REPLY_FILE, "r", encoding="utf-8") as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        defaults = ["😏 دوباره مزاحم شدی؟", "🚫 پیامت مهم نیست!", "😂 جدی نمی‌گیرمت!"]
        save_enemy_replies(defaults); return defaults

def save_enemy_replies(replies):
    with open(ENEMY_REPLY_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(replies))

# ---------- پاسخ خودکار ----------
@client.on(events.NewMessage(incoming=True))
async def auto_reply(event):
    sender = await event.get_sender()
    me = await client.get_me()
    if not sender or sender.id == me.id: return

    if is_enemy(sender.id):
        reply = random.choice(load_enemy_replies())
        await event.reply(reply); return

    sec_reply = get_secretary_reply(sender.id)
    if sec_reply:
        await event.reply(sec_reply); return

    await event.reply(AUTO_REPLY_TEXT)

# ---------- اجرا ----------
async def main():
    init_db()
    await client.start()
    print("🤖 سلف‌بات فعال شد. دستور /پنل را بزنید.")
    await client.run_until_disconnected()

asyncio.run(main())
