import mysql.connector
from collections import deque

class db_handler:
    conn = mysql.connector.connect(
        host='localhost',
        user='secure',
        password='1234',
        database='secure'
    )
    cursor = conn.cursor()

    # 유동적으로 필요한 만큼.
    max_size = 50
    fifo_queue = deque(maxlen=max_size)

    def __init__(self):
        self.cursor.execute('SELECT value FROM fifo_queue ORDER BY id')
        initial_values = self.cursor.fetchall()
        for value in initial_values:
            self.fifo_queue.append(value[0])

    def get_all_values(self):
        self.cursor.execute('SELECT value FROM fifo_queue ORDER BY id')
        queue = [row[0] for row in self.cursor.fetchall()]
        return queue

    # MARK: 테스트 코드 그대로 들고온 내용임. 절대 사용 금지.... 락 걸려 ^^ 터짐.
    # def insert_value(self,value):
    #     self.fifo_queue.append(value)
    #
    #     # 큐 내용 데이터베이스 동기화
    #     self.cursor.execute('DELETE FROM fifo_queue')
    #     for value in self.fifo_queue:
    #         self.cursor.execute('INSERT INTO fifo_queue (value) VALUES (%s)', (value,))

# ####################################### #