@echo off
chcp 65001
echo ------------
echo 🚀 安装pnpm...
echo ------------
call npm install -g pnpm@10.4.1
echo ------------
echo 🚀 安装项目依赖...
echo ------------
call pnpm install
echo ------------
echo 🔒 生成鉴权唯一密钥...
echo ------------
for /f "delims=" %%i in ('node -e "console.log(require('crypto').randomBytes(32).toString('base64'))"') do set SECRET_KEY=%%i
echo ------------
echo 🚀 创建环境配置文件(.env)...
echo ------------
echo MYSQL_HOST = "localhost"> .env
echo MYSQL_PORT = 3306>> .env
echo MYSQL_DATABASE = "digital_human_app_data" >> .env
echo MYSQL_USER = "root">> .env
echo MYSQL_PASSWORD = "000000">> .env
echo NEXTAUTH_SECRET = "%SECRET_KEY%">> .env
echo ✅ 全部完成! 现在请检查.env文件是否需要修改(数据库用户、密码等)