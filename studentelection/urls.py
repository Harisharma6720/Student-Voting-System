from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('django-admin/', admin.site.urls),

    # Role selection + login/logout for Main Admin, Election Commissioner, Booths
    path('', include('accounts.urls')),

    # Main Administrator management panel (booths, students, candidates, categories)
    path('admin-panel/', include('elections.urls', namespace='admin_panel')),

    # Booth voting flow + Election Commissioner authentication queue
    path('booth/', include('voting.urls_booth', namespace='booth')),
    path('commissioner/', include('voting.urls_commissioner', namespace='commissioner')),

    # Live results dashboard
    path('dashboard/', include('dashboard.urls', namespace='dashboard')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
