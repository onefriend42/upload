import mysql from "mysql2/promise";
import {
  avatar_models,
  avatar_recent_activity,
  avatars,
  knowledge_graph,
  plugins,
  user_avatar_models,
  user_avatars,
  user_recent_activity,
  user_voices,
  users,
  voices,
} from "@/app/lib/server/seeding-data/seeding-data";
import bcrypt from "bcrypt";
import { selectable_avatar_list } from "@/app/lib/server/seeding-data/seeding-data";

const connection = await mysql.createConnection({
  host: process.env.MYSQL_HOST,
  port: process.env.MYSQL_PORT,
  user: process.env.MYSQL_USER,
  password: process.env.MYSQL_PASSWORD,
  database: process.env.MYSQL_DATABASE,
});

//初始化用户数据
async function seedUsers() {
  const sql = `CREATE TABLE IF NOT EXISTS users (
        username VARCHAR(100) NOT NULL,
        email VARCHAR(120) PRIMARY KEY,
        password VARCHAR(100) NOT NULL
    );`;

  await connection.execute(sql);

  users.map(async (user) => {
    const hashedPassword = await bcrypt.hash(user.password, 10);
    const insertSQL = `INSERT INTO users(username, email, password) 
                       VALUES ('${user.username}', '${user.email}', '${hashedPassword}') 
                       ON DUPLICATE KEY UPDATE email=email`;
    const [results, fields] = await connection.execute(
      insertSQL,
      Object.entries(user).map(([_, value]) => value)
    );
  });
}

// 初始化可选择的数字人列表数据的函数
async function seedSelectableAvatarList() {
  // SQL 查询：如果 "selectable_avatar_list" 表不存在则创建它
  const sql = `CREATE TABLE IF NOT EXISTS selectable_avatar_list (
                avatar_id VARCHAR(36) PRIMARY KEY,       
                last_chat_time DATETIME    
              );`;
  // 执行 SQL 查询以创建表
  await connection.execute(sql);

  // 遍历 selectable_avatar_list 数组中的每个数字人，并将其插入/更新到数据库中
  selectable_avatar_list.map(async (selectable_avatar) => {
    // SQL 查询：向 "selectable_avatar_list" 表中插入或更新数字人数据
    const insertSQL = `INSERT INTO selectable_avatar_list (avatar_id, last_chat_time)
                       VALUES ( '${selectable_avatar.avatar_id}', '${selectable_avatar.last_chat_time}')
                       ON DUPLICATE KEY UPDATE avatar_id=avatar_id;`; // 确保不会插入重复的 avatar_id

    // 为每个数字人条目执行 SQL 查询
    const [results, fields] = await connection.execute(
      insertSQL,
      Object.entries(selectable_avatar).map(([_, value]) => value) // 遍历 avatar 对象以获取值
    );
  });
}

//初始化用户聊天记录表
async function seedChatHistory() {
  const sql = `CREATE TABLE IF NOT EXISTS chat_context (
    model_id VARCHAR(100) NOT NULL,
    timestamp DATETIME NOT NULL,
    message TEXT NOT NULL,
    response TEXT NOT NULL,
    PRIMARY KEY (model_id, timestamp)
  );`;

  await connection.execute(sql);
}

//初始化用户拥有的数字人数据
async function seedUserAvatars() {
  const sql = `CREATE TABLE IF NOT EXISTS user_avatars (
        email VARCHAR(120) PRIMARY KEY,
        avatar_id VARCHAR(36) NOT NULL
        );`;
  await connection.execute(sql);

  user_avatars.map(async (user_avatar) => {
    const insertSQL = `INSERT INTO user_avatars(email, avatar_id)
                        VALUES ('${user_avatar.email}' , '${user_avatar.avatar_id}')
                        ON DUPLICATE KEY UPDATE email=email`;
    const [results, fields] = await connection.execute(
      insertSQL,
      Object.entries(user_avatar).map(([_, value]) => value)
    );
  });
}

