from django.db import models
from django.contrib.auth.models import User

class Student(models.Model):
    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')]
    STATUS_CHOICES = [('Active', 'Active'), ('Inactive', 'Inactive'), ('Graduated', 'Graduated')]

    roll_no = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='Male')
    date_of_birth = models.DateField(null=True, blank=True)
    department = models.CharField(max_length=50)
    semester = models.PositiveIntegerField()  # or year of study
    address = models.TextField(blank=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='Active')
    photo = models.ImageField(upload_to='student_photos/', null=True, blank=True)
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.roll_no} - {self.full_name}"

class Course(models.Model):
    course_code = models.CharField(max_length=15, unique=True)
    course_name = models.CharField(max_length=100)
    credits = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.course_code} - {self.course_name}"

class Attendance(models.Model):
    STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Absent', 'Absent'),
    ]
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'course', 'date'],
                name='unique_student_course_date'
            )
        ]

class Mark(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    exam_type = models.CharField(max_length=30)  # e.g., Internal 1, Final
    score = models.DecimalField(max_digits=5, decimal_places=2)

# Create your models here.

import random
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.models import User


class PasswordResetOTP(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_valid(self):
        return (not self.is_used) and (timezone.now() <= self.created_at + timedelta(minutes=10))

    @staticmethod
    def generate_otp():
        return f"{random.randint(100000, 999999)}"
