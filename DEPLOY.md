# 雅居家居 Flask 项目 — 部署文档

## 1. 部署概览

| 项目 | 说明 |
|------|------|
| 项目名称 | 雅居家居 (Flask 家具电商平台) |
| 技术栈 | Flask 2.x + SQLAlchemy + MySQL + Bootstrap 4.6 + jQuery + ECharts |
| Python 版本 | 3.9+ (推荐 3.10~3.12) |
| 数据库 | MySQL 5.7+ / 8.0 |
| 默认端口 | 8085 |
| 静态文件 | `static/` 目录 (CSS/JS/图片) |
| 模板文件 | `templates/` 目录 (13 个 Jinja2 HTML) |

---

## 2. 本地开发环境部署 (Windows)

### 2.1 环境准备

```powershell
# 1. 确认 Python 版本 (>= 3.9)
python --version

# 2. 确认 pip 版本
pip --version

# 3. 确认 MySQL 服务运行
# Windows 服务 → MySQL80 → 启动
# 或命令: net start MySQL80
```

### 2.2 项目安装

```powershell
# 进入项目目录
cd "f:\python file about flask 3\furniture"

# 创建虚拟环境 (推荐)
python -m venv venv
.\venv\Scripts\activate

# 安装依赖
pip install flask flask-sqlalchemy pymysql

# 安装测试依赖 (可选)
pip install pytest
```

### 2.3 数据库初始化

```powershell
# 1. 登录 MySQL 创建数据库
mysql -u root -p
```

```sql
CREATE DATABASE IF NOT EXISTS furniture
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;
EXIT;
```

```powershell
# 2. 初始化种子数据
python init_db.py         # 建表 + 插入 20 件商品 + 3 个用户
python seed_orders.py     # 插入 20 条模拟订单
```

> 如 MySQL 密码非空，先编辑 `settings.py` 修改连接串。

### 2.4 启动

```powershell
python app.py
```

输出:
```
 * Running on http://127.0.0.1:8085
 * Debug mode: on
```

### 2.5 验证

| 页面 | 地址 |
|------|------|
| 前台首页 | `http://127.0.0.1:8085/` |
| 后台登录 | `http://127.0.0.1:8085/dashboard/login` |
| 测试 | `python -m pytest tests/ -q` |

---

## 3. Linux 生产环境部署 (CentOS / Ubuntu)

### 3.1 环境安装

#### CentOS 7/8

```bash
# 安装 Python 3.10
sudo yum install -y gcc openssl-devel bzip2-devel libffi-devel
cd /usr/src
sudo wget https://www.python.org/ftp/python/3.10.11/Python-3.10.11.tgz
sudo tar xzf Python-3.10.11.tgz
cd Python-3.10.11
sudo ./configure --enable-optimizations
sudo make altinstall

# 安装 MySQL 8.0
sudo yum install -y mysql-server
sudo systemctl start mysqld
sudo systemctl enable mysqld

# 获取临时密码
sudo grep 'temporary password' /var/log/mysqld.log
```

#### Ubuntu 20.04/22.04

```bash
# 安装 Python 3.10
sudo apt update
sudo apt install -y python3.10 python3.10-venv python3.10-dev

# 安装 MySQL 8.0
sudo apt install -y mysql-server
sudo systemctl start mysql
sudo systemctl enable mysql

# 安全初始化
sudo mysql_secure_installation
```

### 3.2 创建数据库

```bash
mysql -u root -p
```

```sql
CREATE DATABASE IF NOT EXISTS furniture
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'furniture_app'@'localhost' IDENTIFIED BY 'YourPassword123!';
GRANT ALL PRIVILEGES ON furniture.* TO 'furniture_app'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 3.3 部署项目

```bash
# 创建应用目录
sudo mkdir -p /opt/webapps
sudo chown $USER:$USER /opt/webapps
cd /opt/webapps

# 上传项目文件 (通过 scp / rsync / git)
# 方式一: scp 上传
# scp -r f:\python file about flask 3\furniture user@server:/opt/webapps/

# 方式二: Git 拉取 (如已托管)
# git clone <repo_url> furniture
cd furniture

# 创建虚拟环境
python3.10 -m venv venv
source venv/bin/activate

# 安装依赖
pip install --upgrade pip
pip install flask flask-sqlalchemy pymysql
pip install gunicorn gevent  # 生产级 WSGI 服务器

# 配置数据库连接
# 编辑 settings.py，替换为生产数据库连接串:
# SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://furniture_app:YourPassword123!@localhost:3306/furniture?charset=utf8mb4'
```

### 3.4 初始化数据

```bash
source venv/bin/activate
python init_db.py
python seed_orders.py
```

### 3.5 配置 settings.py

```python
# settings.py 生产环境修改示例
import os
from flask_sqlalchemy import SQLAlchemy
import pymysql

