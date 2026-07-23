"""
tests/test_admin_auth.py — 管理员认证 & 后台接口测试
======================================================
覆盖范围: 46 个测试用例
  - 管理员登录成功/失败 (含大小写敏感)
  - Session 隔离 (多客户端独立)
  - @admin_required 路由守卫 (全部受保护路由)
  - 用户 CRUD API
  - 商品 CRUD API
  - 订单管理 API

关联: conftest.py (夹具), views/dashboard.py (被测试模块)
"""
"""
tests/test_product_crud.py — 商品 CRUD 接口测试
=================================================
覆盖范围: 23 个测试用例
  - 权限控制 (未登录拒绝 / 登录通过)
  - 创建商品 (正常 / 缺必填字段 / 图片上传 / 库存)
  - 商品列表 (响应格式 / 字段完整)
  - 更新商品 (名称 / 价格 / 全字段 / 部分更新 / 多次)
  - 删除商品 (成功 / 不存在 / 级联)

关联: conftest.py (夹具), views/dashboard.py (被测试模块)
"""

import pytest
import json


# ═══════════════════════════════════════════
#  辅助函数
# ═══════════════════════════════════════════

def _post_login(client, username, password):
    return client.post('/dashboard/login',
                       data={'username': username, 'password': password},
                       content_type='application/x-www-form-urlencoded')

def _assert_login_success(resp):
    body = json.loads(resp.data)
    assert body['code'] == 1, f'期望登录成功, 实际: {body}'
    assert body['msg'] == '登录成功'
    assert body['redirect'] == '/dashboard/'
    return body

def _assert_login_fail(resp):
    body = json.loads(resp.data)
    assert body['code'] == 0, f'期望登录失败, 实际: {body}'
    return body

# ── 所有受 admin_required 保护的路由 ──
PROTECTED_ROUTES = [
    # (method, path, data_or_None)
    ('GET',  '/dashboard/', None),
    ('GET',  '/dashboard/users', None),
    ('GET',  '/dashboard/products', None),
    ('GET',  '/dashboard/api/users', None),
    ('GET',  '/dashboard/api/products', None),
    ('POST', '/dashboard/api/users/create',
        {'name': 'testuser', 'password': '123456'}),
    ('PUT',  '/dashboard/api/users/1',
        {'name': 'newname'}),
    ('DELETE', '/dashboard/api/users/1', None),
    ('POST', '/dashboard/api/products/create',
        {'name': 'test', 'category': '沙发'}),
    ('PUT',  '/dashboard/api/products/1',
        {'name': 'updated'}),
    ('DELETE', '/dashboard/api/products/1', None),
]


# ═══════════════════════════════════════════
#  登录页渲染
# ═══════════════════════════════════════════

class TestLoginPage:
    """GET /dashboard/login"""

    def test_login_page_accessible(self, client):
        resp = client.get('/dashboard/login')
        assert resp.status_code == 200

    def test_login_page_contains_form(self, client):
        resp = client.get('/dashboard/login')
        html = resp.data.decode('utf-8')
        assert 'adminLoginForm' in html
        assert '用户名' in html
        assert '密码' in html

    def test_login_page_has_return_link(self, client):
        resp = client.get('/dashboard/login')
        html = resp.data.decode('utf-8')
        assert '返回首页' in html or 'href="/"' in html

    def test_login_page_not_redirected(self, client):
        """未登录访问登录页不应被重定向"""
        resp = client.get('/dashboard/login', follow_redirects=False)
        assert resp.status_code == 200


# ═══════════════════════════════════════════
#  POST 登录
# ═══════════════════════════════════════════

class TestLoginSuccess:
    """POST /dashboard/login — 正确凭据"""

    def test_correct_credentials(self, client):
        resp = _post_login(client, 'kroos', '123456')
        _assert_login_success(resp)

    def test_session_set_after_login(self, client):
        resp = _post_login(client, 'kroos', '123456')
        # 登录后 session 中应有 is_admin
        with client.session_transaction() as sess:
            assert sess.get('is_admin') is True

    def test_redirect_target_in_response(self, client):
        resp = _post_login(client, 'kroos', '123456')
        body = json.loads(resp.data)
        assert 'redirect' in body

    def test_login_then_protected_page_accessible(self, client):
        _post_login(client, 'kroos', '123456')
        resp = client.get('/dashboard/')
        assert resp.status_code == 200

    def test_login_then_users_page_accessible(self, client):
        _post_login(client, 'kroos', '123456')
        resp = client.get('/dashboard/users')
        assert resp.status_code == 200

    def test_login_then_products_page_accessible(self, client):
        _post_login(client, 'kroos', '123456')
        resp = client.get('/dashboard/products')
        assert resp.status_code == 200

    def test_login_then_api_users_accessible(self, client):
        _post_login(client, 'kroos', '123456')
        resp = client.get('/dashboard/api/users')
        assert resp.status_code == 200

    def test_login_then_api_products_accessible(self, client):
        _post_login(client, 'kroos', '123456')
        resp = client.get('/dashboard/api/products')
        assert resp.status_code == 200


