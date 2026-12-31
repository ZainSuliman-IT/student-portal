from flask import Blueprint, jsonify
from models import Course

api_bp = Blueprint('api', __name__)


@api_bp.route('/api/courses', methods=['GET'])
def api_courses():
    courses = Course.query.all()
    return jsonify([c.to_dict() for c in courses])