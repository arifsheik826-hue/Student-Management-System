from django.contrib import admin
from .models import Student, Course, Attendance, Mark

admin.site.register([Student, Course, Attendance, Mark])