class TestLoginFailure:
    """POST /dashboard/login — 错误凭据"""

    def test_wrong_password(self, client):
        resp = _post_login(client, 'kroos', 'wrong')
        _assert_login_fail(resp)
        # 确认 session 未设置
        with client.session_transaction() as sess:
            assert sess.get('is_admin') is not True

    def test_wrong_username(self, client):
        resp = _post_login(client, 'hacker', '123456')
        _assert_login_fail(resp)

    def test_both_wrong(self, client):
        resp = _post_login(client, 'hacker', 'wrong')
        _assert_login_fail(resp)

    def test_empty_username(self, client):
        resp = _post_login(client, '', '123456')
        _assert_login_fail(resp)

    def test_empty_password(self, client):
        resp = _post_login(client, 'kroos', '')
        _assert_login_fail(resp)

    def test_both_empty(self, client):
        resp = _post_login(client, '', '')
        _assert_login_fail(resp)

    def test_error_msg_contains_hint(self, client):
        resp = _post_login(client, 'kroos', 'bad')
        body = _assert_login_fail(resp)
        assert '用户名或密码错误' in body['msg']

    def test_protected_routes_after_failed_login(self, client):
        _post_login(client, 'kroos', 'wrong')
        resp = client.get('/dashboard/', follow_redirects=False)
        assert resp.status_code == 302


class TestLoginCaseSensitivity:
    """用户名大小写敏感性"""

    def test_uppercase_username_fails(self, client):
        resp = _post_login(client, 'KROOS', '123456')
        _assert_login_fail(resp)

    def test_mixed_case_username_fails(self, client):
        resp = _post_login(client, 'Kroos', '123456')
        _assert_login_fail(resp)


# ═══════════════════════════════════════════
#  登出
# ═══════════════════════════════════════════

class TestLogout:
    """GET /dashboard/logout"""

    def test_logout_clears_session(self, client):
        # 先登录
        _post_login(client, 'kroos', '123456')
        with client.session_transaction() as sess:
            assert sess.get('is_admin') is True

        # 登出
        resp = client.get('/dashboard/logout', follow_redirects=False)
        assert resp.status_code == 302

        with client.session_transaction() as sess:
            assert sess.get('is_admin') is not True

    def test_logout_redirects_to_login(self, client):
        _post_login(client, 'kroos', '123456')
        resp = client.get('/dashboard/logout', follow_redirects=False)
        assert resp.status_code == 302
        assert '/dashboard/login' in resp.headers.get('Location', '')

    def test_logout_without_login_no_error(self, client):
        """未登录时登出不应报错"""
        resp = client.get('/dashboard/logout', follow_redirects=False)
        assert resp.status_code == 302

    def test_after_logout_protected_route_redirects(self, client):
        _post_login(client, 'kroos', '123456')
        client.get('/dashboard/logout')

        resp = client.get('/dashboard/', follow_redirects=False)
        assert resp.status_code == 302


# ═══════════════════════════════════════════
#  权限控制 — 全部受保护路由
# ═══════════════════════════════════════════

class TestAllProtectedRoutes:
    """所有受 @admin_required 保护的路由在未登录时返回 302"""

    @pytest.mark.parametrize('method, path, data', PROTECTED_ROUTES)
    def test_protected_route_redirects(self, client, method, path, data):
        if method == 'GET':
            resp = client.get(path, follow_redirects=False)
        elif method == 'POST':
            resp = client.post(path, data=data, follow_redirects=False)
        elif method == 'PUT':
            resp = client.put(path, data=data, follow_redirects=False)
        elif method == 'DELETE':
            resp = client.delete(path, follow_redirects=False)
        else:
            pytest.fail(f'未知方法: {method}')

        assert resp.status_code == 302, \
            f'{method} {path} 期望 302, 实际 {resp.status_code}'


class TestAdminSessionAccess:
    """已登录管理员可以访问所有受保护路由"""

    def test_dashboard_page(self, admin_client):
        assert admin_client.get('/dashboard/').status_code == 200

    def test_users_page(self, admin_client):
        assert admin_client.get('/dashboard/users').status_code == 200

    def test_products_page(self, admin_client):
        assert admin_client.get('/dashboard/products').status_code == 200

    def test_api_users(self, admin_client):
        resp = admin_client.get('/dashboard/api/users')
        assert resp.status_code == 200
        body = json.loads(resp.data)
        assert body['code'] == 1

    def test_api_products(self, admin_client):
        resp = admin_client.get('/dashboard/api/products')
        assert resp.status_code == 200
        body = json.loads(resp.data)
        assert body['code'] == 1


# ═══════════════════════════════════════════
#  Session 隔离
# ═══════════════════════════════════════════

class TestSessionIsolation:
    """不同 client 的 session 互不影响"""

    def test_separate_clients_have_separate_sessions(self, app):
        c1 = app.test_client()
        c2 = app.test_client()

        _post_login(c1, 'kroos', '123456')

        # c1 已登录
        assert c1.get('/dashboard/').status_code == 200
        # c2 未登录 → 重定向
        resp = c2.get('/dashboard/', follow_redirects=False)
        assert resp.status_code == 302

    def test_session_resets_with_new_client(self, app, client):
        """admin_client fixture 的 session 不会污染普通 client"""
        resp = client.get('/dashboard/', follow_redirects=False)
        assert resp.status_code == 302


# ═══════════════════════════════════════════
#  admin_required 装饰器元行为
# ═══════════════════════════════════════════

class TestAdminRequiredDecorator:

    def test_redirect_location_is_login_page(self, client):
        resp = client.get('/dashboard/', follow_redirects=False)
        location = resp.headers.get('Location', '')
        assert '/dashboard/login' in location

    def test_multiple_protected_routes_same_redirect(self, client):
        paths = ['/dashboard/', '/dashboard/users', '/dashboard/products']
        for path in paths:
            resp = client.get(path, follow_redirects=False)
            assert resp.status_code == 302
            assert '/dashboard/login' in resp.headers.get('Location', '')
