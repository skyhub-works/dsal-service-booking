from flask import abort, flash, redirect, render_template, request, url_for

import models
from admin import bp
from admin.auth import current_admin, login_required, super_required

# 状态中文映射（列表展示用）
STATUS_LABELS = {"draft": "草稿", "published": "已發布", "ended": "已結束", "cancelled": "已取消"}

# 表单可写栏位与必填栏（design.md 實現級細節 9）
FORM_FIELDS = ("title", "school", "date", "category", "location", "desc", "image",
               "organizer", "contact", "capacity", "fee", "deadline", "tags",
               "agenda", "longdesc")
REQUIRED_FIELDS = ("title", "school", "date", "category", "location")


@bp.context_processor
def inject_current_admin():
    # 角色感知导航：模板按当前管理员渲染
    return {"current_admin": current_admin()}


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


def _form_data():
    data = {k: request.form.get(k, "").strip() for k in FORM_FIELDS}
    # capacity 归一化为整数，避免空值以 TEXT 入库导致前台进度计算崩溃
    try:
        data["capacity"] = max(0, int(data["capacity"] or 0))
    except ValueError:
        data["capacity"] = 0
    return data


@bp.route("/services/new", methods=["GET", "POST"])
@login_required
def service_new():
    admin_row = current_admin()
    is_super = admin_row[3] == "super"
    if request.method == "POST":
        data = _form_data()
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
        data = _form_data()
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


def _get_owned_activity(aid):
    """取目标行并做归属检查：normal 越权 403，不存在 404。"""
    admin_row = current_admin()
    row = models.get_activity_admin(aid)
    if row is None:
        abort(404)
    if admin_row[3] != "super" and row[1] != admin_row[4]:
        abort(403)
    return row


@bp.route("/services/<int:aid>/publish", methods=["POST"])
@login_required
def service_publish(aid):
    row = _get_owned_activity(aid)
    if row[7] != "draft":
        flash("僅草稿狀態可發布")
    else:
        models.set_activity_status(aid, "published")
    return redirect(url_for("admin.services"))


@bp.route("/services/<int:aid>/unpublish", methods=["POST"])
@login_required
def service_unpublish(aid):
    row = _get_owned_activity(aid)
    if row[7] != "published":
        flash("僅已發布狀態可取消發布")
    else:
        models.set_activity_status(aid, "draft")
    return redirect(url_for("admin.services"))


@bp.route("/services/<int:aid>/status", methods=["POST"])
@login_required
def service_status(aid):
    _get_owned_activity(aid)
    try:
        models.set_activity_status(aid, request.form.get("status", ""))
    except ValueError as e:
        flash(str(e))
    return redirect(url_for("admin.services"))


@bp.route("/services/<int:aid>/delete", methods=["POST"])
@login_required
def service_delete(aid):
    _get_owned_activity(aid)
    models.delete_activity(aid)
    return redirect(url_for("admin.services"))


@bp.route("/accounts")
@super_required
def accounts():
    return render_template("admin/accounts.html", admins=models.list_admins())


@bp.route("/accounts/new", methods=["GET", "POST"])
@super_required
def account_new():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        school = request.form.get("school", "")
        if not username or not password or school not in models.SCHOOLS:
            flash("請填寫用戶名、密碼並選擇機構")
        else:
            try:
                # 新建角色固定 normal；super 僅種子賬號
                models.create_admin(username, password, "normal", school)
                return redirect(url_for("admin.accounts"))
            except ValueError as e:
                flash(str(e))
    return render_template("admin/account_form.html", schools=models.SCHOOLS,
                           account=None, action=url_for("admin.account_new"))


@bp.route("/accounts/<int:aid>/edit", methods=["GET", "POST"])
@super_required
def account_edit(aid):
    account = models.get_admin(aid)
    if account is None:
        abort(404)
    if request.method == "POST":
        # super 賬號不绑機構；school 未提交時 update_admin 不更新該欄
        school = request.form.get("school") or None
        is_active = 1 if request.form.get("is_active") == "1" else 0
        # 唯一 super 不可停用（含自我停用），避免後台永久鎖死
        if account[3] == "super" and is_active == 0:
            flash("不可停用超級管理員賬號")
            return redirect(url_for("admin.accounts"))
        models.update_admin(aid, school=school, is_active=is_active)
        return redirect(url_for("admin.accounts"))
    return render_template("admin/account_form.html", schools=models.SCHOOLS,
                           account=account, action=url_for("admin.account_edit", aid=aid))