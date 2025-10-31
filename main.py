# main.py - Flask Application Entry Point
import os
from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_migrate import Migrate
from datetime import datetime
from functools import wraps

# Import database models from app.py
from app import db, User, Course, Category, Lesson, Enrollment, Quiz, Certificate, Badge, UserBadge, ForumPost, ForumReply, ForumCategory, Review, ActivityLog, Notification
from config import config

# Initialize Flask app
def create_app(config_name='development'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    Migrate(app, db)

    # Register user loader
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Context processor untuk user badges
    @app.context_processor
    def inject_user_stats():
        if current_user.is_authenticated:
            return {
                'user_progress': current_user.get_progress_percentage(),
                'user_learning_time': current_user.get_total_learning_time(),
                'unread_notifications': current_user.notifications.filter_by(is_read=False).count()
            }
        return {}

    # Create database tables
    with app.app_context():
        db.create_all()

    # ============== AUTH ROUTES ==============
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if request.method == 'POST':
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')
            name = request.form.get('name')

            if User.query.filter_by(username=username).first():
                flash('Username sudah terdaftar', 'danger')
                return redirect(url_for('register'))

            if User.query.filter_by(email=email).first():
                flash('Email sudah terdaftar', 'danger')
                return redirect(url_for('register'))

            user = User(username=username, email=email, name=name)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()

            flash('Registrasi berhasil! Silakan login', 'success')
            return redirect(url_for('login'))

        return render_template('auth/register.html')

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')
            remember = request.form.get('remember', False)

            user = User.query.filter_by(username=username).first()

            if user and user.check_password(password):
                login_user(user, remember=remember)
                user.last_login = datetime.utcnow()
                db.session.commit()

                # Log activity
                activity = ActivityLog(
                    user_id=user.id,
                    action='login',
                    ip_address=request.remote_addr
                )
                db.session.add(activity)
                db.session.commit()

                return redirect(url_for('dashboard'))

            flash('Username atau password salah', 'danger')

        return render_template('auth/login.html')

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('Anda telah logout', 'success')
        return redirect(url_for('index'))

    # ============== MAIN ROUTES ==============
    @app.route('/')
    def index():
        featured_courses = Course.query.filter_by(is_published=True).order_by(Course.total_enrollments.desc()).limit(6).all()
        categories = Category.query.all()
        stats = {
            'total_courses': Course.query.count(),
            'total_users': User.query.count(),
            'total_enrollments': Enrollment.query.count()
        }
        return render_template('index.html',
                             featured_courses=featured_courses,
                             categories=categories,
                             stats=stats)

    @app.route('/dashboard')
    @login_required
    def dashboard():
        enrollments = current_user.enrollments.all()
        certificates = current_user.certificates.all()
        badges = current_user.badges.all()
        recent_activity = current_user.activities.order_by(ActivityLog.created_at.desc()).limit(10).all()

        return render_template('dashboard.html',
                             enrollments=enrollments,
                             certificates=certificates,
                             badges=badges,
                             recent_activity=recent_activity)

    @app.route('/courses')
    def courses():
        page = request.args.get('page', 1, type=int)
        category = request.args.get('category', None)
        level = request.args.get('level', None)
        search = request.args.get('search', '')

        query = Course.query.filter_by(is_published=True)

        if category:
            query = query.join(Category).filter(Category.slug == category)

        if level:
            query = query.filter_by(level=level)

        if search:
            query = query.filter(Course.title.ilike(f'%{search}%'))

        courses = query.paginate(page=page, per_page=12)
        categories = Category.query.all()

        return render_template('courses.html',
                             courses=courses,
                             categories=categories,
                             selected_category=category,
                             selected_level=level,
                             search=search)

    @app.route('/course/<slug>')
    def course_detail(slug):
        course = Course.query.filter_by(slug=slug, is_published=True).first_or_404()
        lessons = course.lessons.order_by(Lesson.order).all()
        reviews = course.reviews.filter_by(is_published=True).all()
        is_enrolled = False

        if current_user.is_authenticated:
            enrollment = Enrollment.query.filter_by(
                user_id=current_user.id,
                course_id=course.id
            ).first()
            is_enrolled = enrollment is not None

        return render_template('course_detail.html',
                             course=course,
                             lessons=lessons,
                             reviews=reviews,
                             is_enrolled=is_enrolled)

    @app.route('/course/<int:course_id>/enroll', methods=['POST'])
    @login_required
    def enroll_course(course_id):
        course = Course.query.get_or_404(course_id)

        enrollment = Enrollment.query.filter_by(
            user_id=current_user.id,
            course_id=course_id
        ).first()

        if enrollment:
            flash('Anda sudah terdaftar di kursus ini', 'warning')
        else:
            enrollment = Enrollment(
                user_id=current_user.id,
                course_id=course_id
            )
            db.session.add(enrollment)
            course.total_enrollments += 1
            db.session.commit()

            # Create notification
            notification = Notification(
                user_id=current_user.id,
                title='Enroll Course',
                message=f'Anda berhasil mendaftar di kursus {course.title}',
                type='course',
                link=url_for('course_detail', slug=course.slug)
            )
            db.session.add(notification)
            db.session.commit()

            flash('Anda berhasil mendaftar di kursus ini', 'success')

        return redirect(url_for('course_detail', slug=course.slug))

    @app.route('/course/<int:course_id>/lesson/<int:lesson_id>')
    @login_required
    def lesson(course_id, lesson_id):
        course = Course.query.get_or_404(course_id)
        lesson = Lesson.query.get_or_404(lesson_id)

        # Check enrollment
        enrollment = Enrollment.query.filter_by(
            user_id=current_user.id,
            course_id=course_id
        ).first_or_404()

        # Get or create lesson progress
        lesson_progress = enrollment.lesson_progress.filter_by(lesson_id=lesson_id).first()
        if not lesson_progress:
            from app import LessonProgress
            lesson_progress = LessonProgress(
                enrollment_id=enrollment.id,
                lesson_id=lesson_id
            )
            db.session.add(lesson_progress)
            db.session.commit()

        # Get all lessons
        lessons = course.lessons.order_by(Lesson.order).all()
        lesson_index = next((i for i, l in enumerate(lessons) if l.id == lesson_id), 0)

        return render_template('lesson.html',
                             course=course,
                             lesson=lesson,
                             lesson_progress=lesson_progress,
                             lessons=lessons,
                             current_index=lesson_index)

    @app.route('/api/lesson/<int:lesson_id>/complete', methods=['POST'])
    @login_required
    def mark_lesson_complete(lesson_id):
        from app import LessonProgress

        lesson = Lesson.query.get_or_404(lesson_id)

        # Find enrollment
        enrollment = Enrollment.query.filter_by(
            user_id=current_user.id,
            course_id=lesson.course_id
        ).first_or_404()

        lesson_progress = enrollment.lesson_progress.filter_by(lesson_id=lesson_id).first()

        if lesson_progress:
            lesson_progress.is_completed = True
            lesson_progress.completed_at = datetime.utcnow()

            # Update enrollment progress
            total_lessons = lesson.course.get_total_lessons()
            completed_lessons = enrollment.lesson_progress.filter_by(is_completed=True).count()
            enrollment.progress_percentage = (completed_lessons / total_lessons) * 100

            db.session.commit()

            return jsonify({'success': True, 'progress': enrollment.progress_percentage})

        return jsonify({'success': False}), 400

    @app.route('/profile')
    @login_required
    def profile():
        user_enrollments = current_user.enrollments.all()
        user_certificates = current_user.certificates.all()
        user_badges = current_user.badges.all()
        user_reviews = current_user.reviews.all()

        return render_template('profile.html',
                             enrollments=user_enrollments,
                             certificates=user_certificates,
                             badges=user_badges,
                             reviews=user_reviews)

    @app.route('/forum')
    def forum():
        page = request.args.get('page', 1, type=int)
        category = request.args.get('category', None)

        query = ForumPost.query.order_by(ForumPost.created_at.desc())

        if category:
            query = query.join(ForumCategory).filter(ForumCategory.slug == category)

        posts = query.paginate(page=page, per_page=20)
        categories = ForumCategory.query.all()

        return render_template('forum.html',
                             posts=posts,
                             categories=categories,
                             selected_category=category)

    @app.route('/forum/post/<int:post_id>')
    def forum_post_detail(post_id):
        post = ForumPost.query.get_or_404(post_id)
        post.views += 1
        db.session.commit()

        replies = post.replies.order_by(ForumReply.created_at).all()

        return render_template('forum_post.html', post=post, replies=replies)

    @app.route('/forum/create', methods=['GET', 'POST'])
    @login_required
    def create_forum_post():
        if request.method == 'POST':
            title = request.form.get('title')
            content = request.form.get('content')
            category_id = request.form.get('category_id')

            post = ForumPost(
                user_id=current_user.id,
                title=title,
                content=content,
                category_id=category_id
            )
            db.session.add(post)
            db.session.commit()

            flash('Forum post berhasil dibuat', 'success')
            return redirect(url_for('forum_post_detail', post_id=post.id))

        categories = ForumCategory.query.all()
        return render_template('create_forum_post.html', categories=categories)

    @app.route('/badges')
    def badges():
        all_badges = Badge.query.all()
        user_badge_ids = []

        if current_user.is_authenticated:
            user_badge_ids = [ub.badge_id for ub in current_user.badges.all()]

        return render_template('badges.html',
                             badges=all_badges,
                             user_badge_ids=user_badge_ids)

    @app.route('/leaderboard')
    def leaderboard():
        users = User.query.order_by(User.created_at.desc()).all()

        # Calculate user stats
        user_stats = []
        for user in users:
            stats = {
                'user': user,
                'courses_completed': user.enrollments.filter_by(status='completed').count(),
                'total_learning_time': user.get_total_learning_time(),
                'badges_earned': len(user.badges.all())
            }
            user_stats.append(stats)

        # Sort by badges first, then by learning time
        user_stats.sort(key=lambda x: (x['badges_earned'], x['total_learning_time']), reverse=True)

        return render_template('leaderboard.html', user_stats=user_stats)

    @app.route('/about')
    def about():
        return render_template('about.html')

    @app.route('/contact', methods=['GET', 'POST'])
    def contact():
        if request.method == 'POST':
            # Handle contact form
            flash('Pesan Anda telah dikirim', 'success')
            return redirect(url_for('index'))
        return render_template('contact.html')

    # ============== ERROR HANDLERS ==============
    @app.errorhandler(404)
    def not_found(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template('errors/500.html'), 500

    return app

if __name__ == '__main__':
    app = create_app(os.getenv('FLASK_ENV', 'development'))
    app.run(debug=True, host='0.0.0.0', port=5000)