//初始化数字人表
async function seedAvatars() {
  const sql = `CREATE TABLE IF NOT EXISTS avatars (
                avatar_id VARCHAR(36) PRIMARY KEY,
                avatar_name VARCHAR(100),
                avatar_image_url TEXT,
                avatar_model_id VARCHAR(36),
                avatar_system_prompt TEXT,
                avatar_description TEXT,            
                avatar_voice_id VARCHAR(36)
                );`;
  await connection.execute(sql);
}

//初始化数字人形象数据
async function seedAvatarModels() {
  const sql = `CREATE TABLE IF NOT EXISTS avatar_models (
                model_id VARCHAR(36) PRIMARY KEY,
                model_name VARCHAR(100) NOT NULL,
                model_type VARCHAR(50) NOT NULL
                );`;
  await connection.execute(sql);

  avatar_models.map(async (avatar_image) => {
    const insertSQL = `INSERT INTO avatar_models(model_id, model_name, model_type)
                            VALUES ('${avatar_image.model_id}', '${avatar_image.model_name}', '${avatar_image.model_type}')
                            ON DUPLICATE KEY UPDATE model_id=model_id`;
    const [results, fields] = await connection.execute(
      insertSQL,
      Object.entries(avatar_image).map(([_, value]) => value)
    );
  });
}

//初始化用户拥有的数字人形象数据
async function seedUserAvatarModels() {
  const sql = `CREATE TABLE IF NOT EXISTS user_avatar_images (
        model_id VARCHAR(36) PRIMARY KEY,
        email VARCHAR(120) NOT NULL
        );`;
  await connection.execute(sql);

  user_avatar_models.map(async (user_avatar_model) => {
    const insertSQL = `INSERT INTO user_avatar_images(model_id, email)
                        VALUES ('${user_avatar_model.model_id}', '${user_avatar_model.email}')
                        ON DUPLICATE KEY UPDATE model_id=model_id`;
    const [results, fields] = await connection.execute(
      insertSQL,
      Object.entries(user_avatar_model).map(([_, value]) => value)
    );
  });
}

//初始化数字人声音数据
async function seedVoices() {
  const sql = `CREATE TABLE IF NOT EXISTS voices (
                voice_id VARCHAR(36) PRIMARY KEY,
                voice_name VARCHAR(100) NOT NULL
                );`;
  await connection.execute(sql);

  voices.map(async (voice) => {
    const insertSQL = `INSERT INTO voices(voice_id, voice_name)
                              VALUES ('${voice.voice_id}', '${voice.voice_name}')
                              ON DUPLICATE KEY UPDATE voice_id=voice_id`;
    const [results, fields] = await connection.execute(
      insertSQL,
      Object.entries(voice).map(([_, value]) => value)
    );
  });
}

//初始化用户拥有的数字人声音数据
async function seedUserVoices() {
  const sql = `CREATE TABLE IF NOT EXISTS user_voices (
                    voice_id VARCHAR(36) PRIMARY KEY,
                    email VARCHAR(120) NOT NULL
                );`;
  await connection.execute(sql);

  user_voices.map(async (user_voice) => {
    const insertSQL = `INSERT INTO user_voices (voice_id, email)
                            VALUES ('${user_voice.voice_id}', '${user_voice.email}')
                            ON DUPLICATE KEY UPDATE voice_id=voice_id`;
    const [results, fields] = await connection.execute(
      insertSQL,
      Object.entries(user_voice).map(([_, value]) => value)
    );
  });
}

//初始化用户最近交互情况数据
async function seedUserRecentActivities() {
  const sql = `CREATE TABLE IF NOT EXISTS user_recent_activity (
                email VARCHAR(120) PRIMARY KEY,
                avatar_id VARCHAR(36) NOT NULL,
                chat_timestamp TIMESTAMP NOT NULL
                );`;
  await connection.execute(sql);

  user_recent_activity.map(async (user_recent_activity) => {
    const insertSQL = `INSERT INTO user_recent_activity (email, avatar_id, chat_timestamp)
                              VALUES ('${user_recent_activity.email}', '${user_recent_activity.avatar_id}', '${user_recent_activity.chat_timestamp}')
                              ON DUPLICATE KEY UPDATE email=email`;
    const [results, fields] = await connection.execute(
      insertSQL,
      Object.entries(user_recent_activity).map(([_, value]) => value)
    );
  });
} //测试用, 正式上线后需要删除

