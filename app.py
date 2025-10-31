# models.py - Database Models Lengkap
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# User Model
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), default='student')  # student, instructor, admin
    avatar = db.Column(db.String(200), default='default.png')
    bio = db.Column(db.Text)
    organization = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    enrollments = db.relationship('Enrollment', back_populates='user', lazy='dynamic')
    certificates = db.relationship('Certificate', back_populates='user', lazy='dynamic')
    quiz_attempts = db.relationship('QuizAttempt', back_populates='user', lazy='dynamic')
    forum_posts = db.relationship('ForumPost', back_populates='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_progress_percentage(self):
        total_enrolled = self.enrollments.count()
        if total_enrolled == 0:
            return 0
        completed = self.enrollments.filter_by(status='completed').count()
        return round((completed / total_enrolled) * 100, 2)
    
    def get_total_learning_time(self):
        """Return total learning time in hours"""
        enrollments = self.enrollments.all()
        total_minutes = sum(e.time_spent for e in enrollments if e.time_spent)
        return round(total_minutes / 60, 1)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'avatar': self.avatar,
            'organization': self.organization
        }

# Course Model
class Course(db.Model):
    __tablename__ = 'courses'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=False)
    short_description = db.Column(db.String(500))
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    level = db.Column(db.String(20))  # Pemula, Menengah, Lanjutan
    duration_hours = db.Column(db.Integer)  # Total hours
    thumbnail = db.Column(db.String(200))
    video_intro = db.Column(db.String(500))
    instructor_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    price = db.Column(db.Float, default=0)  # 0 = gratis
    is_published = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Statistics
    total_enrollments = db.Column(db.Integer, default=0)
    average_rating = db.Column(db.Float, default=0)
    total_reviews = db.Column(db.Integer, default=0)
    
    # Relationships
    category = db.relationship('Category', back_populates='courses')
    instructor = db.relationship('User', backref='taught_courses')
    lessons = db.relationship('Lesson', back_populates='course', lazy='dynamic', cascade='all, delete-orphan')
    enrollments = db.relationship('Enrollment', back_populates='course', lazy='dynamic')
    reviews = db.relationship('Review', back_populates='course', lazy='dynamic')
    
    def get_total_lessons(self):
        return self.lessons.count()
    
    def get_completion_rate(self):
        total = self.enrollments.count()
        if total == 0:
            return 0
        completed = self.enrollments.filter_by(status='completed').count()
        return round((completed / total) * 100, 2)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'slug': self.slug,
            'description': self.description,
            'category': self.category.name if self.category else None,
            'level': self.level,
            'duration': self.duration_hours,
            'instructor': self.instructor.name if self.instructor else None,
            'total_lessons': self.get_total_lessons(),
            'enrollments': self.total_enrollments,
            'rating': self.average_rating,
            'price': self.price
        }

# Category Model
class Category(db.Model):
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    slug = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    icon = db.Column(db.String(50))
    color = db.Column(db.String(20))
    
    # Relationships
    courses = db.relationship('Course', back_populates='category', lazy='dynamic')

# Lesson Model
class Lesson(db.Model):
    __tablename__ = 'lessons'
    
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    order = db.Column(db.Integer, default=0)
    content_type = db.Column(db.String(20))  # video, reading, quiz, practice
    content_url = db.Column(db.String(500))  # Video URL, PDF URL, etc
    duration_minutes = db.Column(db.Integer)
    is_preview = db.Column(db.Boolean, default=False)  # Free preview
    
    # Video specific
    video_id = db.Column(db.String(100))
    video_platform = db.Column(db.String(20))  # youtube, vimeo, custom
    
    # Reading specific
    content_text = db.Column(db.Text)
    
    # Quiz specific
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    course = db.relationship('Course', back_populates='lessons')
    quiz = db.relationship('Quiz', backref='lesson', uselist=False)
    progress_records = db.relationship('LessonProgress', back_populates='lesson', lazy='dynamic')

