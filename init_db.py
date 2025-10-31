# init_db.py - Initialize Database with Sample Data
from app import app
from models import *
from datetime import datetime, timedelta
import random

def init_database():
    """Initialize database with sample data"""
    with app.app_context():
        # Drop all tables and recreate
        print("🗑️  Dropping existing tables...")
        db.drop_all()
        
        print("📊 Creating tables...")
        db.create_all()
        
        # 1. Create Categories
        print("📁 Creating categories...")
        categories = [
            Category(name='Fundamental', slug='fundamental', 
                    description='Dasar-dasar statistik dan metodologi', 
                    icon='📊', color='#667eea'),
            Category(name='Interpretasi Data', slug='interpretasi-data',
                    description='Membaca dan memahami data statistik',
                    icon='📈', color='#764ba2'),
            Category(name='Metodologi', slug='metodologi',
                    description='Metodologi penelitian dan survei',
                    icon='🔬', color='#f093fb'),
            Category(name='Tools & Software', slug='tools-software',
                    description='Software dan tools analisis data',
                    icon='💻', color='#4facfe'),
            Category(name='Visualisasi', slug='visualisasi',
                    description='Teknik visualisasi data',
                    icon='📊', color='#43e97b'),
            Category(name='Best Practices', slug='best-practices',
                    description='Praktik terbaik dalam statistik',
                    icon='✨', color='#fa709a')
        ]
        for cat in categories:
            db.session.add(cat)
        db.session.commit()
        print(f"   ✓ Created {len(categories)} categories")
        
        # 2. Create Users
        print("👥 Creating users...")
        admin = User(
            username='admin',
            email='admin@bps.go.id',
            name='Administrator BPS',
            role='admin',
            organization='BPS Pusat',
            bio='Administrator platform Akademi Data BPS'
        )
        admin.set_password('admin123')
        
        instructor1 = User(
            username='dr.ahmad',
            email='ahmad@bps.go.id',
            name='Dr. Ahmad Statistika',
            role='instructor',
            organization='BPS Pusat',
            bio='Ahli Statistik dengan 15 tahun pengalaman'
        )
        instructor1.set_password('instructor123')
        
        instructor2 = User(
            username='prof.siti',
            email='siti@bps.go.id',
            name='Prof. Siti Rahayu',
            role='instructor',
            organization='BPS Pusat',
            bio='Profesor Statistik & Metodologi Penelitian'
        )
        instructor2.set_password('instructor123')
        
        student1 = User(
            username='student',
            email='student@example.com',
            name='John Doe',
            role='student',
            organization='Universitas Indonesia',
            bio='Mahasiswa S2 Statistika'
        )
        student1.set_password('student123')
        
        student2 = User(
            username='jane',
            email='jane@example.com',
            name='Jane Smith',
            role='student',
            organization='Pemda DKI Jakarta',
            bio='Analis Data Pemerintah'
        )
        student2.set_password('student123')
        
        users = [admin, instructor1, instructor2, student1, student2]
        for user in users:
            user.last_login = datetime.utcnow()
            db.session.add(user)
        
        # Add more students
        for i in range(10):
            student = User(
                username=f'student{i+3}',
                email=f'student{i+3}@example.com',
                name=f'Student {i+3}',
                role='student',
                organization=random.choice(['Universitas Gadjah Mada', 'ITB', 'ITS', 'UNAIR', 'UI']),
                bio=f'Peserta kursus statistik'
            )
            student.set_password('student123')
            db.session.add(student)
        
        db.session.commit()
        print(f"   ✓ Created {len(users) + 10} users")
        
        # 3. Create Courses
        print("📚 Creating courses...")
        courses_data = [
            {
                'title': 'Dasar-Dasar Statistik untuk Pemula',
                'slug': 'dasar-statistik-pemula',
                'description': 'Kursus komprehensif untuk memahami konsep dasar statistik, mulai dari pengertian data, jenis-jenis data, populasi dan sampel, hingga metode pengumpulan data. Cocok untuk pemula yang baru memulai perjalanan di dunia statistik.',
                'short_description': 'Pelajari konsep dasar statistik dari nol',
                'category_id': 1,
                'level': 'Pemula',
                'duration_hours': 4,
                'instructor_id': 2,
                'price': 0,
                'is_published': True,
                'thumbnail': '📊'
            },
            {
                'title': 'Membaca dan Memahami Data BPS',
                'slug': 'membaca-data-bps',
                'description': 'Panduan lengkap untuk membaca dan menginterpretasikan publikasi BPS dengan benar. Anda akan belajar memahami metadata, indikator ekonomi, dan cara mengutip data BPS sesuai standar.',
                'short_description': 'Panduan lengkap membaca publikasi BPS',
                'category_id': 2,
                'level': 'Menengah',
                'duration_hours': 6,
                'instructor_id': 3,
                'price': 0,
                'is_published': True,
                'thumbnail': '📈'
            },
            {
                'title': 'Metodologi Sensus Penduduk',
                'slug': 'metodologi-sensus',
                'description': 'Memahami secara mendalam metodologi pelaksanaan Sensus Penduduk Indonesia, teknik sampling yang digunakan, quality assurance data, dan interpretasi hasil sensus.',
                'short_description': 'Metodologi lengkap sensus penduduk',
                'category_id': 3,
                'level': 'Lanjutan',
                'duration_hours': 8,
                'instructor_id': 2,
                'price': 0,
                'is_published': True,
                'thumbnail': '👥'
            },
            {
                'title': 'Cara Mengutip Data BPS dengan Benar',
                'slug': 'mengutip-data-bps',
                'description': 'Kursus praktis tentang cara mengutip dan merujuk data BPS dalam penelitian, artikel, dan publikasi ilmiah. Belajar format sitasi yang benar dan menghindari kesalahan umum dalam pengutipan data statistik.',
                'short_description': 'Panduan lengkap sitasi data BPS',
                'category_id': 6,
                'level': 'Pemula',
                'duration_hours': 2,
                'instructor_id': 3,
                'price': 0,
                'is_published': True,
                'thumbnail': '📝'
            },
            {
                'title': 'Analisis Data dengan Microsoft Excel',
                'slug': 'analisis-data-excel',
                'description': 'Kuasai Microsoft Excel untuk analisis data statistik dari level basic hingga advanced. Termasuk fungsi statistik, pivot table, charts, dan macro untuk otomasi.',
                'short_description': 'Master Excel untuk analisis statistik',
                'category_id': 4,
                'level': 'Menengah',
                'duration_hours': 10,
                'instructor_id': 2,
                'price': 0,
                'is_published': True,
                'thumbnail': '💻'
            },
            {
                'title': 'Visualisasi Data untuk Media',
                'slug': 'visualisasi-data-media',
                'description': 'Belajar membuat visualisasi data yang menarik dan informatif untuk publikasi media massa. Menggunakan berbagai tools dan best practices dalam data storytelling.',
                'short_description': 'Membuat visualisasi data yang menarik',
                'category_id': 5,
                'level': 'Menengah',
                'duration_hours': 5,
                'instructor_id': 3,
                'price': 0,
                'is_published': True,
                'thumbnail': '📊'
            },
            {
                'title': 'Python untuk Analisis Statistik',
                'slug': 'python-statistik',
                'description': 'Pelajari Python dan library-nya (Pandas, NumPy, Matplotlib) untuk analisis data statistik modern. Dari basic hingga machine learning.',
                'short_description': 'Python untuk data science',
                'category_id': 4,
                'level': 'Lanjutan',
                'duration_hours': 15,
                'instructor_id': 2,
                'price': 0,
                'is_published': True,
                'thumbnail': '🐍'
            },
            {
                'title': 'Statistik Inferensial Praktis',
                'slug': 'statistik-inferensial',
                'description': 'Memahami dan menerapkan statistik inferensial untuk pengambilan keputusan berbasis data. Termasuk hypothesis testing, confidence interval, dan regression.',
                'short_description': 'Statistik inferensial untuk praktisi',
                'category_id': 1,
                'level': 'Lanjutan',
                'duration_hours': 12,
                'instructor_id': 3,
                'price': 0,
                'is_published': True,
                'thumbnail': '📐'
            }
        ]
        
        courses = []
        for data in courses_data:
            course = Course(**data)
            courses.append(course)
            db.session.add(course)
        
        db.session.commit()
        print(f"   ✓ Created {len(courses)} courses")
        
        # 4. Create Lessons for each course
        print("📖 Creating lessons...")
        lessons_count = 0
        
        for course in courses:
            # Create 8-15 lessons per course
            num_lessons = random.randint(8, 15)
            
            for i in range(num_lessons):
                lesson_types = ['video', 'reading', 'quiz', 'practice']
                lesson_type = random.choice(lesson_types) if i < num_lessons - 1 else 'quiz'
                
                lesson = Lesson(
                    course_id=course.id,
                    title=f'Materi {i+1}: {course.title[:30]}...',
                    description=f'Deskripsi lengkap untuk materi pembelajaran ke-{i+1}',
                    order=i+1,
                    content_type=lesson_type,
                    duration_minutes=random.randint(15, 60),
                    is_preview=(i < 2)  # 2 lessons pertama preview
                )
                
                if lesson_type == 'video':
                    lesson.video_platform = 'youtube'
                    lesson.video_id = f'dQw4w9WgXcQ'  # Sample YouTube ID
                
                db.session.add(lesson)
                lessons_count += 1
        
        db.session.commit()
        print(f"   ✓ Created {lessons_count} lessons")
        
        # 5. Create Quizzes
        print("❓ Creating quizzes...")
        quizzes_count = 0
        questions_count = 0
        
        for course in courses:
            # Create 2-3 quizzes per course
            for q in range(random.randint(2, 3)):
                quiz = Quiz(
                    title=f'Quiz {q+1}: {course.title[:40]}',
                    description=f'Uji pemahaman Anda tentang materi yang telah dipelajari',
                    passing_score=70,
                    time_limit=30,
                    max_attempts=3,
                    shuffle_questions=True,
                    show_answers=True
                )
                db.session.add(quiz)
                db.session.flush()
                quizzes_count += 1
                
                # Create 10 questions per quiz
                for i in range(10):
                    question = QuizQuestion(
                        quiz_id=quiz.id,
                        question_text=f'Pertanyaan {i+1}: Apa yang dimaksud dengan...?',
                        question_type='multiple_choice',
                        order=i+1,
                        points=10,
                        explanation='Penjelasan lengkap tentang jawaban yang benar'
                    )
                    db.session.add(question)
                    db.session.flush()
                    questions_count += 1
                    
                    # Create 4 options per question
                    options = [
                        ('Pilihan A - Jawaban yang salah', False),
                        ('Pilihan B - Jawaban yang benar', True),
                        ('Pilihan C - Jawaban yang salah', False),
                        ('Pilihan D - Jawaban yang salah', False)
                    ]
                    
                    for idx, (text, is_correct) in enumerate(options):
                        option = QuestionOption(
                            question_id=question.id,
                            option_text=text,
                            is_correct=is_correct,
                            order=idx+1
                        )
                        db.session.add(option)
        
        db.session.commit()
        print(f"   ✓ Created {quizzes_count} quizzes with {questions_count} questions")
        
        # 6. Create Enrollments
        print("📝 Creating enrollments...")
        students = User.query.filter_by(role='student').all()
        enrollments_count = 0
        
        for student in students:
            # Enroll in 2-4 random courses
            enrolled_courses = random.sample(courses, random.randint(2, 4))
            
            for course in enrolled_courses:
                status = random.choice(['active', 'active', 'completed'])
                progress = random.randint(0, 100) if status == 'active' else 100
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=course.id,
                    enrolled_at=datetime.utcnow() - timedelta(days=random.randint(1, 60)),
                    status=status,
                    progress_percentage=progress,
                    last_accessed=datetime.utcnow() - timedelta(hours=random.randint(1, 72)),
                    completed_at=datetime.utcnow() if status == 'completed' else None,
                    time_spent=random.randint(60, 600)  # minutes
                )
                db.session.add(enrollment)
                enrollments_count += 1
                
                # Update course enrollment count
                course.total_enrollments += 1
        
        db.session.commit()
        print(f"   ✓ Created {enrollments_count} enrollments")
        
        # 7. Create Reviews
        print("⭐ Creating reviews...")
        reviews_count = 0
        
        completed_enrollments = Enrollment.query.filter_by(status='completed').all()
        for enrollment in completed_enrollments[:20]:  # Sample 20 reviews
            rating = random.choice([4, 4, 5, 5, 5, 3, 4])  # Weighted towards higher ratings
            comments = [
                'Kursus yang sangat bagus dan mudah dipahami!',
                'Materi lengkap dan instruktur sangat jelas menjelaskan.',
                'Sangat membantu untuk pemula seperti saya.',
                'Konten berkualitas tinggi, recommended!',
                'Belajar jadi lebih mudah dengan kursus ini.',
                'Materinya cukup menantang tapi sangat bermanfaat.'
            ]
            
            review = Review(
                user_id=enrollment.user_id,
                course_id=enrollment.course_id,
                rating=rating,
                comment=random.choice(comments),
                created_at=enrollment.completed_at
            )
            db.session.add(review)
            reviews_count += 1
            
            # Update course rating
            course = Course.query.get(enrollment.course_id)
            course.total_reviews += 1
            total = course.average_rating * (course.total_reviews - 1) + rating
            course.average_rating = round(total / course.total_reviews, 1)
        
        db.session.commit()
        print(f"   ✓ Created {reviews_count} reviews")
        
        # 8. Create Learning Paths
        print("🎯 Creating learning paths...")
        paths = [
            {
                'title': 'Jalur Pemula - Pengenalan Statistik',
                'slug': 'jalur-pemula',
                'description': 'Jalur pembelajaran untuk pemula yang baru memulai belajar statistik',
                'level': 'Pemula',
                'course_ids': [1, 4, 2]  # IDs courses yang sesuai
            },
            {
                'title': 'Jalur Peneliti - Metodologi & Analisis',
                'slug': 'jalur-peneliti',
                'description': 'Jalur untuk peneliti yang ingin mendalami metodologi dan analisis',
                'level': 'Menengah-Lanjutan',
                'course_ids': [2, 3, 5, 8]
            },
            {
                'title': 'Jalur Media - Interpretasi & Visualisasi',
                'slug': 'jalur-media',
                'description': 'Jalur untuk jurnalis dan content creator',
                'level': 'Pemula-Menengah',
                'course_ids': [2, 4, 6]
            },
            {
                'title': 'Jalur Data Scientist',
                'slug': 'jalur-data-scientist',
                'description': 'Jalur lengkap untuk menjadi data scientist',
                'level': 'Lanjutan',
                'course_ids': [1, 5, 7, 8]
            }
        ]
        
        for path_data in paths:
            course_ids = path_data.pop('course_ids')
            path = LearningPath(**path_data)
            db.session.add(path)
            db.session.flush()
            
            for idx, course_id in enumerate(course_ids):
                path_course = PathCourse(
                    path_id=path.id,
                    course_id=course_id,
                    order=idx+1
                )
                db.session.add(path_course)
        
        db.session.commit()
        print(f"   ✓ Created {len(paths)} learning paths")
        
        # 9. Create Badges
        print("🏆 Creating badges...")
        badges_data = [
            {'name': 'First Step', 'description': 'Menyelesaikan kursus pertama', 
             'icon': '🎯', 'requirement_type': 'courses_completed', 'requirement_value': 1},
            {'name': 'Dedicated Learner', 'description': 'Menyelesaikan 5 kursus',
             'icon': '📚', 'requirement_type': 'courses_completed', 'requirement_value': 5},
            {'name': 'Quiz Master', 'description': 'Lulus semua quiz dengan nilai sempurna',
             'icon': '⭐', 'requirement_type': 'quiz_perfect', 'requirement_value': 100},
            {'name': 'Speed Learner', 'description': 'Menyelesaikan kursus dalam 1 hari',
             'icon': '⚡', 'requirement_type': 'speed', 'requirement_value': 1},
            {'name': 'Helpful', 'description': 'Membantu 10 peserta di forum',
             'icon': '🤝', 'requirement_type': 'forum_help', 'requirement_value': 10},
            {'name': 'Expert', 'description': 'Menyelesaikan semua kursus lanjutan',
             'icon': '🎓', 'requirement_type': 'level_advanced', 'requirement_value': 100}
        ]
        
        badges = []
        for data in badges_data:
            badge = Badge(**data)
            badges.append(badge)
            db.session.add(badge)
        
        db.session.commit()
        print(f"   ✓ Created {len(badges)} badges")
        
        # 10. Award some badges to users
        print("🎖️  Awarding badges...")
        awarded_count = 0
        for student in students[:5]:
            # Award first step badge
            user_badge = UserBadge(
                user_id=student.id,
                badge_id=badges[0].id,
                earned_at=datetime.utcnow() - timedelta(days=random.randint(1, 30))
            )
            db.session.add(user_badge)
            awarded_count += 1
        
        db.session.commit()
        print(f"   ✓ Awarded {awarded_count} badges")
        
        # 11. Create Certificates
        print("📜 Creating certificates...")
        certificates_count = 0
        
        for enrollment in Enrollment.query.filter_by(status='completed').all()[:15]:
            cert_code = f"BPS-{datetime.now().year}-{enrollment.course_id:03d}-{enrollment.user_id:04d}"
            certificate = Certificate(
                user_id=enrollment.user_id,
                course_id=enrollment.course_id,
                certificate_code=cert_code,
                issued_at=enrollment.completed_at,
                verification_url=f"https://akademi.bps.go.id/verify/{cert_code}"
            )
            db.session.add(certificate)
            certificates_count += 1
        
        db.session.commit()
        print(f"   ✓ Created {certificates_count} certificates")
        
        # 12. Create Forum Categories
        print("💬 Creating forum categories...")
        forum_categories = [
            {'name': 'Pertanyaan Umum', 'slug': 'pertanyaan-umum', 
             'description': 'Diskusi umum tentang statistik', 'icon': '❓'},
            {'name': 'Bantuan Teknis', 'slug': 'bantuan-teknis',
             'description': 'Bantuan untuk masalah teknis', 'icon': '🔧'},
            {'name': 'Diskusi Kursus', 'slug': 'diskusi-kursus',
             'description': 'Diskusi tentang materi kursus', 'icon': '📚'},
            {'name': 'Best Practices', 'slug': 'best-practices',
             'description': 'Share pengalaman dan tips', 'icon': '💡'}
        ]
        
        forum_cats = []
        for data in forum_categories:
            cat = ForumCategory(**data)
            forum_cats.append(cat)
            db.session.add(cat)
        
        db.session.commit()
        print(f"   ✓ Created {len(forum_cats)} forum categories")
        
        # 13. Create Forum Posts
        print("📝 Creating forum posts...")
        posts_count = 0
        
        post_titles = [
            'Bagaimana cara menginterpretasikan data inflasi?',
            'Tips belajar statistik untuk pemula',
            'Error saat install Python, butuh bantuan',
            'Rekomendasi buku statistik yang bagus',
            'Cara membuat visualisasi yang menarik',
            'Perbedaan mean, median, dan modus',
            'Aplikasi statistik dalam kehidupan sehari-hari',
            'Best practice untuk data cleaning'
        ]
        
        for i, title in enumerate(post_titles):
            post = ForumPost(
                user_id=random.choice(students).id,
                category_id=random.choice(forum_cats).id,
                course_id=random.choice(courses).id if random.choice([True, False]) else None,
                title=title,
                content=f'Konten lengkap diskusi tentang: {title}. Mohon bantuan dari teman-teman untuk memberikan insight.',
                views=random.randint(10, 500),
                created_at=datetime.utcnow() - timedelta(days=random.randint(1, 30))
            )
            db.session.add(post)
            db.session.flush()
            posts_count += 1
            
            # Add 2-5 replies per post
            for r in range(random.randint(2, 5)):
                reply = ForumReply(
                    post_id=post.id,
                    user_id=random.choice(users).id,
                    content=f'Jawaban/komentar ke-{r+1} untuk diskusi ini. Ini adalah contoh reply dari peserta lain.',
                    created_at=post.created_at + timedelta(hours=random.randint(1, 48))
                )
                db.session.add(reply)
        
        db.session.commit()
        print(f"   ✓ Created {posts_count} forum posts with replies")
        
        # 14. Create Notifications
        print("🔔 Creating notifications...")
        notif_count = 0
        
        for student in students[:10]:
            notifications = [
                {
                    'user_id': student.id,
                    'title': 'Selamat! Kursus Selesai',
                    'message': 'Anda telah menyelesaikan kursus "Dasar-Dasar Statistik"',
                    'type': 'course',
                    'link': '/dashboard',
                    'is_read': random.choice([True, False])
                },
                {
                    'user_id': student.id,
                    'title': 'Badge Baru!',
                    'message': 'Anda mendapatkan badge "First Step"',
                    'type': 'badge',
                    'link': '/achievements',
                    'is_read': False
                },
                {
                    'user_id': student.id,
                    'title': 'Sertifikat Tersedia',
                    'message': 'Sertifikat Anda sudah dapat diunduh',
                    'type': 'certificate',
                    'link': '/certificates',
                    'is_read': random.choice([True, False])
                }
            ]
            
            for notif_data in notifications:
                notif = Notification(**notif_data)
                db.session.add(notif)
                notif_count += 1
        
        db.session.commit()
        print(f"   ✓ Created {notif_count} notifications")
        
        # 15. Create Activity Logs
        print("📊 Creating activity logs...")
        logs_count = 0
        
        activities = [
            'enrolled_course', 'completed_lesson', 'completed_course',
            'earned_badge', 'passed_quiz', 'forum_post', 'forum_reply'
        ]
        
        for _ in range(100):
            log = ActivityLog(
                user_id=random.choice(students).id,
                action=random.choice(activities),
                entity_type=random.choice(['course', 'lesson', 'quiz', 'forum']),
                entity_id=random.randint(1, 10),
                description=f'User melakukan aktivitas di platform',
                ip_address=f'192.168.1.{random.randint(1, 255)}',
                created_at=datetime.utcnow() - timedelta(hours=random.randint(1, 720))
            )
            db.session.add(log)
            logs_count += 1
        
        db.session.commit()
        print(f"   ✓ Created {logs_count} activity logs")
        
        print("\n✅ Database initialization completed successfully!")
        print("\n📊 Summary:")
        print(f"   - Categories: {Category.query.count()}")
        print(f"   - Users: {User.query.count()}")
        print(f"   - Courses: {Course.query.count()}")
        print(f"   - Lessons: {Lesson.query.count()}")
        print(f"   - Quizzes: {Quiz.query.count()}")
        print(f"   - Enrollments: {Enrollment.query.count()}")
        print(f"   - Reviews: {Review.query.count()}")
        print(f"   - Certificates: {Certificate.query.count()}")
        print(f"   - Learning Paths: {LearningPath.query.count()}")
        print(f"   - Badges: {Badge.query.count()}")
        print(f"   - Forum Posts: {ForumPost.query.count()}")
        print(f"   - Notifications: {Notification.query.count()}")
        print(f"   - Activity Logs: {ActivityLog.query.count()}")
        
        print("\n👥 Demo Accounts:")
        print("   Admin:")
        print("     Username: admin")
        print("     Password: admin123")
        print("\n   Instructor:")
        print("     Username: dr.ahmad")
        print("     Password: instructor123")
        print("\n   Student:")
        print("     Username: student")
        print("     Password: student123")

if __name__ == '__main__':
    init_database()