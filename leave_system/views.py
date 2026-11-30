from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from .models import UserProfile, LeaveRequest, Student, Staff
from datetime import datetime

from django.contrib.auth.decorators import login_required
from .models import (
    UserProfile,
    Student,
    Staff,
    LeaveRequest
)

def home(request):
    return render(request, 'home.html')


def register(request):

    if request.method == 'POST':

        # Common user details
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        gender = request.POST.get('gender')
        address = request.POST.get('address')
        user_type = request.POST.get('user_type')
        profile_picture = request.FILES.get('profile_picture')


        # Check passwords
        if password != confirm_password:

            return render(request, 'register.html', {
                'error': 'Passwords do not match.'
            })


        # Check username
        if User.objects.filter(username=username).exists():

            return render(request, 'register.html', {
                'error': 'Username already exists.'
            })


        # Check email
        if User.objects.filter(email=email).exists():

            return render(request, 'register.html', {
                'error': 'Email already exists.'
            })


        # Check profile picture
        if profile_picture:

            if not profile_picture.content_type.startswith('image/'):

                return render(request, 'register.html', {
                    'error': 'Please upload a valid image file.'
                })


            if profile_picture.size > 2 * 1024 * 1024:

                return render(request, 'register.html', {
                    'error': 'Profile picture must be less than 2 MB.'
                })


        # Create Django User
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )


        # Create User Profile
        UserProfile.objects.create(
            user=user,
            gender=gender,
            address=address,
            profile_picture=profile_picture,
            user_type=user_type
        )


        # Student registration
        if user_type == 'Student':

            course_id = request.POST.get('course_id')
            session_id = request.POST.get('session_id')
            enrollment_details = request.POST.get(
                'enrollment_details'
            )


            Student.objects.create(
                student_id=username,
                user=user,
                course_id=course_id,
                session_id=session_id,
                enrollment_details=enrollment_details
            )


        # Staff registration
        elif user_type == 'Staff':

            course_assigned = request.POST.get(
                'course_assigned'
            )

            subjects_assigned = request.POST.get(
                'subjects_assigned'
            )


            Staff.objects.create(
                staff_id=username,
                user=user,
                course_assigned=course_assigned,
                subjects_assigned=subjects_assigned
            )


        # Registration successful
        return redirect('login')


    return render(request, 'register.html')

from django.contrib.auth import authenticate, login, logout

def user_login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            if user.is_staff:
                return redirect('admin_dashboard')

            profile = UserProfile.objects.get(user=user)

            if profile.user_type == 'Student':
                return redirect('dashboard')

            elif profile.user_type == 'Staff':
                return redirect('dashboard')

            return redirect('dashboard')

        return render(request, 'login.html', {
            'error': 'Invalid username or password'
        })

    return render(request, 'login.html')

def dashboard(request):

    profile = UserProfile.objects.get(user=request.user)

    leaves = LeaveRequest.objects.filter(
        user=request.user,
        status='Approved'
    )

    approved_days = 0

    for leave in leaves:
        approved_days += (leave.to_date - leave.from_date).days + 1

    total_leave_days = 20
    remaining_leave_days = total_leave_days - approved_days

    if profile.user_type == 'Student':

        student = Student.objects.get(user=request.user)

        return render(request, 'student_dashboard.html', {
            'profile': profile,
            'student': student,
            'total_leave_days': total_leave_days,
            'approved_days': approved_days,
            'remaining_leave_days': remaining_leave_days
        })

    elif profile.user_type == 'Staff':

        staff = Staff.objects.get(user=request.user)

        return render(request, 'staff_dashboard.html', {
            'profile': profile,
            'staff': staff,
            'total_leave_days': total_leave_days,
            'approved_days': approved_days,
            'remaining_leave_days': remaining_leave_days
        })

    return render(request, 'dashboard.html')

from django.contrib.auth import logout
def user_logout(request):
    logout(request)
    return redirect('home')

from datetime import datetime


