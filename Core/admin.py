from django.contrib import admin
from .models import PasswordReset, Profile

admin.site.register(PasswordReset)
admin.site.register(Profile)