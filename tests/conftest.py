"""
tests/conftest.py — pytest 公共夹具
=====================================
功能: 提供测试用的 Flask 客户端 + 数据库初始化和清理

夹具:
  app    — 创建测试用 Flask 应用实例
  client — Flask 测试客户端 (自动跟随重定向)
  数据    — 2 件测试商品 + 1 个测试用户

作用域: function (每个测试函数独立隔离)

关联: app.py (create_app), test_admin_auth.py, test_product_crud.py
"""

import pytest
import sys
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from flask import Flask
from settings import db


class TestConfig:
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'test-secret-key'


def create_test_app():
    app = Flask(__name__, template_folder=os.path.join(BASE_DIR, 'templates'))
    app.config.from_object(TestConfig)
    db.init_app(app)

    from views.home import index_page
    from views.user import user_page
    from views.cart import cart_page
    from views.dashboard import dashboard_bp

    app.register_blueprint(index_page, url_prefix='/')
    app.register_blueprint(user_page, url_prefix='/')
    app.register_blueprint(cart_page, url_prefix='/')
    app.register_blueprint(dashboard_bp)

    with app.app_context():
        db.create_all()

    return app


@pytest.fixture
def app():
    test_app = create_test_app()
    with test_app.app_context():
        yield test_app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def admin_client(app):
    """已登录管理员的 test client"""
    client = app.test_client()
    with client.session_transaction() as sess:
        sess['is_admin'] = True
    return client
