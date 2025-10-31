// ============================================
// AKADEMI DATA BPS - Main JavaScript
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    const tooltips = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltips.forEach(tooltip => {
        new bootstrap.Tooltip(tooltip);
    });

    // Dark mode toggle
    const darkModeToggle = document.getElementById('darkModeToggle');
    if (darkModeToggle) {
        darkModeToggle.addEventListener('click', toggleDarkMode);

        // Load saved preference
        if (localStorage.getItem('darkMode') === 'true') {
            document.body.classList.add('dark-mode');
            updateDarkModeIcon();
        }
    }

    // Course filtering
    const filterButtons = document.querySelectorAll('.filter-btn');
    filterButtons.forEach(btn => {
        btn.addEventListener('click', filterCourses);
    });

    // Search functionality
    const searchInput = document.getElementById('courseSearch');
    if (searchInput) {
        searchInput.addEventListener('input', debounce(searchCourses, 300));
    }

    // Mark lesson as complete
    const completeBtn = document.getElementById('completeLessonBtn');
    if (completeBtn) {
        completeBtn.addEventListener('click', markLessonComplete);
    }

    // Forum post reply
    const replyForm = document.getElementById('replyForm');
    if (replyForm) {
        replyForm.addEventListener('submit', submitReply);
    }

    // Initialize animations
    observeElements();

    // Smooth scroll for anchors
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });
});

// ============ DARK MODE ============
function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    const isDark = document.body.classList.contains('dark-mode');
    localStorage.setItem('darkMode', isDark);
    updateDarkModeIcon();

    // Show toast notification
    showToast('Mode gelap ' + (isDark ? 'diaktifkan' : 'dinonaktifkan'));
}

function updateDarkModeIcon() {
    const icon = document.getElementById('darkModeIcon');
    if (icon) {
        if (document.body.classList.contains('dark-mode')) {
            icon.classList.remove('fa-moon');
            icon.classList.add('fa-sun');
        } else {
            icon.classList.remove('fa-sun');
            icon.classList.add('fa-moon');
        }
    }
}

// ============ COURSE FILTERING ============
function filterCourses(e) {
    const filter = e.target.dataset.filter;
    const courseCards = document.querySelectorAll('.course-card');

    courseCards.forEach(card => {
        if (filter === 'all') {
            card.style.display = 'block';
            setTimeout(() => {
                card.classList.add('fade-in');
            }, 10);
        } else {
            const category = card.dataset.category;
            if (category === filter) {
                card.style.display = 'block';
                setTimeout(() => {
                    card.classList.add('fade-in');
                }, 10);
            } else {
                card.classList.remove('fade-in');
                card.style.display = 'none';
            }
        }
    });

    // Update active button
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    e.target.classList.add('active');
}

// ============ SEARCH COURSES ============
function searchCourses() {
    const searchQuery = document.getElementById('courseSearch').value.toLowerCase();
    const courseCards = document.querySelectorAll('.course-card');

    courseCards.forEach(card => {
        const title = card.querySelector('.course-title').textContent.toLowerCase();
        const description = card.querySelector('.course-description')?.textContent.toLowerCase() || '';

        if (title.includes(searchQuery) || description.includes(searchQuery)) {
            card.style.display = 'block';
            card.classList.add('fade-in');
        } else {
            card.style.display = 'none';
        }
    });
}

// ============ LESSON COMPLETION ============
function markLessonComplete() {
    const lessonId = this.dataset.lessonId;
    const btn = this;

    btn.disabled = true;
    btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Menyimpan...';

    fetch(`/api/lesson/${lessonId}/complete`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            btn.innerHTML = '<i class="fas fa-check me-2"></i>Selesai';
            btn.classList.remove('btn-primary');
            btn.classList.add('btn-success');

            // Update progress bar
            const progressBar = document.querySelector('.progress-bar');
            if (progressBar) {
                progressBar.style.width = data.progress + '%';
            }

            showToast('Pelajaran berhasil ditandai selesai!', 'success');
        } else {
            showToast('Gagal menandai pelajaran', 'error');
            btn.disabled = false;
            btn.innerHTML = '<i class="fas fa-check me-2"></i>Tandai Selesai';
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showToast('Terjadi kesalahan', 'error');
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-check me-2"></i>Tandai Selesai';
    });
}

