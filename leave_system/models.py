from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):

    USER_TYPES = (
        ('Admin', 'Admin'),
        ('Staff', 'Staff'),
        ('Student', 'Student'),
    )

    GENDER_CHOICES = (
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    )

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES
    )

    address = models.TextField()

    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        blank=True,
        null=True
    )

    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPES
    )

    def __str__(self):
        return self.user.username


class Student(models.Model):

    student_id = models.CharField(
        max_length=20,
        unique=True
    )

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    course_id = models.CharField(
        max_length=20
    )

    session_id = models.CharField(
        max_length=20
    )

    enrollment_details = models.TextField()

    def __str__(self):
        return self.student_id


class Staff(models.Model):

    staff_id = models.CharField(
        max_length=20,
        unique=True
    )

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    course_assigned = models.CharField(
        max_length=200
    )

    subjects_assigned = models.TextField()

    def __str__(self):
        return self.staff_id


class LeaveRequest(models.Model):

    LEAVE_TYPES = (
        ('Casual Leave', 'Casual Leave'),
        ('Medical Leave', 'Medical Leave'),
        ('Emergency Leave', 'Emergency Leave'),
        ('Other', 'Other'),
    )

    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    leave_type = models.CharField(
        max_length=30,
        choices=LEAVE_TYPES
    )

    from_date = models.DateField()

    to_date = models.DateField()

    reason = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    applied_date = models.DateTimeField(
        auto_now_add=True
    )

    admin_remarks = models.TextField(
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.status}"