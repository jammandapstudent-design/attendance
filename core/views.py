from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from .forms import AttendanceRecordForm, UserRegistrationForm
from .models import AttendanceRecord


def home(request):
    return render(request, 'core/home.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your account has been created.')
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'core/register.html', {'form': form})


@login_required
def dashboard(request):
    attendance_summary = {
        'present': request.user.attendance_records.filter(status='present').count(),
        'absent': request.user.attendance_records.filter(status='absent').count(),
        'late': request.user.attendance_records.filter(status='late').count(),
        'on_leave': request.user.attendance_records.filter(status='on_leave').count(),
    }
    latest_records = request.user.attendance_records.all()[:5]
    return render(request, 'core/dashboard.html', {
        'attendance_summary': attendance_summary,
        'latest_records': latest_records,
    })


@login_required
def attendance_list(request):
    records = request.user.attendance_records.all()
    return render(request, 'core/attendance_list.html', {
        'records': records,
    })


@login_required
def attendance_new(request):
    if request.method == 'POST':
        form = AttendanceRecordForm(request.POST)
        if form.is_valid():
            attendance = form.save(commit=False)
            attendance.user = request.user
            attendance.save()
            messages.success(request, 'Attendance record saved successfully.')
            return redirect('attendance_list')
    else:
        form = AttendanceRecordForm()
    return render(request, 'core/attendance_form.html', {'form': form})
