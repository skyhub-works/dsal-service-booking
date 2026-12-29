from functools import wraps

from flask import redirect, session

import models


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
            return redirect("/admin/login")
        return view(*args, **kwargs)
    return wrapped