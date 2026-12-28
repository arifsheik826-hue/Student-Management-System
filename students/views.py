import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.core.paginator import Paginator
from .models import Student, Course, Attendance, Mark
from .forms import StudentForm, CourseForm, AttendanceForm, MarkForm
import calendar
from datetime import date
from .decorators import role_required, get_user_role
from django.contrib.auth.models import Group
from django.contrib import messages
from .forms import RegisterForm
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User
from .models import PasswordResetOTP

@login_required
def dashboard(request):
    if get_user_role(request.user) == 'Student' and hasattr(request.user, 'student'):
        return redirect('student_detail', pk=request.user.student.pk)

    total_students = Student.objects.count()
    active_students = Student.objects.filter(status='Active').count()
    dept_data = list(
        Student.objects.values('department').annotate(count=Count('id')).order_by('-count')
    )
    total_departments = len(dept_data)
    recent_students = Student.objects.order_by('-created_at')[:5]

    context = {
        'total_students': total_students,
        'active_students': active_students,
        'total_departments': total_departments,
        'recent_students': recent_students,
        'dept_labels': json.dumps([d['department'] for d in dept_data]),
        'dept_counts': json.dumps([d['count'] for d in dept_data]),
    }
    return render(request, 'students/dashboard.html', context)


@login_required
@role_required('Admin', 'Faculty')
def student_list(request):
    query = request.GET.get('q', '')
    dept = request.GET.get('department', '')
    sem = request.GET.get('semester', '')

    students = Student.objects.all().order_by('-created_at')
    if query:
        students = students.filter(
            Q(roll_no__icontains=query) | Q(full_name__icontains=query) | Q(email__icontains=query)
        )
    if dept:
        students = students.filter(department=dept)
    if sem:
        students = students.filter(semester=sem)

    paginator = Paginator(students, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    departments = Student.objects.values_list('department', flat=True).distinct()

    return render(request, 'students/student_list.html', {
        'page_obj': page_obj,
        'departments': departments,
        'query': query,
        'selected_dept': dept,
        'selected_sem': sem,
    })


@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)

    role = get_user_role(request.user)
    if role == 'Student' and student.user != request.user:
        return redirect('student_detail', pk=request.user.student.pk)

    # --- Attendance Summary ---
    attendance_qs = Attendance.objects.filter(student=student).select_related('course')
    total_classes = attendance_qs.count()
    total_present = attendance_qs.filter(status='Present').count()
    total_absent = attendance_qs.filter(status='Absent').count()
    overall_attendance_pct = (
        round((total_present / total_classes) * 100, 1) if total_classes > 0 else 0
    )

    course_att_map = {}
    for rec in attendance_qs:
        cid = rec.course_id
        if cid not in course_att_map:
            course_att_map[cid] = {
                'course': rec.course,
                'present': 0,
                'absent': 0,
                'total': 0,
            }
        course_att_map[cid]['total'] += 1
        if rec.status == 'Present':
            course_att_map[cid]['present'] += 1
        elif rec.status == 'Absent':
            course_att_map[cid]['absent'] += 1

    course_attendance = []
    for data in course_att_map.values():
        data['percentage'] = (
            round((data['present'] / data['total']) * 100, 1) if data['total'] > 0 else 0
        )
        course_attendance.append(data)

    # --- Marks Summary (4 exams per course) ---
    marks_qs = Mark.objects.filter(student=student).select_related('course')
    exam_keys = ['Lab Internal', 'Mid Term 1', 'Lab External', 'Mid Term 2']

    course_marks_map = {}
    grand_total = 0

    for m in marks_qs:
        cid = m.course_id
        if cid not in course_marks_map:
            course_marks_map[cid] = {
                'course': m.course,
                'exams': {k: None for k in exam_keys},
                'total_score': 0,
            }
        if m.exam_type in course_marks_map[cid]['exams']:
            course_marks_map[cid]['exams'][m.exam_type] = m.score
        course_marks_map[cid]['total_score'] += m.score
        grand_total += m.score

    marks_summary = list(course_marks_map.values())

    context = {
        'student': student,
        'total_classes': total_classes,
        'total_present': total_present,
        'total_absent': total_absent,
        'overall_attendance_pct': overall_attendance_pct,
        'course_attendance': course_attendance,
        'marks_summary': marks_summary,
        'grand_total': grand_total,
    }
    return render(request, 'students/student_detail.html', context)


@login_required
@role_required('Admin')
def student_create(request):
    form = StudentForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        form.save()
        return redirect('student_list')
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Add Student'})


@login_required
@role_required('Admin', 'Faculty')
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, request.FILES or None, instance=student)
    if form.is_valid():
        form.save()
        return redirect('student_detail', pk=student.pk)
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Edit Student'})


