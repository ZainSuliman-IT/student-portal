import os
from functools import wraps
from flask import Flask, render_template, redirect, url_for, session, flash
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, Student, Course, Enrollment

app = Flask(__name__)

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

raw_db_url = (
    os.environ.get('DATABASE_URL')
    or os.environ.get('MYSQL_URL')
    or 'mysql+pymysql://root:@localhost/student_portal'
)
if raw_db_url.startswith('mysql://'):
    raw_db_url = raw_db_url.replace('mysql://', 'mysql+pymysql://', 1)

app.config['SQLALCHEMY_DATABASE_URI'] = raw_db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {'pool_recycle': 280}

db.init_app(app)


class RegisterForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=100)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    submit = SubmitField('Register')


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    form = RegisterForm()
    if form.validate_on_submit():
        existing_student = Student.query.filter_by(email=form.email.data.strip().lower()).first()
        if existing_student:
            flash('This email is already registered.', 'danger')
            return render_template('register.html', form=form)

        hashed_pw = generate_password_hash(form.password.data)
        new_student = Student(
            name=form.name.data.strip(),
            email=form.email.data.strip().lower(),
            password_hash=hashed_pw
        )
        db.session.add(new_student)
        db.session.commit()

        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        student = Student.query.filter_by(email=form.email.data.strip().lower()).first()
        if student and check_password_hash(student.password_hash, form.password.data):
            session['user_id'] = student.id
            session['user_name'] = student.name
            flash('Logged in successfully.', 'success')
            return redirect(url_for('dashboard'))

        flash('Invalid email or password.', 'danger')

    return render_template('login.html', form=form)


@app.route('/dashboard')
@login_required
def dashboard():
    student = db.session.get(Student, session['user_id'])
    if not student:
        session.clear()
        return redirect(url_for('login'))

    enrolled_courses = (
        db.session.query(Course, Enrollment.timestamp)
        .join(Enrollment, Course.id == Enrollment.course_id)
        .filter(Enrollment.student_id == student.id)
        .order_by(Enrollment.timestamp.desc())
        .all()
    )

    return render_template('dashboard.html', student=student, enrolled_courses=enrolled_courses)


@app.route('/courses')
def courses():
    enrolled_ids = []
    if 'user_id' in session:
        enrolled_ids = [
            e.course_id for e in Enrollment.query.filter_by(student_id=session['user_id']).all()
        ]
    return render_template('courses.html', enrolled_ids=enrolled_ids)


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


from api import api_bp
from ajax.enroll import ajax_bp

app.register_blueprint(api_bp)
app.register_blueprint(ajax_bp)


def init_db():
    default_courses = [
        ('Advanced Web Development', 'Build full-stack web apps with Flask, MySQL, AJAX, and Bootstrap.'),
        ('Database Systems', 'Relational database design, SQL queries, indexing, and transactions.'),
        ('Software Engineering', 'Software lifecycle, architecture patterns, testing, and version control.'),
        ('Computer Networks', 'TCP/IP protocols, HTTP/HTTPS, routing, and network security basics.'),
        ('Distributed Systems', 'Architecture of distributed apps, message brokers, replication, and fault tolerance.'),
        ('Mobile Application Development', 'Design and build cross-platform mobile apps with local storage and REST APIs.'),
        ('Machine Learning', 'Supervised and unsupervised learning models, evaluation metrics, and data preprocessing.'),
        ('Cybersecurity Fundamentals', 'Web security, authentication, encryption, common vulnerabilities, and defense practices.'),
        ('Cloud Computing', 'Virtualization, containers, cloud deployment models, and scalable web hosting.'),
    ]
    try:
        with app.app_context():
            db.create_all()
            existing_titles = {c.title for c in Course.query.all()}
            new_courses = [
                Course(title=title, description=desc)
                for title, desc in default_courses
                if title not in existing_titles
            ]
            if new_courses:
                db.session.add_all(new_courses)
                db.session.commit()
    except Exception as e:
        print(f'Database initialization skipped/error: {e}')
init_db()


if __name__ == '__main__':
    app.run(debug=True)