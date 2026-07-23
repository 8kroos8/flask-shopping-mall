/*
  main.js — 全站通用前端脚本
  ============================
  功能: 登录/注册弹窗 AJAX、购物车操作、搜索建议、页面交互
  依赖: jQuery 3.6.4
  关联: templates/layout.html (通过 <script> 引入), cart.html, detail.html
*/

$(function () {
    var navbarHeight = $('#mainNav').outerHeight();
    $('.masthead').css('padding-top', navbarHeight + 'px');

    $('#loginForm').submit(function (e) {
        e.preventDefault();
        $.ajax({
            url: '/login',
            type: 'POST',
            data: $(this).serialize(),
            success: function (res) {
                if (res.code === 1) {
                    location.reload();
                } else {
                    alert(res.msg);
                }
            }
        });
    });

    $('#registerForm').submit(function (e) {
        e.preventDefault();
        var username = $(this).find('[name="username"]').val();
        var password = $(this).find('[name="password"]').val();
        if (username.length < 2 || username.length > 15) {
            alert('用户名长度应为2-15位');
            return;
        }
        if (password.length < 6) {
            alert('密码长度至少6位');
            return;
        }
        $.ajax({
            url: '/register',
            type: 'POST',
            data: $(this).serialize(),
            success: function (res) {
                if (res.code === 1) {
                    location.reload();
                } else {
                    alert(res.msg);
                }
            }
        });
    });

    function updateCartCount() {
        $.ajax({
            url: '/cart',
            type: 'GET',
            success: function (html) {
                var cartCount = $(html).find('.cart-table tbody tr').length;
                var badge = $('#cart-badge');
                if (cartCount > 0) {
                    badge.text(cartCount).show();
                } else {
                    badge.hide();
                }
            }
        });
    }

    updateCartCount();

    $(document).on('click', '.add-to-cart-btn', function () {
        var btn = $(this);
        var productId = btn.data('product-id');
        btn.prop('disabled', true).html('<span class="spinner-border spinner-border-sm"></span>');
        $.ajax({
            url: '/cart/add',
            type: 'POST',
            data: { product_id: productId, quantity: 1 },
            success: function (res) {
                if (res.code === 1) {
                    alert(res.msg);
                    updateCartCount();
                } else {
                    alert(res.msg);
                }
                btn.prop('disabled', false).html('<i class="fas fa-cart-plus"></i> 加入购物车');
            },
            error: function () {
                alert('操作失败，请重试');
                btn.prop('disabled', false).html('<i class="fas fa-cart-plus"></i> 加入购物车');
            }
        });
    });

    $('#addToCartBtn').on('click', function () {
        var btn = $(this);
        var productId = btn.data('product-id');
        var qty = parseInt($('#qtyInput').val()) || 1;
        btn.prop('disabled', true).html('<span class="spinner-border spinner-border-sm"></span>');
        $.ajax({
            url: '/cart/add',
            type: 'POST',
            data: { product_id: productId, quantity: qty },
            success: function (res) {
                if (res.code === 1) {
                    alert(res.msg);
                    updateCartCount();
                } else {
                    alert(res.msg);
                }
                btn.prop('disabled', false).html('<i class="fas fa-cart-plus"></i> 加入购物车');
            },
            error: function () {
                alert('操作失败');
                btn.prop('disabled', false).html('<i class="fas fa-cart-plus"></i> 加入购物车');
            }
        });
    });

    $(document).on('click', '.qty-minus', function () {
        var id = $(this).data('id');
        var input = $('.qty-input[data-id="' + id + '"]');
        var v = parseInt(input.val());
        if (v > 1) {
            input.val(v - 1);
            updateCartItem(id, v - 1);
        }
    });

    $(document).on('click', '.qty-plus', function () {
        var id = $(this).data('id');
        var input = $('.qty-input[data-id="' + id + '"]');
        var v = parseInt(input.val());
        var max = parseInt(input.attr('max'));
        if (v < max) {
            input.val(v + 1);
            updateCartItem(id, v + 1);
        }
    });

    $(document).on('change', '.qty-input', function () {
        var id = $(this).data('id');
        var v = parseInt($(this).val());
        var max = parseInt($(this).attr('max'));
        if (isNaN(v) || v < 1) {
            $(this).val(1);
            v = 1;
        }
        if (v > max) {
            $(this).val(max);
            v = max;
        }
        updateCartItem(id, v);
    });

    function updateCartItem(itemId, quantity) {
        $.ajax({
            url: '/cart/update/' + itemId,
            type: 'POST',
            data: { quantity: quantity },
            success: function (res) {
                if (res.code === 1) {
                    $('.item-subtotal[data-id="' + itemId + '"]').text('¥' + res.item_total.toFixed(2));
                    $('#cartTotal').text('¥' + res.total_price.toFixed(2));
                    if ($('#checkoutTotal').length) {
                        $('#checkoutTotal').text('¥' + res.total_price.toFixed(2));
                    }
                }
            }
        });
    }

    $(document).on('click', '.remove-item', function () {
        if (!confirm('确认移除该商品？')) return;
        var btn = $(this);
        var itemId = btn.data('id');
        btn.prop('disabled', true);
        $.ajax({
            url: '/cart/remove/' + itemId,
            type: 'POST',
            success: function (res) {
                if (res.code === 1) {
                    $('#cart-item-' + itemId).fadeOut(300, function () {
                        $(this).remove();
                        if (res.cart_count === 0) {
                            location.reload();
                        } else {
                            $('#cartTotal').text('¥' + res.total_price.toFixed(2));
                            updateCartCount();
                        }
                    });
                }
            }
        });
    });

    $('#searchBtn').on('click', function () {
        var kw = $('#searchInput').val().trim();
        if (!kw) {
            window.location.href = '/products';
            return;
        }
        $.ajax({
            url: '/search',
            type: 'POST',
            data: { kw: kw },
            success: function (res) {
                if (res.code === 1) {
                    var html = '';
                    res.data.forEach(function (item) {
                        html += '<a href="/product/' + item.id + '" class="list-group-item list-group-item-action">' +
                            '<strong>' + item.name + '</strong> - <span class="text-danger">¥' + item.price + '</span>' +
                            '<small class="text-muted ml-2">' + item.brand + '</small>' +
                            '</a>';
                    });
                    $('#searchResults').html(html).show();
                } else {
                    $('#searchResults').html('<div class="list-group-item text-muted">未找到相关商品</div>').show();
                }
            }
        });
    });

    $('#searchInput').on('keypress', function (e) {
        if (e.which === 13) {
            $('#searchBtn').click();
        }
    });

    $(document).on('click', function (e) {
        if (!$(e.target).closest('#searchInput, #searchBtn, #searchResults').length) {
            $('#searchResults').hide();
        }
    });
});
