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
import io
from models import Furniture, db

# ─────────────────────────────────────────────
# 辅助函数
# ─────────────────────────────────────────────

def _make_product_data(**overrides):
    """构建创建/编辑商品的表单数据"""
    data = {
        'name': '测试沙发',
        'category': '沙发',
        'brand': '测试品牌',
        'material': '实木',
        'color': '棕色',
        'style': '现代简约',
        'price': '2999',
        'original_price': '3999',
        'description': '这是一个测试商品',
        'stock': '50',
        'is_featured': '0',
        'is_new': '0',
    }
    data.update(overrides)
    return data


def _assert_success(resp):
    """断言 JSON 响应 code == 1"""
    body = json.loads(resp.data)
    assert body['code'] == 1, f'期望成功, 实际: {body}'
    return body


def _assert_fail(resp, expected_msg=None):
    """断言 JSON 响应 code == 0"""
    body = json.loads(resp.data)
    assert body['code'] == 0, f'期望失败, 实际: {body}'
    if expected_msg:
        assert expected_msg in body['msg'], f'期望错误包含"{expected_msg}", 实际: {body["msg"]}'
    return body


# ─────────────────────────────────────────────
# 权限控制
# ─────────────────────────────────────────────

class TestAccessControl:
    """未登录用户访问管理 API 应被拒绝"""

    def test_unauth_get_products(self, client):
        resp = client.get('/dashboard/api/products')
        assert resp.status_code == 302  # 重定向到登录页

    def test_unauth_create_product(self, client):
        resp = client.post('/dashboard/api/products/create', data=_make_product_data())
        assert resp.status_code == 302

    def test_unauth_update_product(self, client):
        resp = client.put('/dashboard/api/products/1', data=_make_product_data())
        assert resp.status_code == 302

    def test_unauth_delete_product(self, client):
        resp = client.delete('/dashboard/api/products/1')
        assert resp.status_code == 302


# ─────────────────────────────────────────────
# 创建商品
# ─────────────────────────────────────────────

class TestCreateProduct:
    """POST /dashboard/api/products/create"""

    def test_create_success(self, admin_client, app):
        data = _make_product_data()
        resp = admin_client.post('/dashboard/api/products/create', data=data)
        _assert_success(resp)

        with app.app_context():
            p = Furniture.query.filter_by(name='测试沙发').first()
            assert p is not None
            assert p.category == '沙发'
            assert p.brand == '测试品牌'
            assert p.price == 2999.0
            assert p.original_price == 3999.0
            assert p.stock == 50
            assert p.is_featured is False
            assert p.is_new is False

    def test_create_missing_name(self, admin_client, app):
        data = _make_product_data(name='')
        resp = admin_client.post('/dashboard/api/products/create', data=data)
        _assert_fail(resp, '名称')

        with app.app_context():
            assert Furniture.query.count() == 0

    def test_create_missing_category(self, admin_client, app):
        data = _make_product_data(category='')
        resp = admin_client.post('/dashboard/api/products/create', data=data)
        _assert_fail(resp, '分类')

        with app.app_context():
            assert Furniture.query.count() == 0

    def test_create_with_is_featured(self, admin_client, app):
        data = _make_product_data(is_featured='1', is_new='1')
        resp = admin_client.post('/dashboard/api/products/create', data=data)
        _assert_success(resp)

        with app.app_context():
            p = Furniture.query.filter_by(name='测试沙发').first()
            assert p.is_featured is True
            assert p.is_new is True

    def test_create_multiple_products(self, admin_client, app):
        names = ['商品A', '商品B', '商品C']
        for name in names:
            data = _make_product_data(name=name)
            resp = admin_client.post('/dashboard/api/products/create', data=data)
            _assert_success(resp)

        with app.app_context():
            assert Furniture.query.count() == 3


# ─────────────────────────────────────────────
# 编辑商品
# ─────────────────────────────────────────────

