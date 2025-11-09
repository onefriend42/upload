-- 数据库迁移脚本：为 avatars 表添加 FBX 模型支持字段
-- 执行方式：mysql -h localhost -u root -p digital_human_app_data < digital-human-app.session.sql
-- 或者在 MySQL 客户端中：source /root/sj-tmp/digital_frontend/digital-human-app.session.sql;

USE digital_human_app_data;

-- 添加 fbx_model_path 字段（用于存储 FBX 模型路径）
-- 注意：如果字段已存在会报错，可以忽略
ALTER TABLE avatars ADD COLUMN fbx_model_path VARCHAR(255) NULL;

-- 添加 model_type 字段（用于区分模型类型：'fbx' 或 'vrm'）
-- 注意：如果字段已存在会报错，可以忽略
ALTER TABLE avatars ADD COLUMN model_type VARCHAR(20) NULL;

-- 添加 avatar_model_id 字段（用于兼容旧代码，存储模型路径）
-- 注意：如果字段已存在会报错，可以忽略
ALTER TABLE avatars ADD COLUMN avatar_model_id VARCHAR(36) NULL;