from flask import render_template

import models
from admin import bp
from admin.auth import current_admin, login_required

# 状态中文映射（列表展示用）
STATUS_LABELS = {"draft": "草稿", "published": "已發布", "ended": "已結束", "cancelled": "已取消"}


@bp.route("/")
@login_required
def services():
    row = current_admin()
    # super 见全部；normal 仅本机构
    school = None if row[3] == "super" else row[4]
    rows = models.list_activities_admin(school=school)
    return render_template("admin/services.html", rows=rows, status_labels=STATUS_LABELS)