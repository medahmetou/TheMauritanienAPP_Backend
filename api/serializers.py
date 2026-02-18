# api/serializers.py
from rest_framework import serializers
from .models import AssessmentOption, AssessmentQuestion, AssessmentQuestion, User, UserCourseUnlock, UserLessonUnlock, UserOnboarding, UserOnboardingAnswer, UserAssessment,Course,Leaderboard,Lesson,UserLessonProgress,Favorite,UserSetting,AssessmentOption,QuizQuestion
# from .models import (
#     UserOnboarding, UserOnboardingAnswer, 
# )

# -----------------------
# User Serializer
# -----------------------
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'full_name', 'email', 'profile_image_url', 'current_level', 'total_xp', 'learning_streak', 'created_at', 'updated_at']

# -----------------------
# Register Serializer
# -----------------------
# class RegisterSerializer(serializers.ModelSerializer):
#     password = serializers.CharField(write_only=True)

#     class Meta:
#         model = User
#         fields = ['id', 'full_name', 'email', 'password']

#     def create(self, validated_data):
#         user = User(
#             full_name=validated_data['full_name'],
#             email=validated_data['email'],
#         )
#         # Hash password
#         from django.contrib.auth.hashers import make_password
#         user.password_hash = make_password(validated_data['password'])
#         user.save()
#         return user

# -----------------------
# User Assessment
# -----------------------
class UserAssessmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserAssessment
        fields = '__all__'

# -----------------------
# Course
# -----------------------
class LessonListSerializer(serializers.ModelSerializer):
    is_unlocked = serializers.SerializerMethodField()
    is_completed = serializers.SerializerMethodField()
    hasHeart = serializers.SerializerMethodField()  # For favorite status

    class Meta:
        model = Lesson
        fields = [
            'id', 'lesson_number', 'title', 'subtitle', 'description',
            'duration_minutes', 'video_url', 'is_free', 'order',
            'is_unlocked', 'is_completed', 'hasHeart', 'created_at'
        ]

    def get_is_unlocked(self, obj):
        user = self.context['request'].user
        if not user.is_authenticated:
            return obj.order == 0  # only first lesson unlocked

        # First lesson of first course is always unlocked
        if obj.course.order == 0 and obj.order == 0:
            return True

        # Check if previous lesson in the same course is completed
        previous_lesson = Lesson.objects.filter(
            course=obj.course,
            order__lt=obj.order
        ).order_by('-order').first()

        if not previous_lesson:
            return True  # This is the first lesson of the course

        # Check if previous lesson is completed
        progress = UserLessonProgress.objects.filter(
            user=user,
            lesson=previous_lesson
        ).first()

        return progress.is_completed if progress else False

    def get_is_completed(self, obj):
        user = self.context['request'].user
        if not user.is_authenticated:
            return False
        progress = UserLessonProgress.objects.filter(
            user=user,
            lesson=obj
        ).first()
        return progress.is_completed if progress else False

    def get_hasHeart(self, obj):
        user = self.context['request'].user
        if not user.is_authenticated:
            return False
        return Favorite.objects.filter(user=user, lesson=obj).exists()

# In serializers.py, update the CourseSerializer class:
from rest_framework import serializers
from .models import Course, Lesson, UserLessonProgress




# -----------------------
# Lesson
# -----------------------
class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = '__all__'

# -----------------------
# User Lesson Progress
# -----------------------
class UserLessonProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserLessonProgress
        fields = '__all__'

# -----------------------
# Favorite
# -----------------------
class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favorite
        fields = '__all__'











# -----------------------
# Leaderboard
# -----------------------
class LeaderboardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Leaderboard
        fields = '__all__'

# -----------------------
# User Setting
# -----------------------
# signup serializer 
class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        max_length=128,
        style={'input_type': 'password'}
    )
    
    class Meta:
        model = User
        fields = ["full_name", "email", "password"]
    
    def validate_password(self, value):
        """
        Validate password meets security requirements:
        - At least 8 characters
        - Contains uppercase and lowercase letters
        - Contains at least one number
        - Contains at least one special character
        """
        import re
        
        errors = []
        
        # Check minimum length
        if len(value) < 8:
            errors.append("كلمة المرور يجب أن تحتوي على 8 أحرف على الأقل")
        
        # Check for uppercase
        if not re.search(r'[A-Z]', value):
            errors.append("كلمة المرور يجب أن تحتوي على حرف كبير على الأقل")
        
        # Check for lowercase
        if not re.search(r'[a-z]', value):
            errors.append("كلمة المرور يجب أن تحتوي على حرف صغير على الأقل")
        
        # Check for numbers
        if not re.search(r'\d', value):
            errors.append("كلمة المرور يجب أن تحتوي على رقم على الأقل")
        
        # Check for special characters
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', value):
            errors.append("كلمة المرور يجب أن تحتوي على رمز خاص على الأقل (!@#$%^&*)")
        
        if errors:
            raise serializers.ValidationError(errors)
        
        return value
    
    def validate_email(self, value):
        """
        Validate email format and uniqueness
        """
        from django.core.validators import validate_email
        from django.core.exceptions import ValidationError
        
        try:
            validate_email(value)
        except ValidationError:
            raise serializers.ValidationError("البريد الإلكتروني غير صالح")
        
        # Check if email already exists
        if User.objects.filter(email=value.lower()).exists():
            raise serializers.ValidationError("البريد الإلكتروني مستخدم بالفعل")
        
        return value.lower()  # Normalize email to lowercase
    
    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.save()
        
        UserOnboarding.objects.create(user=user)
        
        return user
