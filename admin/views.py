from admin import bp
from admin.auth import login_required


@bp.route("/")
@login_required
def services():
    return "admin placeholder"