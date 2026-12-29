from flask import abort, flash, redirect, render_template, request, url_for

import models
from admin import bp
from admin.auth import current_admin, login_required

# 状态中文映射（列表展示用）
STATUS_LABELS = {"draft": "草稿", "published": "已發布", "ended": "已結束", "cancelled": "已取消"}

# 表单可写栏位与必填栏（design.md 實現級細節 9）
FORM_FIELDS = ("title", "school", "date", "category", "location", "desc", "image",
               "organizer", "contact", "capacity", "fee", "deadline", "tags",
               "agenda", "longdesc")
REQUIRED_FIELDS = ("title", "school", "date", "category", "location")


@bp.route("/")
@login_required
def services():
    row = current_admin()
    # super 见全部；normal 仅本机构
    school = None if row[3] == "super" else row[4]
    rows = models.list_activities_admin(school=school)
    return render_template("admin/services.html", rows=rows, status_labels=STATUS_LABELS)


def _render_form(data, action, is_super):
    return render_template("admin/service_form.html", data=data, action=action,
                           schools=models.SCHOOLS, categories=models.CATEGORIES,
                           is_super=is_super)


@bp.route("/services/new", methods=["GET", "POST"])
@login_required
def service_new():
    admin_row = current_admin()
    is_super = admin_row[3] == "super"
    if request.method == "POST":
        data = {k: request.form.get(k, "").strip() for k in FORM_FIELDS}
        # normal 伪造他機構提交 → 403
        if not is_super and data["school"] != admin_row[4]:
            abort(403)
        if not all(data[k] for k in REQUIRED_FIELDS):
            flash("請填寫所有必填欄位")
        else:
            models.create_activity(data)
            return redirect(url_for("admin.services"))
    else:
        data = {k: "" for k in FORM_FIELDS}
        if not is_super:
            data["school"] = admin_row[4]
    return _render_form(data, url_for("admin.service_new"), is_super)


@bp.route("/services/<int:aid>/edit", methods=["GET", "POST"])
@login_required
def service_edit(aid):
    admin_row = current_admin()
    is_super = admin_row[3] == "super"
    row = models.get_activity_admin(aid)
    if row is None:
        abort(404)
    # normal 僅能編輯本机构服務
    if not is_super and row[1] != admin_row[4]:
        abort(403)
    if request.method == "POST":
        data = {k: request.form.get(k, "").strip() for k in FORM_FIELDS}
        if not is_super and data["school"] != admin_row[4]:
            abort(403)
        if not all(data[k] for k in REQUIRED_FIELDS):
            flash("請填寫所有必填欄位")
        else:
            models.update_activity(aid, data)
            return redirect(url_for("admin.services"))
    else:
        data = dict(zip(models.COLS.split(","), row[1:18]))
        data = {k: ("" if data.get(k) is None else data.get(k)) for k in FORM_FIELDS}
    return _render_form(data, url_for("admin.service_edit", aid=aid), is_super)