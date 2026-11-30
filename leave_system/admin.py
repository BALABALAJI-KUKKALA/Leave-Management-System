from django.contrib import admin

from .models import (
    UserProfile,
    Student,
    Staff,
    LeaveRequest
)


admin.site.register(UserProfile)
admin.site.register(Student)
admin.site.register(Staff)
admin.site.register(LeaveRequest)