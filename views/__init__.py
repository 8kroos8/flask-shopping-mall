"""
views/__init__.py — 视图包初始化
=================================
功能: 将项目根目录加入 sys.path,确保 views 下模块能正确导入 models 等
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