pymysql.install_as_MySQLdb()

class Config:
    # 生产环境密钥 (务必修改!)
    SECRET_KEY = os.environ.get('SECRET_KEY', 'change-me-to-random-string')

    # 生产数据库
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'mysql+pymysql://furniture_app:YourPassword123!@localhost:3306/furniture?charset=utf8mb4'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # 生产模式关闭 Debug
    DEBUG = False

db = SQLAlchemy()
```

### 3.6 使用环境变量 (推荐)

```bash
# 创建 .env 文件 (不要提交到 Git)
cat > .env << 'EOF'
SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')
DATABASE_URL=mysql+pymysql://furniture_app:YourPassword123!@localhost:3306/furniture?charset=utf8mb4
FLASK_ENV=production
EOF

echo ".env" >> .gitignore
```

---

## 4. 使用 Gunicorn 运行 (推荐)

### 4.1 直接启动

```bash
cd /opt/webapps/furniture
source venv/bin/activate

# 4 个 worker 进程, 绑定 8085 端口
gunicorn -w 4 -b 0.0.0.0:8085 app:app \
  --worker-class=gevent \
  --timeout 60 \
  --access-logfile /var/log/furniture/access.log \
  --error-logfile /var/log/furniture/error.log \
  --daemon
```

### 4.2 Systemd 服务 (推荐)

```bash
sudo mkdir -p /var/log/furniture
sudo chown $USER:$USER /var/log/furniture

sudo tee /etc/systemd/system/furniture.service << 'EOF'
[Unit]
Description=雅居家居 Flask 应用
After=network.target mysqld.service
Wants=mysqld.service

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/opt/webapps/furniture
Environment="PATH=/opt/webapps/furniture/venv/bin"
Environment="SECRET_KEY=your-production-secret-key"
Environment="DATABASE_URL=mysql+pymysql://furniture_app:YourPassword123!@localhost:3306/furniture?charset=utf8mb4"
ExecStart=/opt/webapps/furniture/venv/bin/gunicorn -w 4 -b 127.0.0.1:8085 app:app --worker-class=gevent --timeout 60
ExecReload=/bin/kill -HUP $MAINPID
Restart=always
RestartSec=5
StandardOutput=append:/var/log/furniture/access.log
StandardError=append:/var/log/furniture/error.log

[Install]
WantedBy=multi-user.target
EOF

# 启动并设置开机自启
sudo systemctl daemon-reload
sudo systemctl start furniture
sudo systemctl enable furniture
sudo systemctl status furniture
```

### 4.3 常用管理命令

```bash
# 查看状态
sudo systemctl status furniture

# 重启
sudo systemctl restart furniture

# 查看日志
sudo journalctl -u furniture -f
tail -f /var/log/furniture/access.log
```

---

## 5. Nginx 反向代理

### 5.1 安装 Nginx

```bash
# CentOS
sudo yum install -y nginx

