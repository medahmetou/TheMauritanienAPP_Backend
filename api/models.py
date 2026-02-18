# In models.py, update the Course and Lesson models and add new models

from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager

# =======================
# Users (keep as is)
# =======================
class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    profile_image_url = models.TextField(blank=True, null=True)
    current_level = models.IntegerField(default=1)
    total_xp = models.IntegerField(default=0)
    learning_streak = models.IntegerField(default=0)
    password_changed_date = models.DateTimeField(auto_now_add=True)
    failed_login_attempts = models.IntegerField(default=0)
    account_locked_until = models.DateTimeField(null=True, blank=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    def __str__(self):
        return self.full_name

# =======================
# Courses (REMOVE is_published)
# =======================
class Course(models.Model):
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=200, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    total_duration_minutes = models.IntegerField()
    total_lessons = models.IntegerField()
    difficulty_level = models.CharField(max_length=50)
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    category = models.CharField(max_length=100)
    image_url = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    order = models.PositiveIntegerField(default=0, db_index=True)
    # REMOVED: is_published = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']

# =======================
# Lessons (REMOVE is_published)
# =======================
class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons')
    lesson_number = models.IntegerField()
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=200, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    duration_minutes = models.IntegerField()
    video_url = models.TextField(blank=True, null=True)
    is_free = models.BooleanField(default=False)
    order_index = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    order = models.PositiveIntegerField(default=0, db_index=True)
    # REMOVED: is_published = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']

# =======================
# NEW: User Course Unlock Status
# =======================
class UserCourseUnlock(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='course_unlocks')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='user_unlocks')
    is_unlocked = models.BooleanField(default=False)
    unlocked_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'course']
        ordering = ['course__order']

    def __str__(self):
        return f"{self.user.email} - {self.course.title} ({'Unlocked' if self.is_unlocked else 'Locked'})"

# =======================
# NEW: User Lesson Unlock Status
# =======================
class UserLessonUnlock(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lesson_unlocks')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='user_unlocks')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)  # For faster queries
    is_unlocked = models.BooleanField(default=False)
    unlocked_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'lesson']
        ordering = ['lesson__order']

    def __str__(self):
        return f"{self.user.email} - {self.lesson.title} ({'Unlocked' if self.is_unlocked else 'Locked'})"

# =======================
# User Lesson Progress (keep as is)
# =======================
class UserLessonProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lesson_progress')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='user_progress')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    is_completed = models.BooleanField(default=False)
    watched_duration_seconds = models.IntegerField(default=0)
    last_watched_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

# =======================
# User Assessment (keep as is)
# =======================
class UserAssessment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assessments')
    goal = models.CharField(max_length=50)
    weekly_frequency = models.CharField(max_length=50)
    current_level = models.CharField(max_length=50)
    daily_time = models.CharField(max_length=50)
    focus_area = models.CharField(max_length=50)
    determined_level = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

# =======================
# Favorites (keep as is)
# =======================
class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

# =======================
# Leaderboard (keep as is)
# =======================
class Leaderboard(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total_xp = models.IntegerField()
    streak_days = models.IntegerField()
    completed_lessons = models.IntegerField()
    rank_position = models.IntegerField()
    week_number = models.IntegerField()
    month_number = models.IntegerField()
    year = models.IntegerField()
    calculated_at = models.DateTimeField(auto_now_add=True)

# =======================
# User Settings (keep as is)
# =======================
class UserSetting(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='settings')
    dark_mode = models.BooleanField(default=False)
    language = models.CharField(max_length=50, default='en')
    notifications_enabled = models.BooleanField(default=True)
    auto_play_videos = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

# =======================
# User Onboarding (keep as is)
# =======================
class UserOnboarding(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="onboarding")
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Onboarding - {self.user.email}"

class UserOnboardingAnswer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="onboarding_answers")
    question_key = models.CharField(max_length=50)
    answer_value = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

# =======================
# Assessment Questions and Options (keep as is)
# =======================
class AssessmentQuestion(models.Model):
    key = models.CharField(max_length=50, unique=True)
    question_text = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order']
        verbose_name = "Assessment Question"
        verbose_name_plural = "Assessment Questions"

    def __str__(self):
        return f"{self.key} - {self.question_text[:40]}..."

class AssessmentOption(models.Model):
    question = models.ForeignKey(AssessmentQuestion, on_delete=models.CASCADE, related_name="options")
    option_text = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']
        unique_together = ['question', 'option_text']

    def __str__(self):
        return self.option_text

# =======================
# Quiz Questions (keep as is)
# =======================
class QuizQuestion(models.Model):
    lesson = models.ForeignKey('Lesson', on_delete=models.CASCADE, related_name='quiz_questions', null=True, blank=True)
    question = models.CharField(max_length=255)
    option1 = models.CharField(max_length=100, default="")
    option2 = models.CharField(max_length=100, default="")
    option3 = models.CharField(max_length=100, default="")
    option4 = models.CharField(max_length=100, default="")
    correct_answer = models.IntegerField()

    def __str__(self):
        return self.question

    class Meta:
        ordering = ['id']