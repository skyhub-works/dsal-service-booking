from functools import wraps

from flask import (abort, flash, redirect, render_template, request, session,
                   url_for)
from werkzeug.security import check_password_hash

import models
from admin import bp


def current_admin():
    """当前 session 对应的管理员；未登入/停用/不存在返回 None。"""
    aid = session.get("admin_id")
    if not aid:
        return None
    row = models.get_admin(aid)
    if row is None or row[5] == 0:
        return None
    return row


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_admin() is None:
            return redirect(url_for("admin.login"))
        return view(*args, **kwargs)
    return wrapped


def super_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        row = current_admin()
        if row is None:
            return redirect(url_for("admin.login"))
        if row[3] != "super":
            abort(403)
        return view(*args, **kwargs)
    return wrapped


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        row = models.get_admin_by_username(username)
        if row and row[5] == 1 and check_password_hash(row[2], password):
            session.clear()
            session["admin_id"] = row[0]
            return redirect(url_for("admin.services"))
        # 通用错误文案，避免暴露用户名是否存在/账号状态
        flash("用戶名或密碼錯誤")
    return render_template("admin/login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("admin.login"))