-- --------------------------------------------------------
-- 호스트:                          127.0.0.1
-- 서버 버전:                        11.3.2-MariaDB - mariadb.org binary distribution
-- 서버 OS:                        Win64
-- HeidiSQL 버전:                  12.6.0.6765
#     배고파...
-- --------------------------------------------------------
# CREATE USER "secure"@"localhost" IDENTIFIED BY "1234";
# GRANT ALL PRIVILEGES ON secure.* TO "secure"@"localhost";

CREATE DATABASE IF NOT EXISTS `secure`;
USE `secure`;

DROP TABLE IF EXISTS USER;
CREATE TABLE IF NOT EXISTS `USER` (
    `ID` varchar(20) NOT NULL,                          # 아이디
    `NAME` varchar(10) ,                                # 이름
    `password` TEXT,                                    # 비밀번호
    `POSITION` varchar(15) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci,                            # 직책
    PRIMARY KEY (`ID`)                                  # 순번(주요 키)
        )DEFAULT CHARSET=utf8 COLLATE=utf8mb3_general_ci COMMENT='SQ_secure USERS';

-- 테이블 secure.notice 구조 내보내기
DROP TABLE IF EXISTS NOTICE;
CREATE TABLE IF NOT EXISTS `NOTICE` (
    `TITLE` varchar(45) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci,                               # 제목
    `CONTENT` varchar(100) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci,                            # 내용
    `TIME` datetime default current_timestamp(),        # 작성시간
#     'WRITE_USER' varchar(10),                         # 사용자 이름
    PRIMARY KEY (`TITLE`)                               # 제목(주요 키)
#     FOREIGN KEY (USER) REFERENCES USER(NAME)
    )DEFAULT CHARSET=utf8 COLLATE=utf8mb3_general_ci COMMENT='SQ_secure NOTICE';

DROP TABLE IF EXISTS EVENT;
CREATE TABLE IF NOT EXISTS `EVENT` (
    `ID` int NOT NULL AUTO_INCREMENT,                   -- event number
    `TIME` DATETIME DEFAULT CURRENT_TIMESTAMP,        -- event time
    `WHERE` VARCHAR(50) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci,                               -- where
    `EVENT` VARCHAR(50) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci,                               -- what
    `PATH` VARCHAR(50) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci,                                -- image path
    PRIMARY KEY (`ID`)
)DEFAULT CHARSET=utf8 COLLATE=utf8mb3_general_ci COMMENT='SQ_secure event log';

# DB 테스트용 데이터
insert into user
    values('admin','관리자',password('password'),'admin');

insert into notice(title, content)
    values ('test title','this is test content');

insert into event(`where`, event, path) values ( 'where', 'what', 'happen' );