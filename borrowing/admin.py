from django.contrib import admin
from .models import Equipment, BorrowRecord

admin.site.register(Equipment)
admin.site.register(BorrowRecord)