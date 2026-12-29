from flask import Blueprint

# 后台管理端 blueprint：与前台路由/模板完全分离
bp = Blueprint("admin", __name__, url_prefix="/admin", template_folder="templates")

from admin import views  # noqa: E402,F401  注册路由