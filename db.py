import sqlite3


def create_table(path='test.db'):

    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row

    conn.execute('''
    CREATE TABLE IF NOT EXISTS NOTES(
    ID INTEGER PRIMARY KEY AUTOINCREMENT,
    TOPIC TEXT NOT NULL,
    content TEXT
                 )
''')
    
    conn.commit()
    return conn

def save_notes(topic,content):

    topic = (topic or '').strip()
    content = (content or '').strip()

    if not topic or not content:
        raise ValueError('topic and content must not to be empaty')
    with create_table () as conn:

     conn.execute('''INSERT INTO NOTES(topic,content) VALUES(?,?)''',(topic,content))

    return 'save'

def list_notes(topic=None):
   
   conn = create_table()
   if topic:
      rows = conn.execute('SELECT topic,content from notes where topic = ? ',(topic,)).fetchall()

   else:
        
      rows= conn.execute('SELECT topic,content from notes ').fetchall()
   conn.close()
   return rows
   
# print([tuple(i)for i in list_notes()]) # for test!
# print([dict(i)for i in list_notes()])