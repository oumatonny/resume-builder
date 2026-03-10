from django.contrib import admin
from .models import *

# Register your models here.
admin.site.site_header = "Chisne Admin"
admin.site.site_title = "Chisne Admin Portal"
admin.site.index_title = "Welcome to Chisne Admin Portal"


admin.site.register(Resume)
