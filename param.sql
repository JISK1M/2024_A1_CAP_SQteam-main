USE secure;

DROP TABLE IF EXISTS fifo_queue;
CREATE TABLE fifo_queue (
    id INT AUTO_INCREMENT PRIMARY KEY,
    value INT NOT NULL
);