from django import forms
from .models import Student, Course, Attendance, Mark
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

INPUT_STYLE = 'w-full px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm'

EXAM_CHOICES = [
    ('Lab Internal', 'Lab Internal'),
    ('Mid Term 1', 'Mid Term 1'),
    ('Lab External', 'Lab External'),
    ('Mid Term 2', 'Mid Term 2'),
]


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'roll_no', 'full_name', 'email', 'phone', 'gender',
            'date_of_birth', 'department', 'semester', 'address', 'status', 'photo'
        ]
        widgets = {
            'roll_no': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'e.g. 23CS001'}),
            'full_name': forms.TextInput(attrs={'class': INPUT_STYLE}),
            'email': forms.EmailInput(attrs={'class': INPUT_STYLE}),
            'phone': forms.TextInput(attrs={'class': INPUT_STYLE}),
            'gender': forms.Select(attrs={'class': INPUT_STYLE}),
            'date_of_birth': forms.DateInput(attrs={'class': INPUT_STYLE, 'type': 'date'}),
            'department': forms.TextInput(attrs={'class': INPUT_STYLE}),
            'semester': forms.NumberInput(attrs={'class': INPUT_STYLE, 'min': 1, 'max': 8}),
            'address': forms.Textarea(attrs={'class': INPUT_STYLE, 'rows': 3}),
            'status': forms.Select(attrs={'class': INPUT_STYLE}),
            'photo': forms.ClearableFileInput(attrs={'class': 'text-sm text-slate-600'}),
        }


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['course_code', 'course_name', 'credits']
        widgets = {
            'course_code': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'e.g. CS301'}),
            'course_name': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'e.g. DBMS'}),
            'credits': forms.NumberInput(attrs={'class': INPUT_STYLE, 'min': 1, 'max': 6}),
        }


class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['student', 'course', 'date', 'status']
        widgets = {
            'student': forms.Select(attrs={'class': INPUT_STYLE}),
            'course': forms.Select(attrs={'class': INPUT_STYLE}),
            'date': forms.DateInput(attrs={'class': INPUT_STYLE, 'type': 'date'}),
            'status': forms.Select(attrs={'class': INPUT_STYLE}),
        }


EXAM_CHOICES = [
    ('Lab Internal', 'Lab Internal'),
    ('Mid Term 1', 'Mid Term 1'),
    ('Lab External', 'Lab External'),
    ('Mid Term 2', 'Mid Term 2'),
]


class MarkForm(forms.ModelForm):
    exam_type = forms.ChoiceField(
        choices=EXAM_CHOICES,
        widget=forms.Select(attrs={'class': INPUT_STYLE}),
    )

    class Meta:
        model = Mark
        fields = ['student', 'course', 'exam_type', 'score']
        widgets = {
            'student': forms.Select(attrs={'class': INPUT_STYLE}),
            'course': forms.Select(attrs={'class': INPUT_STYLE}),
            'score': forms.NumberInput(attrs={'class': INPUT_STYLE, 'step': '0.01', 'min': 0}),
        }

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']