//初始化数字人最近交互情况数据
async function seedAvatarRecentActivities() {
  const sql = `CREATE TABLE IF NOT EXISTS avatar_recent_activity (
            avatar_id VARCHAR(36) PRIMARY KEY,
            used_plugin_name VARCHAR(100),
            chat_mode VARCHAR(50) NOT NULL,
            knowledge_graph VARCHAR(100)
            );`;
  await connection.execute(sql);

  avatar_recent_activity.map(async (avatar_recent_activity) => {
    const insertSQL = `INSERT INTO avatar_recent_activity (avatar_id, used_plugin_name, chat_mode, knowledge_graph)
                      VALUES ('${avatar_recent_activity.avatar_id}', '${avatar_recent_activity.used_plugin_name}', '${avatar_recent_activity.chat_mode}', '${avatar_recent_activity.knowledge_graph}')
                      ON DUPLICATE KEY UPDATE avatar_id=avatar_id`;
    const [results, fields] = await connection.execute(
      insertSQL,
      Object.entries(avatar_recent_activity).map(([_, value]) => value)
    );
  });
}

//初始化插件元数据
async function seedPlugins() {
  const sql = `CREATE TABLE IF NOT EXISTS plugins (
                plugin_name VARCHAR(100) PRIMARY KEY,
                enabled BOOLEAN NOT NULL,
                version VARCHAR(50),
                is_actively_developed BOOLEAN
                );`;

  await connection.execute(sql);

  plugins.map(async (plugin) => {
    const insertSQL = `INSERT INTO plugins (plugin_name, enabled, version, is_actively_developed)
                            VALUES ('${plugin.plugin_name}', ${plugin.enabled}, '${plugin.version}', ${plugin.is_actively_developed})
                            ON DUPLICATE KEY UPDATE plugin_name=plugin_name`;
    const [results, fields] = await connection.execute(
      insertSQL,
      Object.entries(plugin).map(([_, value]) => value)
    );
  });
} //测试用, 正式上线后需要修改

//初始化知识图谱数据
async function seedKnowledgeGraphs() {
  const sql = `CREATE TABLE IF NOT EXISTS knowledge_graphs (
                knowledge_graph_id VARCHAR(36) PRIMARY KEY,
                knowledge_graph_name VARCHAR(100) NOT NULL
                );`;

  await connection.execute(sql);

  knowledge_graph.map(async (kg) => {
    const insertSQL = `INSERT INTO knowledge_graph (knowledge_graph_id, knowledge_graph_name)
    VALUES (' ${kg.knowledge_graph_id}', '${kg.knowledge_graph_name}')
    ON DUPLICATE KEY UPDATE knowledge_graph_id=knowledge_graph_id`;
    const [results, fields] = await connection.execute(
      insertSQL,
      Object.entries(knowledge_graph).map(([_, value]) => value)
    );
  });
}

export async function GET() {
  try {
    await seedUsers();
    await seedChatHistory(); //聊天记录表初始化
    await seedUserAvatars();
    await seedAvatars();
    await seedSelectableAvatarList();
    await seedAvatarModels();
    await seedUserAvatarModels();
    await seedVoices();
    await seedUserVoices();
    await seedUserRecentActivities();
    await seedAvatarRecentActivities();
    await seedPlugins();
    await seedKnowledgeGraphs();

    return Response.json({ message: "数据库初始化成功" });
  } catch (error) {
    await connection.execute("ROLLBACK");
    return Response.json({ error }, { status: 500 });
  }
}