# Ubuntu
sudo apt install -y nginx
```

### 5.2 Nginx 配置

```bash
sudo tee /etc/nginx/conf.d/furniture.conf << 'EOF'
server {
    listen 80;
    server_name your-domain.com;  # 替换为实际域名

    client_max_body_size 10M;  # 图片上传 5MB, 留余量

    # 静态文件直接由 Nginx 服务 (性能优化)
    location /static/ {
        alias /opt/webapps/furniture/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # 代理到 Gunicorn
    location / {
        proxy_pass http://127.0.0.1:8085;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }
}
EOF

# 测试配置
sudo nginx -t

# 启动
sudo systemctl start nginx
sudo systemctl enable nginx
```

### 5.3 HTTPS 配置 (Let's Encrypt)

```bash
# 安装 certbot
# CentOS
sudo yum install -y certbot python3-certbot-nginx

# Ubuntu
sudo apt install -y certbot python3-certbot-nginx

# 申请证书 (自动修改 Nginx 配置)
sudo certbot --nginx -d your-domain.com

# 自动续期 (crontab)
sudo crontab -e
# 添加: 0 3 * * * /usr/bin/certbot renew --quiet --post-hook "systemctl reload nginx"
```

---

## 6. Docker 部署

### 6.1 Dockerfile

项目根目录创建 `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc default-libmysqlclient-dev pkg-config \
    && rm -rf /var/lib/apt/lists/*

# 安装 Python 依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目文件
COPY . .

# 创建上传目录
RUN mkdir -p static/img

EXPOSE 8085

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8085", "app:app", "--worker-class=gevent", "--timeout=60"]
```

### 6.2 requirements.txt

创建 `requirements.txt`:

```
flask>=2.3,<3.0
flask-sqlalchemy>=3.0,<4.0
pymysql>=1.0,<2.0
gunicorn>=21.0
gevent>=23.0
```

### 6.3 docker-compose.yml

创建 `docker-compose.yml`:

```yaml
version: '3.8'

services:
  mysql:
    image: mysql:8.0
    container_name: furniture_mysql
    restart: always
    environment:
      MYSQL_ROOT_PASSWORD: root_password
      MYSQL_DATABASE: furniture
      MYSQL_USER: furniture_app
      MYSQL_PASSWORD: app_password
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
      - ./db_mysql.sql:/docker-entrypoint-initdb.d/01_init.sql
    command: --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci

  app:
    build: .
    container_name: furniture_app
    restart: always
    depends_on:
      - mysql
    environment:
      SECRET_KEY: "your-production-secret-key"
      DATABASE_URL: "mysql+pymysql://furniture_app:app_password@mysql:3306/furniture?charset=utf8mb4"
    ports:
      - "8085:8085"
    volumes:
      - ./static/img:/app/static/img

volumes:
  mysql_data:
```

### 6.4 构建与启动

```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d

# 初始化数据库 (首次)
docker-compose exec app python init_db.py
docker-compose exec app python seed_orders.py

# 查看日志
docker-compose logs -f app

# 停止
docker-compose down
```

---

## 7. Windows IIS 部署 (可选)

### 7.1 安装必要软件

1. 安装 [Python 3.10+](https://www.python.org/downloads/)
2. 安装 IIS (控制面板 → 启用 Windows 功能 → Internet Information Services)
3. 安装 [URL Rewrite Module](https://www.iis.net/downloads/microsoft/url-rewrite)

### 7.2 安装 wfastcgi

```powershell
pip install wfastcgi
wfastcgi-enable
```

### 7.3 配置 IIS

```
# IIS 管理器
Add Website →
  名称: furniture
  物理路径: f:\python file about flask 3\furniture
  端口: 8085

# Handler Mappings → Add Module Mapping
  请求路径: *
  模块: FastCgiModule
  可执行文件: "python.exe路径"|"wfastcgi.py路径"
  名称: FlaskHandler
```

> Windows 生产环境建议直接使用 `python app.py` + NSSM 注册为 Windows 服务，或使用 Docker Desktop。

---

## 8. Windows 服务注册 (使用 NSSM)

### 8.1 安装 NSSM

从 https://nssm.cc/download 下载 `nssm.exe`，放入系统 PATH 或项目目录。

### 8.2 注册服务

```powershell
# 以管理员身份运行
nssm install FurnitureApp

# 在弹出的 GUI 中配置:
# Application Path: C:\Python310\python.exe (你的 Python 路径)
# Startup Directory: f:\python file about flask 3\furniture
# Arguments: app.py
# 点击 Install service

# 或命令行方式
nssm install FurnitureApp "C:\Python310\python.exe" "app.py"
nssm set FurnitureApp AppDirectory "f:\python file about flask 3\furniture"
nssm set FurnitureApp AppStdout "f:\python file about flask 3\furniture\logs\stdout.log"
nssm set FurnitureApp AppStderr "f:\python file about flask 3\furniture\logs\stderr.log"

# 创建日志目录
mkdir logs

# 启动服务
nssm start FurnitureApp
```

### 8.3 管理服务

```powershell
nssm start FurnitureApp     # 启动
nssm stop FurnitureApp      # 停止
nssm restart FurnitureApp   # 重启
nssm status FurnitureApp    # 状态
nssm remove FurnitureApp    # 卸载 (先停止)
```

---

## 9. 安全检查清单

部署到生产环境前请确认:

| # | 检查项 | 说明 |
|---|--------|------|
| 1 | 修改 `SECRET_KEY` | 使用 `secrets.token_hex(32)` 生成随机密钥 |
| 2 | 修改数据库密码 | 不要使用默认 root/空密码 |
| 3 | 关闭 Debug 模式 | `app.py` 中 `debug=False` |
| 4 | 限制上传大小 | Nginx `client_max_body_size 10M` |
| 5 | 防火墙规则 | 仅开放 80/443 端口，8085 仅本地访问 |
| 6 | 文件权限 | `static/img/` 目录 www-data 可写 |
| 7 | `.env` / 密钥不入 Git | 加入 `.gitignore` |
| 8 | 关闭 MySQL 远程连接 | `bind-address = 127.0.0.1` |
| 9 | HTTPS 强制 | Nginx 配置 HTTP → HTTPS 重定向 |
| 10 | 定期备份数据库 | `mysqldump` + cron 定时任务 |

---

## 10. 数据库备份

### 10.1 手动备份

```bash
# Linux
mysqldump -u root -p furniture > furniture_backup_$(date +%Y%m%d).sql

# Windows PowerShell
mysqldump -u root -p furniture > furniture_backup_$(Get-Date -Format yyyyMMdd).sql
```

### 10.2 自动备份 (Linux crontab)

```bash
# 每日凌晨 2 点备份
crontab -e

0 2 * * * mysqldump -u root -p'YourPassword' furniture > /opt/backups/furniture_$(date +\%Y\%m\%d).sql
0 3 * * * find /opt/backups/ -name "furniture_*.sql" -mtime +7 -delete  # 保留 7 天
```

### 10.3 恢复

```bash
mysql -u root -p furniture < furniture_backup_20250610.sql
```

---

## 11. 性能调优建议

| 场景 | 建议 |
|------|------|
| Gunicorn worker 数 | `2 * CPU核心数 + 1` (一般 4~8 个) |
| MySQL 连接池 | SQLAlchemy `pool_size=10, max_overflow=20` |
| 静态文件 | Nginx 直接 serve，配置 expires 缓存头 |
| 数据库索引 | `Furniture.category`, `Furniture.brand`, `Order.status` 加索引 |
| 内存估算 | Flask + Gunicorn 4 workers ≈ 400~800MB |
| 并发用户 | 单机可支撑 200~500 并发 (取决于数据量) |

### 数据库索引建议

```sql
-- 在 MySQL 中执行
CREATE INDEX idx_furniture_category ON furniture(category);
CREATE INDEX idx_furniture_brand ON furniture(brand);
CREATE INDEX idx_furniture_sales ON furniture(sales_count DESC);
CREATE INDEX idx_order_status ON `order`(status);
CREATE INDEX idx_order_user_id ON `order`(user_id);
CREATE INDEX idx_order_created ON `order`(created_at);
CREATE INDEX idx_review_product ON review(product_id);
```

---

## 12. 故障排查

### 问题: 502 Bad Gateway (Nginx 代理)

```bash
# 检查 Gunicorn 是否运行
sudo systemctl status furniture
ps aux | grep gunicorn

# 检查端口占用
sudo netstat -tlnp | grep 8085

# 查看 Gunicorn 日志
tail -50 /var/log/furniture/error.log
```

### 问题: 数据库连接失败

```bash
# 检查 MySQL 服务
sudo systemctl status mysql

# 测试连接
mysql -u furniture_app -p -h 127.0.0.1 furniture

# 检查 Python 连接
python -c "from settings import db; from app import app; app.app_context().push(); db.engine.connect(); print('OK')"
```

### 问题: 静态文件 404

```bash
# 确认 Nginx 配置中 alias 路径正确
ls -la /opt/webapps/furniture/static/

# 确认文件权限
sudo chown -R www-data:www-data /opt/webapps/furniture/static/
```

### 问题: 上传图片失败

```bash
# 确认上传目录存在且可写
ls -la /opt/webapps/furniture/static/img/
sudo chmod 755 /opt/webapps/furniture/static/img/
```

---

## 13. 快速部署一键脚本 (Linux)

```bash
#!/bin/bash
# deploy.sh — 快速部署脚本
set -e

APP_DIR="/opt/webapps/furniture"
VENV_DIR="$APP_DIR/venv"

echo "=== 安装系统依赖 ==="
sudo apt update
sudo apt install -y python3.10 python3.10-venv python3.10-dev mysql-server nginx

echo "=== 创建应用目录 ==="
sudo mkdir -p $APP_DIR
sudo chown $USER:$USER $APP_DIR

echo "=== 创建虚拟环境 ==="
python3.10 -m venv $VENV_DIR
source $VENV_DIR/bin/activate
pip install flask flask-sqlalchemy pymysql gunicorn gevent

echo "=== 初始化数据库 ==="
python init_db.py
python seed_orders.py

echo "=== 配置 Systemd 服务 ==="
# ... (参考第 4.2 节)

echo "=== 配置 Nginx ==="
# ... (参考第 5.2 节)

echo "=== 启动服务 ==="
sudo systemctl daemon-reload
sudo systemctl start furniture
sudo systemctl enable furniture
sudo systemctl restart nginx

echo "=== 部署完成! ==="
echo "访问: http://$(hostname -I | awk '{print $1}')/"
```
