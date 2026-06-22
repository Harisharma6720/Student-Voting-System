from django.contrib import admin

from elections.models import Candidate, Category, Student, Vote, VotingSession


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'created_at')
    search_fields = ('name',)
    filter_horizontal = ('booths',)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'name', 'student_class', 'house')
    search_fields = ('student_id', 'name', 'student_class', 'house')
    filter_horizontal = ('categories',)


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'student_class', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('name',)


@admin.register(VotingSession)
class VotingSessionAdmin(admin.ModelAdmin):
    list_display = ('student', 'booth', 'status', 'authenticated_at', 'closed_at', 'authenticated_by_username')
    list_filter = ('status', 'booth')


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ('student', 'category', 'candidate', 'booth', 'voted_at')
    list_filter = ('category', 'booth')
    search_fields = ('student__student_id', 'student__name')