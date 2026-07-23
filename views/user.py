"""
views/user.py — 用户认证蓝图 (user_page)
=========================================
蓝图前缀: /
主要路由:
  POST /register     — 用户注册 (cookie 存储 name + user_id)
  POST /login        — 用户登录 (kroos 自动获 admin session)
  GET  /logout       — 登出 (清除 cookie + session)
  GET  /user/<name>  — 个人中心页
  POST /user/update  — 更新个人资料

权限: kroos 登录后 session['is_admin']=True, 导航栏显示「后台管理」

关联: models.User, views/cart.py (get_current_user), templates/user.html
"""

from flask import Blueprint, render_template, request, jsonify, make_response, redirect, url_for, session
from models import User, db

user_page = Blueprint('user_page', __name__)


@user_page.route('/register', methods=['POST'])
def register():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    email = request.form.get('email', '').strip()

    if not username or not password:
        return jsonify({'code': 0, 'msg': '用户名和密码不能为空'})

    if len(username) < 2 or len(username) > 15:
        return jsonify({'code': 0, 'msg': '用户名长度应为2-15位'})

    if len(password) < 6:
        return jsonify({'code': 0, 'msg': '密码长度至少6位'})

    existing_user = User.query.filter_by(name=username).first()
    if existing_user:
        return jsonify({'code': 0, 'msg': '用户名已存在'})

    user = User(name=username, password=password, email=email)
    db.session.add(user)
    db.session.commit()

    resp = make_response(jsonify({'code': 1, 'msg': '注册成功'}))
    resp.set_cookie('name', username, max_age=60 * 60 * 24 * 30)
    resp.set_cookie('user_id', str(user.id), max_age=60 * 60 * 24 * 30)
    return resp


@user_page.route('/login', methods=['POST'])
def login():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()

    if not username or not password:
        return jsonify({'code': 0, 'msg': '用户名和密码不能为空'})

    # 管理员凭据兼容：首页弹窗登录也能获得管理员权限
    if username == 'kroos' and password == '123456':
        session['is_admin'] = True
        admin_user = User.query.filter_by(name='kroos').first()
        resp = make_response(jsonify({'code': 1, 'msg': '管理员登录成功'}))
        resp.set_cookie('name', username, max_age=60 * 60 * 24 * 30)
        resp.set_cookie('user_id', str(admin_user.id) if admin_user else '0', max_age=60 * 60 * 24 * 30)
        return resp

    user = User.query.filter_by(name=username, password=password).first()
    if not user:
        return jsonify({'code': 0, 'msg': '用户名或密码错误'})

    resp = make_response(jsonify({'code': 1, 'msg': '登录成功'}))
    resp.set_cookie('name', username, max_age=60 * 60 * 24 * 30)
    resp.set_cookie('user_id', str(user.id), max_age=60 * 60 * 24 * 30)
    return resp


@user_page.route('/logout')
def logout():
    session.pop('is_admin', None)
    resp = make_response(redirect(url_for('index_page.index')))
    resp.delete_cookie('name')
    resp.delete_cookie('user_id')
    return resp


@user_page.route('/user/<name>')
def user_profile(name):
    user = User.query.filter_by(name=name).first()
    if not user:
        return redirect(url_for('index_page.index'))
    return render_template('user.html', user=user)


@user_page.route('/user/update', methods=['POST'])
def update_profile():
    user_id = request.cookies.get('user_id')
    if not user_id:
        return jsonify({'code': 0, 'msg': '请先登录'})

    user = User.query.get(int(user_id))
    if not user:
        return jsonify({'code': 0, 'msg': '用户不存在'})

    email = request.form.get('email', '').strip()
    phone = request.form.get('phone', '').strip()
    address = request.form.get('address', '').strip()

    if email:
        user.email = email
    if phone:
        user.phone = phone
    if address:
        user.address = address

    db.session.commit()
    return jsonify({'code': 1, 'msg': '更新成功'})
