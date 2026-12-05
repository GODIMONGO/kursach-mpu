from django.contrib import admin
from forum.models import Category, Post, Topic

admin.site.register(Category)
admin.site.register(Topic)
admin.site.register(Post)
