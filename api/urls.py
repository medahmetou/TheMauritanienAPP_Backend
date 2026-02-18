# api/urls.py (your provided code, cleaned up)
from django.urls import path
from .views import AllCoursesView, AssessmentQuestionsView, CourseLessonsListView, DashboardView, LeaderboardView, LessonDetailView, LessonFavoriteToggleView, LessonQuizQuestionsView, MarkLessonCompletedView, NextLessonView,  SignupView, LoginView, CompleteOnboardingView, SubmitAssessmentView, UpdateXPView, UserProfileView, UserProgressView

urlpatterns = [
    path("signup/", SignupView.as_view()),
    path("login/", LoginView.as_view()),
    path("onboarding/", CompleteOnboardingView.as_view()),  # ← Removed nested "api/"
    path("dashboard/", DashboardView.as_view()),  # ← Removed nested "api/"
    path('courses/<int:course_id>/lessons/', CourseLessonsListView.as_view(), name='course-lessons-list'),
    path('lessons/<int:pk>/', LessonDetailView.as_view(), name='lesson-detail'),
    path('lessons/<int:lesson_id>/favorite/', LessonFavoriteToggleView.as_view(), name='lesson-favorite-toggle'),
    path('assessment/questions/', AssessmentQuestionsView.as_view(), name='assessment-questions'),
    path('assessment/submit/', SubmitAssessmentView.as_view(), name='assessment-submit'),
    path('courses/', AllCoursesView.as_view(), name='all-courses'),
    # Remove: path('quiz/', QuizListView.as_view(), name='quiz-list'),
    path('lessons/<int:lesson_id>/quiz-questions/', LessonQuizQuestionsView.as_view(), name='lesson-quiz-questions'),
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    path('lessons/<int:lesson_id>/complete/', MarkLessonCompletedView.as_view(), name='lesson-complete'),
     path('lessons/<int:lesson_id>/next-lesson/', NextLessonView.as_view(), name='next-lesson'),
    path('api/update-xp/', UpdateXPView.as_view(), name='update-xp'),
      path('leaderboard/', LeaderboardView.as_view(), name='leaderboard'),
    path('progress/', UserProgressView.as_view(), name='user-progress'),
]