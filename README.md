# 雅居家居

一个基于 Flask、SQLAlchemy 和 MySQL 的家具商城示例项目，包含商品展示、搜索、用户注册与登录、购物车、订单以及后台管理功能。

## 环境要求

- Python 3.9 或更高版本
- MySQL 5.7 或 MySQL 8.0

## 下载与安装

```bash
git clone <你的 GitHub 仓库地址>
cd <仓库目录>
python -m venv .venv
```

Windows PowerShell 激活虚拟环境：

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS 或 Linux 激活虚拟环境：

```bash
source .venv/bin/activate
```

安装依赖：

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 配置 MySQL

先登录 MySQL 并创建数据库：

```sql
CREATE DATABASE IF NOT EXISTS furniture
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;
```

复制环境变量示例文件：

Windows PowerShell：

```powershell
Copy-Item .env.example .env
```

macOS 或 Linux：

```bash
cp .env.example .env
```

打开 `.env`，填写自己的 MySQL 用户名、密码和随机密钥：

```dotenv
DATABASE_URL=mysql+pymysql://root:你的密码@127.0.0.1:3306/furniture?charset=utf8mb4
SECRET_KEY=你的随机密钥
FLASK_DEBUG=1
```

可以使用下面的命令生成随机密钥：

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

如果数据库密码包含 `@`、`:`、`/` 等特殊字符，需要先对密码进行 URL 编码。

## 初始化数据

```bash
python init_db.py
python seed_orders.py
```

`init_db.py` 会创建数据表并写入示例商品和用户，`seed_orders.py` 会添加演示订单。也可以使用 `db_mysql.sql` 手动初始化数据库，但不要与 `init_db.py` 重复执行。

## 启动项目

```bash
python app.py
```

浏览器访问：

- 商城首页：<http://127.0.0.1:8085/>
- 后台登录：<http://127.0.0.1:8085/dashboard/login>

项目内置的账号和密码仅用于本地演示。部署到公网前，请修改示例账号、后台密码，设置 `FLASK_DEBUG=0`，并使用权限受限的专用数据库用户。

## 运行测试

测试使用内存中的 SQLite 数据库，不会修改本地 MySQL 数据：

```bash
python -m pytest tests -q
```

## 主要目录

```text
app.py              Flask 应用入口
settings.py         环境变量和数据库配置
models.py           数据模型
views/              页面与接口路由
templates/          Jinja2 页面模板
static/             CSS、JavaScript 和图片资源
tests/              自动化测试
init_db.py          数据库及示例数据初始化
seed_orders.py      示例订单生成
db_mysql.sql        MySQL 初始化脚本
```

本地的 `.env`、虚拟环境、缓存和数据库文件已通过 `.gitignore` 排除，不应上传到 GitHub。