# Enrollment Model
class Enrollment(db.Model):
    __tablename__ = 'enrollments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='active')  # active, completed, dropped
    progress_percentage = db.Column(db.Float, default=0)
    last_accessed = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    time_spent = db.Column(db.Integer, default=0)  # in minutes
    
    # Relationships
    user = db.relationship('User', back_populates='enrollments')
    course = db.relationship('Course', back_populates='enrollments')
    lesson_progress = db.relationship('LessonProgress', back_populates='enrollment', lazy='dynamic')

# Lesson Progress Model
class LessonProgress(db.Model):
    __tablename__ = 'lesson_progress'
    
    id = db.Column(db.Integer, primary_key=True)
    enrollment_id = db.Column(db.Integer, db.ForeignKey('enrollments.id'), nullable=False)
    lesson_id = db.Column(db.Integer, db.ForeignKey('lessons.id'), nullable=False)
    is_completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime)
    time_spent = db.Column(db.Integer, default=0)  # in minutes
    last_position = db.Column(db.Integer, default=0)  # for video progress
    
    # Relationships
    enrollment = db.relationship('Enrollment', back_populates='lesson_progress')
    lesson = db.relationship('Lesson', back_populates='progress_records')

# Quiz Model
class Quiz(db.Model):
    __tablename__ = 'quizzes'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    passing_score = db.Column(db.Integer, default=70)
    time_limit = db.Column(db.Integer)  # in minutes, null = no limit
    max_attempts = db.Column(db.Integer, default=3)
    shuffle_questions = db.Column(db.Boolean, default=True)
    show_answers = db.Column(db.Boolean, default=True)
    
    # Relationships
    questions = db.relationship('QuizQuestion', back_populates='quiz', lazy='dynamic', cascade='all, delete-orphan')
    attempts = db.relationship('QuizAttempt', back_populates='quiz', lazy='dynamic')

# Quiz Question Model
class QuizQuestion(db.Model):
    __tablename__ = 'quiz_questions'
    
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(20))  # multiple_choice, true_false, essay
    order = db.Column(db.Integer, default=0)
    points = db.Column(db.Integer, default=1)
    explanation = db.Column(db.Text)
    
    # Relationships
    quiz = db.relationship('Quiz', back_populates='questions')
    options = db.relationship('QuestionOption', back_populates='question', lazy='dynamic', cascade='all, delete-orphan')

# Question Option Model
class QuestionOption(db.Model):
    __tablename__ = 'question_options'
    
    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('quiz_questions.id'), nullable=False)
    option_text = db.Column(db.String(500), nullable=False)
    is_correct = db.Column(db.Boolean, default=False)
    order = db.Column(db.Integer, default=0)
    
    # Relationships
    question = db.relationship('QuizQuestion', back_populates='options')

# Quiz Attempt Model
class QuizAttempt(db.Model):
    __tablename__ = 'quiz_attempts'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)
    attempt_number = db.Column(db.Integer, default=1)
    score = db.Column(db.Float)
    total_questions = db.Column(db.Integer)
    correct_answers = db.Column(db.Integer)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    time_taken = db.Column(db.Integer)  # in seconds
    passed = db.Column(db.Boolean, default=False)
    
    # Relationships
    user = db.relationship('User', back_populates='quiz_attempts')
    quiz = db.relationship('Quiz', back_populates='attempts')
    answers = db.relationship('QuizAnswer', back_populates='attempt', lazy='dynamic', cascade='all, delete-orphan')