// ============ FORUM REPLY ============
function submitReply(e) {
    e.preventDefault();
    const form = this;
    const submitBtn = form.querySelector('button[type="submit"]');

    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Mengirim...';

    // Simulate submit (in production, use AJAX)
    setTimeout(() => {
        form.submit();
    }, 500);
}

// ============ TOAST NOTIFICATIONS ============
function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toastContainer') || createToastContainer();

    const toast = document.createElement('div');
    toast.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show`;
    toast.role = 'alert';
    toast.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    toastContainer.appendChild(toast);

    // Auto remove after 4 seconds
    setTimeout(() => {
        toast.remove();
    }, 4000);
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toastContainer';
    container.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 9999;
        min-width: 300px;
        max-width: 500px;
    `;
    document.body.appendChild(container);
    return container;
}

// ============ DEBOUNCE FUNCTION ============
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// ============ INTERSECTION OBSERVER ============
function observeElements() {
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-in');
                observer.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.1
    });

    document.querySelectorAll('.course-card, .stat-card, .dashboard-card').forEach(el => {
        observer.observe(el);
    });
}

// ============ PAGINATION ============
function goToPage(pageNum) {
    const url = new URL(window.location);
    url.searchParams.set('page', pageNum);
    window.location.href = url.toString();
}

// ============ PROGRESS TRACKING ============
class ProgressTracker {
    constructor() {
        this.interval = null;
    }

    startTracking(courseId) {
        this.interval = setInterval(() => {
            this.updateProgress(courseId);
        }, 30000); // Update every 30 seconds
    }

    stopTracking() {
        if (this.interval) {
            clearInterval(this.interval);
        }
    }

    updateProgress(courseId) {
        const progressData = {
            courseId: courseId,
            timeSpent: this.getTimeSpent(),
            lessonsCompleted: this.getLessonsCompleted()
        };

        // Send to server
        fetch('/api/update-progress', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(progressData)
        })
        .catch(error => console.error('Error updating progress:', error));
    }

    getTimeSpent() {
        const timeElement = document.getElementById('timeSpent');
        return timeElement ? parseInt(timeElement.textContent) : 0;
    }

    getLessonsCompleted() {
        return document.querySelectorAll('.lesson-completed').length;
    }
}

// ============ FORM VALIDATION ============
function validateForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return true;

    const inputs = form.querySelectorAll('input[required], textarea[required], select[required]');
    let isValid = true;

    inputs.forEach(input => {
        if (!input.value.trim()) {
            input.classList.add('is-invalid');
            isValid = false;
        } else {
            input.classList.remove('is-invalid');
        }
    });

    return isValid;
}

// ============ EXPORT FUNCTIONALITY ============
function exportProgress() {
    const data = {
        timestamp: new Date().toISOString(),
        enrollments: [],
        certificates: []
    };

    // Collect enrollment data
    document.querySelectorAll('.enrollment-item').forEach(item => {
        const courseTitle = item.querySelector('h6').textContent;
        const progress = item.querySelector('.progress-bar')?.style.width || '0%';
        data.enrollments.push({
            course: courseTitle,
            progress: progress
        });
    });

    // Export as JSON
    const json = JSON.stringify(data, null, 2);
    const blob = new Blob([json], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `progress-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
}

// ============ CERTIFICATE GENERATION ============
function generateCertificate(certificateId) {
    window.open(`/certificate/${certificateId}/pdf`, '_blank');
}

// ============ REAL-TIME NOTIFICATIONS ============
class NotificationManager {
    constructor() {
        this.socket = null;
        this.connect();
    }

    connect() {
        // In production, use WebSocket or Server-Sent Events
        this.pollNotifications();
    }

    pollNotifications() {
        setInterval(() => {
            fetch('/api/notifications/unread')
                .then(response => response.json())
                .then(data => {
                    if (data.count > 0) {
                        this.showNotificationBadge(data.count);
                        this.playNotificationSound();
                    }
                })
                .catch(error => console.error('Error fetching notifications:', error));
        }, 30000); // Check every 30 seconds
    }

    showNotificationBadge(count) {
        const badge = document.querySelector('.notification-badge');
        if (badge) {
            badge.textContent = count;
            badge.style.display = 'block';
        }
    }

    playNotificationSound() {
        // Optional: Play a sound when notification arrives
        const audio = new Audio('/static/sounds/notification.mp3');
        audio.play().catch(() => {}); // Silently fail if audio not available
    }
}

// Initialize when page loads
window.progressTracker = new ProgressTracker();
window.notificationManager = new NotificationManager();