@login_required
@role_required('Admin')
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.delete()
        return redirect('student_list')
    return render(request, 'students/student_confirm_delete.html', {'student': student})


@login_required
@role_required('Admin', 'Faculty')
def course_list(request):
    courses = Course.objects.all().order_by('course_code')
    return render(request, 'students/course_list.html', {'courses': courses})


@login_required
@role_required('Admin')
def course_create(request):
    form = CourseForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('course_list')
    return render(request, 'students/course_form.html', {'form': form, 'title': 'Add Course'})


@login_required
@role_required('Admin')
def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk)
    form = CourseForm(request.POST or None, instance=course)
    if form.is_valid():
        form.save()
        return redirect('course_list')
    return render(request, 'students/course_form.html', {'form': form, 'title': 'Edit Course'})


@login_required
@role_required('Admin')
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        course.delete()
        return redirect('course_list')
    return render(request, 'students/course_confirm_delete.html', {'course': course})


@login_required
@role_required('Admin', 'Faculty')
def attendance_list(request):
    course_id = request.GET.get('course', '')
    date_filter = request.GET.get('date', '')

    records = Attendance.objects.select_related('student', 'course').order_by('-date', 'student__roll_no')
    if course_id:
        records = records.filter(course_id=course_id)
    if date_filter:
        records = records.filter(date=date_filter)

    courses = Course.objects.all().order_by('course_code')
    return render(request, 'students/attendance_list.html', {
        'records': records,
        'courses': courses,
        'selected_course': course_id,
        'selected_date': date_filter,
    })


@login_required
@role_required('Admin', 'Faculty')
def attendance_create(request):
    form = AttendanceForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('attendance_list')
    return render(request, 'students/attendance_form.html', {'form': form, 'title': 'Mark Attendance'})


@login_required
@role_required('Admin')
def attendance_delete(request, pk):
    record = get_object_or_404(Attendance, pk=pk)
    if request.method == 'POST':
        record.delete()
        return redirect('attendance_list')
    return render(request, 'students/attendance_confirm_delete.html', {'record': record})


@login_required
@role_required('Admin', 'Faculty')
def attendance_register(request):
    departments = list(
        Student.objects.values_list('department', flat=True).distinct().order_by('department')
    )
    courses = Course.objects.all().order_by('course_code')

    today = date.today()
    selected_dept = request.GET.get('department') or (departments[0] if departments else '')
    selected_course_id = request.GET.get('course') or (str(courses.first().id) if courses.exists() else '')
    try:
        year = int(request.GET.get('year', today.year))
        month = int(request.GET.get('month', today.month))
        if not (1 <= month <= 12):
            month = today.month
    except ValueError:
        year, month = today.year, today.month

    _, num_days = calendar.monthrange(year, month)
    days = list(range(1, num_days + 1))

    # Handle bulk save when the form is submitted
    if request.method == 'POST' and selected_dept and selected_course_id:
        course = get_object_or_404(Course, pk=selected_course_id)
        students = Student.objects.filter(department=selected_dept).order_by('roll_no')
        for student in students:
            for d in days:
                key = f'att_{student.id}_{d}'
                val = request.POST.get(key)  # 'Present', 'Absent', or ''
                att_date = date(year, month, d)
                if val in ('Present', 'Absent'):
                    Attendance.objects.update_or_create(
                        student=student,
                        course=course,
                        date=att_date,
                        defaults={'status': val},
                    )
                elif val == '':
                    # Optional: remove record if cleared
                    Attendance.objects.filter(student=student, course=course, date=att_date).delete()
        return redirect(
            f"{request.path}?department={selected_dept}&course={selected_course_id}&month={month}&year={year}"
        )

    # Build the attendance grid rows
    rows = []
    if selected_dept and selected_course_id:
        students = Student.objects.filter(department=selected_dept).order_by('roll_no')
        existing = Attendance.objects.filter(
            student__department=selected_dept,
            course_id=selected_course_id,
            date__year=year,
            date__month=month,
        )
        # Map: (student_id, day) -> status
        att_map = {(a.student_id, a.date.day): a.status for a in existing}

        for student in students:
            day_statuses = []
            present_count = 0
            absent_count = 0
            for d in days:
                status = att_map.get((student.id, d), '')
                if status == 'Present':
                    present_count += 1
                elif status == 'Absent':
                    absent_count += 1
                day_statuses.append({'day': d, 'status': status})

            total_marked = present_count + absent_count
            percentage = round((present_count / total_marked) * 100, 1) if total_marked > 0 else 0
            rows.append({
                'student': student,
                'days': day_statuses,
                'present_count': present_count,
                'absent_count': absent_count,
                'percentage': percentage,
            })

    months = [(i, calendar.month_name[i]) for i in range(1, 13)]
    return render(request, 'students/attendance_register.html', {
        'departments': departments,
        'courses': courses,
        'selected_dept': selected_dept,
        'selected_course_id': selected_course_id,
        'month': month,
        'year': year,
        'month_name': calendar.month_name[month],
        'months': months,
        'days': days,
        'rows': rows,
    })