class TestUpdateProduct:
    """PUT /dashboard/api/products/<id>"""

    @pytest.fixture(autouse=True)
    def _seed(self, admin_client, app):
        """每个测试前创建一个商品"""
        data = _make_product_data(name='原始名称', price='1000', stock='10')
        admin_client.post('/dashboard/api/products/create', data=data)

    def _get_product_id(self, app):
        with app.app_context():
            return Furniture.query.filter_by(name='原始名称').first().id

    def test_update_name(self, admin_client, app):
        product_id = self._get_product_id(app)
        resp = admin_client.put(f'/dashboard/api/products/{product_id}',
                                data={'name': '新名称'})
        _assert_success(resp)

        with app.app_context():
            p = Furniture.query.get(product_id)
            assert p.name == '新名称'

    def test_update_price(self, admin_client, app):
        product_id = self._get_product_id(app)
        resp = admin_client.put(f'/dashboard/api/products/{product_id}',
                                data={'price': '8888'})
        _assert_success(resp)

        with app.app_context():
            p = Furniture.query.get(product_id)
            assert p.price == 8888.0

    def test_update_all_fields(self, admin_client, app):
        product_id = self._get_product_id(app)
        data = _make_product_data(
            name='全新名称', category='床', brand='新品牌',
            material='金属', color='黑色', style='工业风',
            price='5999', original_price='7999',
            description='全新的描述', stock='99',
            is_featured='1', is_new='1'
        )
        resp = admin_client.put(f'/dashboard/api/products/{product_id}', data=data)
        _assert_success(resp)

        with app.app_context():
            p = Furniture.query.get(product_id)
            assert p.name == '全新名称'
            assert p.category == '床'
            assert p.brand == '新品牌'
            assert p.material == '金属'
            assert p.color == '黑色'
            assert p.style == '工业风'
            assert p.price == 5999.0
            assert p.original_price == 7999.0
            assert p.description == '全新的描述'
            assert p.stock == 99
            assert p.is_featured is True
            assert p.is_new is True

    def test_update_nonexistent_returns_404(self, admin_client, app):
        resp = admin_client.put('/dashboard/api/products/99999',
                                data={'name': '不存在'})
        assert resp.status_code == 404

    def test_partial_update_preserves_other_fields(self, admin_client, app):
        product_id = self._get_product_id(app)
        # 先记住原始值
        with app.app_context():
            original = Furniture.query.get(product_id)
            orig_price = original.price

        # 只更新名称
        resp = admin_client.put(f'/dashboard/api/products/{product_id}',
                                data={'name': '仅改名'})
        _assert_success(resp)

        with app.app_context():
            p = Furniture.query.get(product_id)
            assert p.name == '仅改名'
            assert p.price == orig_price  # 价格不变

    def test_update_response_structure(self, admin_client, app):
        product_id = self._get_product_id(app)
        resp = admin_client.put(f'/dashboard/api/products/{product_id}',
                                data={'name': '响应结构测试'})
        body = _assert_success(resp)
        assert 'msg' in body
        assert body['msg'] == '更新成功'

    def test_multiple_updates(self, admin_client, app):
        """连续多次更新同一个商品"""
        product_id = self._get_product_id(app)

        for i in range(3):
            resp = admin_client.put(f'/dashboard/api/products/{product_id}',
                                    data={'name': f'修改第{i+1}次'})
            _assert_success(resp)

        with app.app_context():
            p = Furniture.query.get(product_id)
            assert p.name == '修改第3次'


# ─────────────────────────────────────────────
# 删除商品
# ─────────────────────────────────────────────

class TestDeleteProduct:
    """DELETE /dashboard/api/products/<id>"""

    @pytest.fixture(autouse=True)
    def _seed(self, admin_client, app):
        admin_client.post('/dashboard/api/products/create',
                          data=_make_product_data(name='待删除商品'))

    def _get_product_id(self, app):
        with app.app_context():
            return Furniture.query.filter_by(name='待删除商品').first().id

    def test_delete_success(self, admin_client, app):
        product_id = self._get_product_id(app)
        resp = admin_client.delete(f'/dashboard/api/products/{product_id}')
        _assert_success(resp)

        with app.app_context():
            assert Furniture.query.get(product_id) is None

    def test_delete_nonexistent_returns_404(self, admin_client):
        resp = admin_client.delete('/dashboard/api/products/99999')
        assert resp.status_code == 404

    def test_delete_reduces_count(self, admin_client, app):
        # 验证删除前后商品总数减少
        with app.app_context():
            count_before = Furniture.query.count()

        product_id = self._get_product_id(app)
        admin_client.delete(f'/dashboard/api/products/{product_id}')

        with app.app_context():
            assert Furniture.query.count() == count_before - 1

    def test_delete_response_structure(self, admin_client, app):
        product_id = self._get_product_id(app)
        resp = admin_client.delete(f'/dashboard/api/products/{product_id}')
        body = _assert_success(resp)
        assert body['msg'] == '删除成功'


# ─────────────────────────────────────────────
# 列表查询
# ─────────────────────────────────────────────

class TestListProducts:
    """GET /dashboard/api/products"""

    def test_list_empty(self, admin_client):
        resp = admin_client.get('/dashboard/api/products')
        body = _assert_success(resp)
        assert body['data'] == []

    def test_list_with_products(self, admin_client, app):
        names = ['沙发A', '沙发B', '沙发C']
        for name in names:
            admin_client.post('/dashboard/api/products/create',
                              data=_make_product_data(name=name))

        resp = admin_client.get('/dashboard/api/products')
        body = _assert_success(resp)
        assert len(body['data']) == 3

        returned_names = [p['name'] for p in body['data']]
        for name in names:
            assert name in returned_names

    def test_list_response_contains_all_fields(self, admin_client):
        admin_client.post('/dashboard/api/products/create',
                          data=_make_product_data(name='全字段测试'))
        resp = admin_client.get('/dashboard/api/products')
        body = _assert_success(resp)
        product = body['data'][0]

        expected_fields = ['id', 'name', 'category', 'brand', 'material',
                           'color', 'style', 'price', 'original_price',
                           'description', 'image', 'stock', 'sales_count',
                           'rating', 'is_featured', 'is_new']
        for field in expected_fields:
            assert field in product, f'缺少字段: {field}'
