# Helper to seed DB with your custom users and today's content
import sqlite3, hashlib
from datetime import date

def sha256(s): return hashlib.sha256(s.encode('utf-8')).hexdigest()

conn = sqlite3.connect('app.db')
c = conn.cursor()

users = [
  ('U-MERAJ', '8bf8b5be28688d938e2719f13b357b9dd1f5854af0a9fd3f40cbe35d22f7212e', 'C-001', 'Meraj Ahmad', 'Safety Officer', ''),
  ('U-VIVEK', 'a964d342bba58a52a033a44ba9dc9f09f70a5dcc1f0feb41ca8df8202a70a226', 'C-002', 'Vivek Sinha', 'Project Manager', ''),
  ('U-AVNISH', '1906979fb20ac4bcaa249fbeee670f7b5a1786d8ff2c42e697b0a4914b7c1f07', 'C-003', 'Avnish Kumar', 'Project Manager', '')
]

c.executemany('INSERT OR REPLACE INTO users(UserID, PasswordKeyHash, ContentID, FullName, Role, Block) VALUES(?,?,?,?,?,?)', users)

today = date.today().isoformat()
contents = [
  ('C-001', today, 'Daily TBT - Safety Officer', 'Aaj: Fire watch, extinguisher check, permit compliance.'),
  ('C-002', today, 'Daily TBT - Project Manager', 'Aaj: Permit status review, manpower allocation, risk items.'),
  ('C-003', today, 'Daily TBT - Project Manager', 'Aaj: Coordination, productivity vs safety, barricading status.'),
]
c.executemany('INSERT INTO content(ContentID, Date, Title, Body) VALUES(?,?,?,?)', contents)

conn.commit()
conn.close()
print('Seed complete.')
