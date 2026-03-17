from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('users.urls')),
    path('admin-panel/', include('admin_app.urls')),
    path('faculty/', include('faculty.urls')),
    path('student/', include('student.urls')),
    path('ai/', include('ai_features.urls')),
]
