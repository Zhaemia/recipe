import sqlite3

def count_users(path):
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users")
    (count,) = cur.fetchone()
    conn.close()
    return count

print("dev.db users:", count_users("dev.db"))
print("test.db users:", count_users("test.db"))