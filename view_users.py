import sqlite3
from pathlib import Path
DB = Path(__file__).resolve().parent / 'drivelegal.db'
conn = sqlite3.connect(DB)
rows = conn.execute('SELECT id, user_id, name, role FROM users').fetchall()
if not rows:
    print('No users found in database.')
else:
    print('Users:')
    for r in rows:
        print(f'  id={r[0]} user_id={r[1]} name={r[2]} role={r[3]}')
conn.close()
