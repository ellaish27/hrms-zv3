from flask import Blueprint

 notifications_bp = Blueprint('notifications', __name__)

@notifications_bp.route('/')
def index():
    return "notifications management page"
