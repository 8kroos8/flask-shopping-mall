"""
settings.py — 应用配置
======================
功能: SQLAlchemy 实例化、MySQL 连接配置、应用密钥
数据库: MySQL → root@127.0.0.1:3306/furniture (编码 utf8mb4)

关键配置:
  SQLALCHEMY_DATABASE_URI — MySQL 连接串
  SECRET_KEY              — Flask session 加密密钥
  BASE_DIR                — 项目根目录路径
  db                      — 全局 SQLAlchemy 实例 (被 models.py 导入)

关联: models.py (导入 db), app.py (导入 Config + db)
"""

import os
import secrets
from flask_sqlalchemy import SQLAlchemy
import pymysql

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    # 兼容尚未重新安装 requirements.txt 的旧开发环境。
    def load_dotenv(*args, **kwargs):
        return False

pymysql.install_as_MySQLdb()

db = SQLAlchemy()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, '.env'))


class Config:
    DEBUG = os.environ.get('FLASK_DEBUG', '1').lower() in ('1', 'true', 'yes', 'on')
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'mysql+pymysql://root@127.0.0.1:3306/furniture?charset=utf8mb4'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
