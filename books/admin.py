from django.contrib import admin
from .models import Category, Book, Thread, Comment

admin.site.register([Category, Book, Thread, Comment])