# login serializer 
class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()

# onboarding serializer 
class OnboardingAnswerSerializer(serializers.Serializer):
    question_key = serializers.CharField()
    answer_value = serializers.CharField()

# serializers.py  (add to existing file)




class LessonDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = [
            'id', 'lesson_number', 'title', 'subtitle', 'description',
            'duration_minutes', 'video_url', 'is_free', 'order_index',
            'created_at', 'course'  # you can expand course if needed
        ]

class FavoriteToggleSerializer(serializers.Serializer):
    is_favorited = serializers.BooleanField()
# api/serializers.py

class AssessmentOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssessmentOption
        fields = ['id', 'option_text', 'order']


class AssessmentQuestionSerializer(serializers.ModelSerializer):
    options = AssessmentOptionSerializer(many=True, read_only=True)

    class Meta:
        model = AssessmentQuestion
        fields = ['id', 'key', 'question_text', 'order', 'options']
# from rest_framework import serializers
# from django.contrib.auth import get_user_model

# User = get_user_model()

# class RegisterSerializer(serializers.ModelSerializer):
#     password = serializers.CharField(write_only=True) 

#     class Meta:
#         model = User
#         fields = ("id", "username", "email", "password", "phone")

#     def create(self, validated_data):
#         user = User.objects.create_user(
#             username=validated_data["username"],
#             email=validated_data.get("email"),
#             password=validated_data["password"],
#             phone=validated_data.get("phone")
#         )
#         return user

# class UserSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = User
#         fields = ("id", "username", "email", "phone")
# In serializers.py, update the LessonListSerializer

class LessonListSerializer(serializers.ModelSerializer):
    is_unlocked = serializers.SerializerMethodField()
    is_completed = serializers.SerializerMethodField()
    hasHeart = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = [
            'id', 'lesson_number', 'title', 'subtitle', 'description',
            'duration_minutes', 'video_url', 'is_free', 'order',
            'is_unlocked', 'is_completed', 'hasHeart', 'created_at'
        ]

    def get_is_unlocked(self, obj):
        user = self.context['request'].user
        if not user.is_authenticated:
            # For non-authenticated users, only show first lesson of first course
            first_course = Course.objects.order_by('order').first()
            if first_course and obj.course == first_course and obj.order == 0:
                return True
            return False

        try:
            unlock = UserLessonUnlock.objects.get(user=user, lesson=obj)
            return unlock.is_unlocked
        except UserLessonUnlock.DoesNotExist:
            # Check if this is the first lesson of the first course for new users
            first_course = Course.objects.order_by('order').first()
            if first_course and obj.course == first_course and obj.order == 0:
                # Auto-create unlock record for first lesson
                UserLessonUnlock.objects.create(
                    user=user,
                    lesson=obj,
                    course=obj.course,
                    is_unlocked=True
                )
                return True
            return False

    def get_is_completed(self, obj):
        user = self.context['request'].user
        if not user.is_authenticated:
            return False
        progress = UserLessonProgress.objects.filter(
            user=user,
            lesson=obj
        ).first()
        return progress.is_completed if progress else False

    def get_hasHeart(self, obj):
        user = self.context['request'].user
        if not user.is_authenticated:
            return False
        return Favorite.objects.filter(user=user, lesson=obj).exists()

class CourseSerializer(serializers.ModelSerializer):
    duration = serializers.SerializerMethodField()
    rating = serializers.SerializerMethodField()
    is_unlocked = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            'id', 'title', 'subtitle', 'image_url', 'duration', 'rating',
            'order', 'is_unlocked'
        ]

    def get_duration(self, obj):
        return obj.total_duration_minutes

    def get_rating(self, obj):
        return float(obj.average_rating)

    def get_is_unlocked(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            # First course is unlocked for everyone
            first_course = Course.objects.order_by('order').first()
            return obj == first_course
        
        try:
            unlock = UserCourseUnlock.objects.get(user=request.user, course=obj)
            return unlock.is_unlocked
        except UserCourseUnlock.DoesNotExist:
            # First course should be unlocked by default
            first_course = Course.objects.order_by('order').first()
            if obj == first_course:
                # Auto-create unlock record for first course
                UserCourseUnlock.objects.create(
                    user=request.user,
                    course=obj,
                    is_unlocked=True
                )
                return True
            return False
class QuizQuestionSerializer(serializers.ModelSerializer):
    options = serializers.SerializerMethodField()

    class Meta:
        model = QuizQuestion
        fields = ['id', 'question', 'options', 'correct_answer']

    def get_options(self, obj):
        return [obj.option1, obj.option2, obj.option3, obj.option4]