@login_required
@role_required('Admin', 'Faculty')
def mark_list(request):
    course_id = request.GET.get('course', '')
    marks = Mark.objects.select_related('student', 'course').order_by('student__roll_no', 'course__course_code')
    if course_id:
        marks = marks.filter(course_id=course_id)
    courses = Course.objects.all().order_by('course_code')
    return render(request, 'students/mark_list.html', {
        'marks': marks,
        'courses': courses,
        'selected_course': course_id,
    })


@login_required
@role_required('Admin', 'Faculty')
def mark_create(request):
    form = MarkForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('mark_list')
    return render(request, 'students/mark_form.html', {'form': form, 'title': 'Add Marks'})


@login_required
@role_required('Admin', 'Faculty')
def mark_update(request, pk):
    mark = get_object_or_404(Mark, pk=pk)
    form = MarkForm(request.POST or None, instance=mark)
    if form.is_valid():
        form.save()
        return redirect('mark_list')
    return render(request, 'students/mark_form.html', {'form': form, 'title': 'Edit Marks'})


@login_required
@role_required('Admin')
def mark_delete(request, pk):
    mark = get_object_or_404(Mark, pk=pk)
    if request.method == 'POST':
        mark.delete()
        return redirect('mark_list')
    return render(request, 'students/mark_confirm_delete.html', {'mark': mark})

def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            messages.success(request, 'Account created successfully! Please log in.')
            return redirect('login')
    else:
        form = RegisterForm()

    return render(request, 'students/register.html', {'form': form})

def forgot_password_otp(request):
    if request.method == 'POST':
        identifier = request.POST.get('identifier', '').strip()

        # Look up user by Gmail/email first, then by Student phone number
        user = User.objects.filter(email__iexact=identifier).first()
        student_phone = None

        if not user:
            student = Student.objects.filter(phone=identifier).select_related('user').first()
            if student and student.user:
                user = student.user
                student_phone = student.phone

        if not user:
            messages.error(request, 'No account found with that email or mobile number.')
            return redirect('forgot_password_otp')

        # Generate and save a 6-digit OTP
        otp_code = PasswordResetOTP.generate_otp()
        PasswordResetOTP.objects.create(user=user, otp=otp_code)

        # Send via Gmail (if user entered an email) or SMS (if phone)
        if '@' in identifier or user.email:
            send_mail(
                subject='Password Reset OTP - Student Management System',
                message=f'Hello {user.username},\n\nYour password reset code is: {otp_code}\nThis code is valid for 10 minutes.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )

        if student_phone or ('@' not in identifier):
            # In local dev, print the SMS OTP to your VS Code terminal.
            # Later you can replace this line with Twilio or Fast2SMS API.
            print(f"\n[SMS OTP] To {identifier}: Your password reset code is {otp_code}\n")

        request.session['reset_user_id'] = user.id
        messages.success(request, 'A 6-digit OTP has been sent to your registered Gmail / mobile.')
        return redirect('verify_otp')

    return render(request, 'students/forgot_password_otp.html')


def verify_otp(request):
    user_id = request.session.get('reset_user_id')
    if not user_id:
        return redirect('forgot_password_otp')

    if request.method == 'POST':
        entered_otp = request.POST.get('otp', '').strip()
        otp_obj = PasswordResetOTP.objects.filter(
            user_id=user_id, otp=entered_otp, is_used=False
        ).order_by('-created_at').first()

        if otp_obj and otp_obj.is_valid():
            otp_obj.is_used = True
            otp_obj.save()
            request.session['otp_verified'] = True
            return redirect('reset_password_otp')

        messages.error(request, 'Invalid or expired OTP. Please try again.')

    return render(request, 'students/verify_otp.html')


def reset_password_otp(request):
    user_id = request.session.get('reset_user_id')
    if not user_id or not request.session.get('otp_verified'):
        return redirect('forgot_password_otp')

    if request.method == 'POST':
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if len(password) < 6:
            messages.error(request, 'Password must be at least 6 characters long.')
        elif password != confirm_password:
            messages.error(request, 'Passwords do not match.')
        else:
            user = User.objects.get(id=user_id)
            user.set_password(password)
            user.save()
            # Clear session flags
            request.session.pop('reset_user_id', None)
            request.session.pop('otp_verified', None)
            messages.success(request, 'Password reset successful! You can now log in.')
            return redirect('login')

    return render(request, 'students/reset_password_otp.html')