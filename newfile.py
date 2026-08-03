from database.db import get_db

conn = get_db()

print("BOOKINGS TABLE:")
columns = conn.execute("""
PRAGMA table_info(bookings)
""").fetchall()

for c in columns:
    print(dict(c))

print("\nROOMS TABLE:")
columns = conn.execute("""
PRAGMA table_info(rooms)
""").fetchall()

for c in columns:
    print(dict(c))

conn.close()