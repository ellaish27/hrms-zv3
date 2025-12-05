from flask import Blueprint

 discipline_bp = Blueprint('discipline', __name__)

@discipline_bp.route('/')
def index():
    return "discipline management page"
