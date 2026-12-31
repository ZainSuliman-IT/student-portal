from flask import Blueprint, request, jsonify, session
from models import db, Course, Enrollment

ajax_bp = Blueprint('ajax', __name__)


@ajax_bp.route('/ajax/enroll', methods=['POST'])
def ajax_enroll():
    if 'user_id' not in session:
        return jsonify({
            'success': False,
            'message': 'Please log in first to enroll in a course.'
        }), 401

    data = request.get_json(silent=True) or request.form
    course_id = data.get('course_id')

    if not course_id:
        return jsonify({
            'success': False,
            'message': 'Course ID is required.'
        }), 400

    course = db.session.get(Course, int(course_id))
    if not course:
        return jsonify({
            'success': False,
            'message': 'Course not found.'
        }), 404

    existing = Enrollment.query.filter_by(
        student_id=session['user_id'],
        course_id=course.id
    ).first()

    if existing:
        return jsonify({
            'success': False,
            'message': f'You are already enrolled in "{course.title}".'
        }), 409

    enrollment = Enrollment(student_id=session['user_id'], course_id=course.id)
    db.session.add(enrollment)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'Successfully enrolled in "{course.title}"!'
    }), 200