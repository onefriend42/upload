# Digihuman - 数字人项目 - WebAPP 部分

## ℹ️ 描述

这是我们数字人项目的 WebAPP 部分, 使用 Next.js 14 开发。

## 🚀 初始化开发环境

下面是初始化环境的步骤, 可以选择两种版本中的任何一个版本(点击跳转)

- [手动输入指令](#manual)
- [自动运行指令](#auto)

<a id="manual">

### 手动输入指令

</a>

1. 使用指令`git clone`克隆本仓库到本地
2. 切换到`dev`分支
3. 在克隆后的项目根文件夹下, 运行指令`npm install -g pnpm@10.4.1`
4. 同样的位置, 运行指令`pnpm install`
5. 在项目根目录下创建`.env`文件, 向其中写入下面的内容(括号中是默认值, 即一般情况下会使用的值):

```text
MYSQL_HOST = "数据库服务主机名"(localhost)
MYSQL_PORT = 数据库连接端口(3306)
MYSQL_DATABASE = "digital_human_app_data"
MYSQL_USER = "数据库连接账户"(root)
MYSQL_PASSWORD = "数据库连接密码"
NEXTAUTH_SECRET =
```

6. 使用下面任意一种方式生成密钥，用于 NextAuth 鉴权:

   - 如果安装了`Git`，则默认拥有一个`openssl`程序。此时可以使用下面的指令:

     `openssl rand -base64 32`

   - 使用`node`内建模块生成:

     `node -e "console.log(require('crypto').randomBytes(32).toString('base64'))`

   - 使用`node`集成指令生成:

     `npx auth secret`

     生成之后, 会在当前目录下生成一个`.env.local`文件, 里面包含了一个密钥。将密钥部分复制，粘贴到`.env`文件中的`NEXTAUTH_SECRET =`的后面，再删除`.env.local`即可。

   上述三种方式等效。

7. 环境安装完成。此时可以手动输入`pnpm dev`来启动 Next.js

<a id="auto">

### 自动运行指令

> [!NOTE]
>
> 自动脚本为以后服务器持续集成而准备, 也可以本地部署使用

</a>

1. 使用指令`git clone`克隆本仓库到本地
2. 运行脚本`init-env.bat`
3. 等待指令执行完毕后, 环境安装即完成。此时可以运行`start-app.bat`来启动服务器

## 📚 数据库初始化

1. 在上述环境部署步骤都完成后，使用指令`pnpm dev`启动 Next.js
2. (**重要**)如果迁移前部署过数据库，则需要进行下面的操作之一，删除旧的数据，避免冲突(如果没有则直接跳到第 3 步):
   - 运行旧后端中的`delete_data.sql`中的几条删除数据指令，清空数据库
   - 直接在 mysql 中使用`drop database digital_human_app_data`删除整个数据库, 再用`create database digital_human_app_data`重新创建数据库
3. 最后在浏览器中访问[localhost:3000/seed](localhost:3000/seed)，等待页面显示"数据库初始化成功"即完成初始化

## 📃 项目信息

我们的数字人项目旨在创建一个完整的、可部署的、面向用户的数字人系统。
该仓库为系统的 WebAPP 部分，其中的前端部分可在各种现代 Web 浏览器中运行，并通过 C/S 机制与后端部分通信。

目前项目已迁移到使用 Next.js 开发，便于简化逻辑和简化视图更新流程。同时使用 Three.js 和 VRM 实现最重要的形象显示功能。使用 Material you 设计语言获得全新、清晰和精美的 UI。

目前，我们的仓库是私有的，仅允许合作者参与，包括提交问题、创建分支、更新文件等。
我们期望可以在整个项目完成后向大家开源 ❤️。
