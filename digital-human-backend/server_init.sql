CREATE DATABASE digital_human_app_data;

use digital_human_app_data;

create table users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username varchar(50), 
    password varchar(255), 
    email varchar(50) UNIQUE
);

-- 注意: 不需要插入初始admin用户，请通过前端注册页面创建第一个账户
-- 如果需要初始用户，密码需要使用bcrypt加密后再插入
-- 生成bcrypt哈希命令: node -e "console.log(require('bcrypt').hashSync('你的密码', 10))"


create table characters(
    cha_uid varchar(64),
    avatar_type varchar(16),
    lang_style_type varchar(16),
    cha_name varchar(32),
    user_uid varchar(64),
    audio_refer_text varchar(128),
    PRIMARY KEY (cha_uid)
);

create table chat_context(
    id INT AUTO_INCREMENT PRIMARY KEY,
    model_id varchar(64),
    timestamp DATETIME,
    message TEXT,
    response TEXT
);