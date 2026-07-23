"""
app.py — Flask 应用入口
========================
功能: 创建 Flask 应用实例,注册 4 个蓝图,启动开发服务器
端口: 8085  |  调试模式: ON

蓝图注册:
  index_page   (/)          — 首页 / 商品列表 / 商品详情 / 搜索 / 评分
  user_page    (/)          — 注册 / 登录 / 登出 / 个人中心
  cart_page    (/)          — 购物车 / 结算 / 下单 / 我的订单
  dashboard_bp (/dashboard) — 后台管理（仪表盘 / 用户 / 商品 / 订单 CRUD）

依赖: settings.Config, models.db, views.*
启动: python app.py
"""

from flask import Flask
from settings import Config, db
from views.home import index_page
from views.user import user_page
from views.cart import cart_page
from views.dashboard import dashboard_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)

    app.register_blueprint(index_page, url_prefix='/')
    app.register_blueprint(user_page, url_prefix='/')
    app.register_blueprint(cart_page, url_prefix='/')
    app.register_blueprint(dashboard_bp)

    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=8085)