# Quiz Answer Model
class QuizAnswer(db.Model):
    __tablename__ = 'quiz_answers'
    
    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey('quiz_attempts.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('quiz_questions.id'), nullable=False)
    selected_option_id = db.Column(db.Integer, db.ForeignKey('question_options.id'))
    answer_text = db.Column(db.Text)  # for essay questions
    is_correct = db.Column(db.Boolean)
    points_earned = db.Column(db.Integer, default=0)
    
    # Relationships
    attempt = db.relationship('QuizAttempt', back_populates='answers')

# Certificate Model
class Certificate(db.Model):
    __tablename__ = 'certificates'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    certificate_code = db.Column(db.String(50), unique=True, nullable=False)
    issued_at = db.Column(db.DateTime, default=datetime.utcnow)
    pdf_path = db.Column(db.String(500))
    verification_url = db.Column(db.String(500))
    
    # Relationships
    user = db.relationship('User', back_populates='certificates')
    course = db.relationship('Course', backref='certificates')

# Review Model
class Review(db.Model):
    __tablename__ = 'reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_published = db.Column(db.Boolean, default=True)
    
    # Relationships
    user = db.relationship('User', backref='reviews')
    course = db.relationship('Course', back_populates='reviews')

# Learning Path Model
class LearningPath(db.Model):
    __tablename__ = 'learning_paths'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    description = db.Column(db.Text)
    level = db.Column(db.String(20))
    thumbnail = db.Column(db.String(200))
    is_published = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    path_courses = db.relationship('PathCourse', back_populates='path', lazy='dynamic', cascade='all, delete-orphan')

# Path Course (Many-to-Many)
class PathCourse(db.Model):
    __tablename__ = 'path_courses'
    
    id = db.Column(db.Integer, primary_key=True)
    path_id = db.Column(db.Integer, db.ForeignKey('learning_paths.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    order = db.Column(db.Integer, default=0)
    
    # Relationships
    path = db.relationship('LearningPath', back_populates='path_courses')
    course = db.relationship('Course', backref='path_memberships')

# Forum Category Model
class ForumCategory(db.Model):
    __tablename__ = 'forum_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    icon = db.Column(db.String(50))
    
    # Relationships
    posts = db.relationship('ForumPost', back_populates='category', lazy='dynamic')

# Forum Post Model
class ForumPost(db.Model):
    __tablename__ = 'forum_posts'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('forum_categories.id'))
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'))
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_pinned = db.Column(db.Boolean, default=False)
    is_locked = db.Column(db.Boolean, default=False)
    views = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', back_populates='forum_posts')
    category = db.relationship('ForumCategory', back_populates='posts')
    course = db.relationship('Course', backref='forum_posts')
    replies = db.relationship('ForumReply', back_populates='post', lazy='dynamic', cascade='all, delete-orphan')

# Forum Reply Model
class ForumReply(db.Model):
    __tablename__ = 'forum_replies'
    
    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey('forum_posts.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_solution = db.Column(db.Boolean, default=False)
    
    # Relationships
    post = db.relationship('ForumPost', back_populates='replies')
    user = db.relationship('User', backref='forum_replies')

# Badge Model
class Badge(db.Model):
    __tablename__ = 'badges'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    icon = db.Column(db.String(50))
    requirement_type = db.Column(db.String(50))  # courses_completed, points, streak
    requirement_value = db.Column(db.Integer)
    
    # Relationships
    user_badges = db.relationship('UserBadge', back_populates='badge', lazy='dynamic')

# User Badge (Achievement)
class UserBadge(db.Model):
    __tablename__ = 'user_badges'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    badge_id = db.Column(db.Integer, db.ForeignKey('badges.id'), nullable=False)
    earned_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='badges')
    badge = db.relationship('Badge', back_populates='user_badges')

# Notification Model
class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text)
    type = db.Column(db.String(50))  # course, certificate, badge, forum
    link = db.Column(db.String(500))
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='notifications')

# Activity Log Model
class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(100), nullable=False)
    entity_type = db.Column(db.String(50))  # course, quiz, lesson
    entity_id = db.Column(db.Integer)
    description = db.Column(db.Text)
    ip_address = db.Column(db.String(50))
    user_agent = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='activities')