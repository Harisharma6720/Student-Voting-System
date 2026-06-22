from django.contrib import admin

from accounts.models import Booth, ElectionCommissioner


@admin.register(Booth)
class BoothAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'location')


@admin.register(ElectionCommissioner)
class ElectionCommissionerAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'is_active', 'created_at')