@login_required
def apply_leave(request):

    if request.method == 'POST':

        leave_type = request.POST.get('leave_type')
        from_date = request.POST.get('from_date')
        to_date = request.POST.get('to_date')
        reason = request.POST.get('reason')

        from_date = datetime.strptime(from_date, '%Y-%m-%d').date()
        to_date = datetime.strptime(to_date, '%Y-%m-%d').date()

        if from_date > to_date:
            return render(request, 'apply_leave.html', {
                'error': 'To Date cannot be before From Date.'
            })

        requested_days = (to_date - from_date).days + 1

        approved_leaves = LeaveRequest.objects.filter(
            user=request.user,
            status='Approved'
        )

        approved_days = 0

        for leave in approved_leaves:
            approved_days += (
                leave.to_date - leave.from_date
            ).days + 1

        total_leave_days = 20

        remaining_leave_days = total_leave_days - approved_days

        if requested_days > remaining_leave_days:
            return render(request, 'apply_leave.html', {
                'error': f'You have only {remaining_leave_days} leave days remaining.'
            })
        existing_leave = LeaveRequest.objects.filter(
        user=request.user,
        from_date__lte=to_date,
        to_date__gte=from_date
        ).exists()

        if existing_leave:
            return render(request, 'apply_leave.html', {
                'error': 'You already have a leave request for these dates.'
            })

        LeaveRequest.objects.create(
            user=request.user,
            leave_type=leave_type,
            from_date=from_date,
            to_date=to_date,
            reason=reason
        )

        return redirect('my_leaves')

    return render(request, 'apply_leave.html')

from datetime import date


def my_leaves(request):

    leaves = LeaveRequest.objects.filter(
        user=request.user
    ).order_by('-applied_date')

    for leave in leaves:
        leave.duration = (leave.to_date - leave.from_date).days + 1

    return render(request, 'my_leaves.html', {
        'leaves': leaves
    })

from django.contrib.auth.decorators import login_required

@login_required
def admin_leaves(request):

    if not request.user.is_staff:
        return redirect('dashboard')

    leaves = LeaveRequest.objects.all().order_by('-applied_date')

    return render(request, 'admin_leaves.html', {
        'leaves': leaves
    })

@login_required
def update_leave_status(request, leave_id):

    if not request.user.is_staff:
        return redirect('dashboard')

    leave = LeaveRequest.objects.get(id=leave_id)

    if request.method == 'POST':

        status = request.POST.get('status')
        admin_remarks = request.POST.get('admin_remarks')

        if status not in ['Approved', 'Rejected']:
            return redirect('admin_leaves')

        if status == 'Approved':

            approved_leaves = LeaveRequest.objects.filter(
                user=leave.user,
                status='Approved'
            ).exclude(id=leave.id)

            approved_days = 0

            for item in approved_leaves:
                approved_days += (
                    item.to_date - item.from_date
                ).days + 1

            requested_days = (
                leave.to_date - leave.from_date
            ).days + 1

            total_leave_days = 20

            if approved_days + requested_days > total_leave_days:
                leave.status = 'Rejected'
                leave.admin_remarks = (
                    'Leave rejected because it exceeds '
                    'the available leave balance.'
                )
            else:
                leave.status = 'Approved'
                leave.admin_remarks = admin_remarks

        else:
            leave.status = 'Rejected'
            leave.admin_remarks = admin_remarks

        leave.save()

    return redirect('admin_leaves')

@login_required
def admin_dashboard(request):

    if not request.user.is_staff:
        return redirect('dashboard')

    total_leaves = LeaveRequest.objects.count()

    pending_leaves = LeaveRequest.objects.filter(
        status='Pending'
    ).count()

    approved_leaves = LeaveRequest.objects.filter(
        status='Approved'
    ).count()

    rejected_leaves = LeaveRequest.objects.filter(
        status='Rejected'
    ).count()

    return render(request, 'admin_dashboard.html', {
        'total_leaves': total_leaves,
        'pending_leaves': pending_leaves,
        'approved_leaves': approved_leaves,
        'rejected_leaves': rejected_leaves
    })

@login_required
def change_password(request):

    if request.method == 'POST':

        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        user = authenticate(
            username=request.user.username,
            password=current_password
        )

        if user is None:
            return render(request, 'change_password.html', {
                'error': 'Current password is incorrect'
            })

        if new_password != confirm_password:
            return render(request, 'change_password.html', {
                'error': 'New passwords do not match'
            })

        request.user.set_password(new_password)
        request.user.save()

        return render(request, 'change_password.html', {
            'message': 'Password changed successfully. Please login again.'
        })

    return render(request, 'change_password.html')

def forgot_password(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return render(request, 'forgot_password.html', {
                'error': 'Username does not exist.'
            })

        if new_password != confirm_password:
            return render(request, 'forgot_password.html', {
                'error': 'Passwords do not match.'
            })

        user.set_password(new_password)
        user.save()

        return render(request, 'forgot_password.html', {
            'message': 'Password reset successfully. Please login.'
        })

    return render(request, 'forgot_password.html')