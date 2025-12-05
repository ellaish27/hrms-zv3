from flask import Blueprint

 analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/')
def index():
    return "analytics management page"
