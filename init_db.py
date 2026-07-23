"""
init_db.py — 数据库初始化脚本 (Python 版)
==========================================
功能: 通过 SQLAlchemy ORM 创建表并插入种子数据
种子: 20 件家具商品 + 3 个用户 (kroos / test / demo)

注意: 已有数据时跳过插入（幂等）
关联: app.py, models.py, db_mysql.sql (SQL 版等价脚本)
用法: python init_db.py
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import app
from models import db, Furniture, User

FURNITURE_DATA = [
    {"name": "北欧简约三人沙发", "category": "沙发", "brand": "宜家", "material": "棉麻+实木", "color": "浅灰",
     "style": "北欧", "price": 2999, "original_price": 4599, "stock": 50, "is_featured": True, "is_new": True,
     "rating": 4.8, "sales_count": 320,
     "description": "采用进口实木框架与高密度回弹海绵，棉麻面料透气舒适。简约北欧设计，百搭各种家居风格。三人位尺寸：210cm×85cm×75cm，承重可达300kg。",
     "image": "furniture.png"},
    {"name": "轻奢真皮单人沙发", "category": "沙发", "brand": "全友", "material": "头层牛皮+不锈钢", "color": "深棕",
     "style": "轻奢", "price": 1899, "original_price": 2899, "stock": 30, "is_featured": True, "is_new": False,
     "rating": 4.6, "sales_count": 185,
     "description": "头层牛皮包裹，触感细腻柔软。高弹海绵座垫搭配独立弹簧包，坐感舒适不塌陷。不锈钢脚架稳固耐用，适合书房、卧室一角。",
     "image": "furniture.png"},
    {"name": "美式复古真皮沙发组合", "category": "沙发", "brand": "林氏木业", "material": "头层牛皮+实木", "color": "复古棕",
     "style": "美式", "price": 5299, "original_price": 7599, "stock": 15, "is_featured": True, "is_new": False,
     "rating": 4.9, "sales_count": 420,
     "description": "经典美式拉扣设计，复古铆钉装饰。全套含三人位+贵妃榻，总长320cm。高密度海绵+独立袋装弹簧，久坐不累。",
     "image": "furniture.png"},
    {"name": "现代简约双人床1.8米", "category": "床", "brand": "全友", "material": "实木+高密度板", "color": "白色",
     "style": "现代", "price": 2599, "original_price": 3899, "stock": 40, "is_featured": True, "is_new": True,
     "rating": 4.7, "sales_count": 510,
     "description": "1.8米×2米大床，采用E1级环保板材，实木排骨架承重稳固。简约白色搭配自然木纹，适合现代风格卧室。床头带USB充电口与感应灯带。",
     "image": "furniture.png"},
    {"name": "实木中式双人床1.5米", "category": "床", "brand": "源氏木语", "material": "北美白橡木", "color": "原木色",
     "style": "中式", "price": 3899, "original_price": 5599, "stock": 20, "is_featured": True, "is_new": False,
     "rating": 4.9, "sales_count": 290,
     "description": "100%北美进口白橡木打造，榫卯结构牢固耐用。1.5米×2米尺寸，床头带储物暗格。环保木蜡油涂装，零甲醛无异味。",
     "image": "furniture.png"},
    {"name": "意式极简真皮双人床", "category": "床", "brand": "慕思", "material": "牛皮+实木", "color": "深灰",
     "style": "意式", "price": 6599, "original_price": 8999, "stock": 10, "is_featured": False, "is_new": True,
     "rating": 4.8, "sales_count": 150,
     "description": "意大利设计风格，靠背采用优质牛皮软包，床架为进口落叶松木。1.8米×2米，齐边设计节省空间。静音排骨架承重500kg。",
     "image": "furniture.png"},
    {"name": "实木伸缩折叠餐桌", "category": "餐桌", "brand": "源氏木语", "material": "橡胶木", "color": "胡桃色",
     "style": "日式", "price": 1699, "original_price": 2599, "stock": 35, "is_featured": True, "is_new": True,
     "rating": 4.6, "sales_count": 600,
     "description": "1.2米可伸缩至1.6米，满足2-8人用餐需求。橡胶木实木桌面，圆角设计安全防撞。折叠收纳仅1.2米，小户型必备。",
     "image": "furniture.png"},
    {"name": "现代岩板餐桌组合", "category": "餐桌", "brand": "顾家家居", "material": "岩板+碳素钢", "color": "白色",
     "style": "现代", "price": 2299, "original_price": 3499, "stock": 25, "is_featured": False, "is_new": True,
     "rating": 4.7, "sales_count": 380,
     "description": "1.4米×0.8米岩板桌面，耐高温、耐刮擦、易清洁。碳素钢框架稳固承重，搭配4把皮质餐椅，一套搞定餐厅。",
     "image": "furniture.png"},
    {"name": "人体工学办公椅", "category": "椅子", "brand": "网易严选", "material": "网布+尼龙", "color": "黑色",
     "style": "现代", "price": 1299, "original_price": 1999, "stock": 60, "is_featured": True, "is_new": False,
     "rating": 4.8, "sales_count": 1200,
     "description": "4D可调扶手+135°后仰+头枕+腰靠，人体工学设计保护脊椎。透气网布座垫，久坐不闷热。承重150kg，质保5年。",
     "image": "furniture.png"},
    {"name": "北欧实木餐椅4把装", "category": "椅子", "brand": "宜家", "material": "白蜡木", "color": "原木色",
     "style": "北欧", "price": 899, "original_price": 1299, "stock": 45, "is_featured": False, "is_new": True,
     "rating": 4.5, "sales_count": 750,
     "description": "白蜡木实木框架，承重稳固。弧形靠背贴合人体曲线，久坐也舒适。4把装性价比高，适合餐桌搭配。",
     "image": "furniture.png"},
    {"name": "现代简约电视柜组合", "category": "柜子", "brand": "林氏木业", "material": "密度板+钢化玻璃", "color": "黑白色",
     "style": "现代", "price": 1499, "original_price": 2199, "stock": 30, "is_featured": False, "is_new": False,
     "rating": 4.4, "sales_count": 440,
     "description": "2米长电视柜+边柜组合。隐藏式走线设计，多分区收纳遥控器、机顶盒等。钢化玻璃台面美观耐用，环保板材安全健康。",
     "image": "furniture.png"},
    {"name": "北欧实木六斗柜", "category": "柜子", "brand": "源氏木语", "material": "白橡木", "color": "原木色",
     "style": "北欧", "price": 2199, "original_price": 3299, "stock": 20, "is_featured": True, "is_new": False,
     "rating": 4.7, "sales_count": 330,
     "description": "纯实木六斗柜，六大抽屉分类收纳衣物、杂物。圆角打磨安全不伤手，实木滑轨推拉顺滑。尺寸：80cm×45cm×105cm。",
     "image": "furniture.png"},
    {"name": "现代简约L型电脑桌", "category": "书桌", "brand": "网易严选", "material": "密度板+钢架", "color": "黑胡桃色",
     "style": "现代", "price": 899, "original_price": 1399, "stock": 55, "is_featured": False, "is_new": True,
     "rating": 4.5, "sales_count": 680,
     "description": "L型转角设计，充分利用角落空间。1.4米×1.2米宽敞桌面，带主机托架和键盘托盘。钢架结构稳固不摇晃。",
     "image": "furniture.png"},
    {"name": "实木升降学习桌", "category": "书桌", "brand": "护童", "material": "实木+钢材", "color": "蓝色",
     "style": "现代", "price": 1599, "original_price": 2499, "stock": 35, "is_featured": False, "is_new": False,
     "rating": 4.8, "sales_count": 520,
     "description": "手摇升降52-76cm，3-18岁都能用。实木桌面环保无甲醛，可倾斜0-50°满足读写画需求。带隐藏式阅读架和抽屉。",
     "image": "furniture.png"},
    {"name": "现代简约落地灯", "category": "灯具", "brand": "宜家", "material": "金属+布艺", "color": "米白色",
     "style": "现代", "price": 399, "original_price": 599, "stock": 80, "is_featured": False, "is_new": True,
     "rating": 4.3, "sales_count": 950,
     "description": "简约落地灯，布艺灯罩透光柔和。脚踏开关方便控制，放在沙发旁或床头都很实用。高度160cm，适用E27灯泡。",
     "image": "furniture.png"},
    {"name": "北欧分子吊灯", "category": "灯具", "brand": "雷士", "material": "铝材+亚克力", "color": "金色",
     "style": "北欧", "price": 599, "original_price": 899, "stock": 40, "is_featured": True, "is_new": False,
     "rating": 4.6, "sales_count": 420,
     "description": "7头分子灯设计，线条感十足。金色铝材灯体搭配乳白亚克力灯罩，三色变光。适合餐厅、客厅，装饰效果一流。",
     "image": "furniture.png"},
    {"name": "现代简约挂画三件套", "category": "装饰", "brand": "生活家", "material": "油画布+PS框", "color": "多色",
     "style": "现代", "price": 199, "original_price": 399, "stock": 100, "is_featured": False, "is_new": True,
     "rating": 4.2, "sales_count": 1500,
     "description": "北欧绿植主题三联画，30×40cm×3幅。高清微喷工艺色彩鲜艳不褪色，PS环保画框轻便安全。无痕钉无损安装。",
     "image": "furniture.png"},
    {"name": "北欧ins风落地花瓶", "category": "装饰", "brand": "生活家", "material": "陶瓷", "color": "莫兰迪绿",
     "style": "北欧", "price": 129, "original_price": 199, "stock": 120, "is_featured": False, "is_new": True,
     "rating": 4.4, "sales_count": 2100,
     "description": "莫兰迪色调手工陶瓷花瓶，高度40cm。磨砂质感表面，简约大气。适合搭配干花、仿真花装饰客厅玄关。",
     "image": "furniture.png"},
    {"name": "日式实木茶几分体", "category": "柜子", "brand": "源氏木语", "material": "白橡木", "color": "原木色",
     "style": "日式", "price": 1299, "original_price": 1899, "stock": 25, "is_featured": False, "is_new": False,
     "rating": 4.5, "sales_count": 280,
     "description": "一大一小分体式茶几，可组合可分开使用。白橡木实木打造，燕尾榫结构。大茶几110cm×55cm，小茶几55cm×55cm。",
     "image": "furniture.png"},
    {"name": "意式轻奢梳妆台", "category": "书桌", "brand": "顾家家居", "material": "实木+绒布+金属", "color": "脏粉",
     "style": "意式", "price": 1799, "original_price": 2699, "stock": 20, "is_featured": True, "is_new": False,
     "rating": 4.7, "sales_count": 350,
     "description": "意式轻奢风格，脏粉色绒布面板搭配金色金属腿。LED化妆镜三色变光，多格抽屉分类收纳化妆品。尺寸：80cm×45cm×130cm。",
     "image": "furniture.png"},
]

SAMPLE_USERS = [
    {"name": "kroos", "password": "123456", "email": "admin@yaju.com", "phone": "400-888-9999",
     "address": "杭州市西湖区文三路555号"},
    {"name": "test", "password": "123456", "email": "test@example.com", "phone": "13800138000",
     "address": "北京市朝阳区三里屯街道100号"},
    {"name": "demo", "password": "123456", "email": "demo@example.com", "phone": "13900139000",
     "address": "上海市浦东新区陆家嘴金融中心"},
]


def init_database():
    """初始化 MySQL 数据库：创建表 + 插入种子数据"""
    with app.app_context():
        db.create_all()

        # 避免重复插入
        if Furniture.query.count() == 0:
            for item in FURNITURE_DATA:
                furniture = Furniture(**item)
                db.session.add(furniture)
            print(f'已插入 {len(FURNITURE_DATA)} 件家具商品到 MySQL')
        else:
            print(f'家具表已有数据（{Furniture.query.count()} 条），跳过种子插入')

        if User.query.count() == 0:
            for user_data in SAMPLE_USERS:
                user = User(**user_data)
                db.session.add(user)
            print(f'已插入 {len(SAMPLE_USERS)} 个测试用户到 MySQL')
        else:
            print(f'用户表已有数据（{User.query.count()} 条），跳过种子插入')

        db.session.commit()
        print('MySQL 数据库初始化完成！')


if __name__ == '__main__':
    init_database()
