from django.contrib import messages
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Q

from accounts.decorators import admin_required
from accounts.forms import BoothForm, CommissionerForm
from accounts.models import Booth, ElectionCommissioner
from elections.forms import CandidateForm, CategoryForm, StudentForm, StudentImportForm
from elections.models import Candidate, Category, Student, Vote


# ---------------------------------------------------------------------------
# Admin home / dashboard
# ---------------------------------------------------------------------------
@admin_required
def admin_home(request):
    context = {
        'booth_count': Booth.objects.count(),
        'student_count': Student.objects.count(),
        'candidate_count': Candidate.objects.count(),
        'category_count': Category.objects.count(),
        'vote_count': Vote.objects.count(),
        'commissioner_exists': ElectionCommissioner.objects.exists(),
    }
    return render(request, 'admin_panel/dashboard.html', context)


# ---------------------------------------------------------------------------
# Booths
# ---------------------------------------------------------------------------
@admin_required
def booth_list(request):
    booths = Booth.objects.all()
    form = BoothForm()
    return render(request, 'admin_panel/booths.html', {'booths': booths, 'form': form})


@admin_required
def booth_create(request):
    if request.method == 'POST':
        form = BoothForm(request.POST)
        if form.is_valid():
            booth, username, password = Booth.create_with_credentials(
                name=form.cleaned_data['name'],
                location=form.cleaned_data['location'],
            )
            return render(request, 'admin_panel/credentials_shown.html', {
                'heading': f"Booth '{booth.name}' created",
                'username': username,
                'password': password,
                'back_url': 'admin_panel:booth_list',
            })
        messages.error(request, "Please correct the errors below.")
        return render(request, 'admin_panel/booths.html', {'booths': Booth.objects.all(), 'form': form})
    return redirect('admin_panel:booth_list')


@admin_required
def booth_toggle(request, booth_id):
    booth = get_object_or_404(Booth, id=booth_id)
    booth.is_active = not booth.is_active
    booth.save()
    messages.success(request, f"Booth '{booth.name}' is now {'active' if booth.is_active else 'inactive'}.")
    return redirect('admin_panel:booth_list')


@admin_required
def booth_regenerate(request, booth_id):
    booth = get_object_or_404(Booth, id=booth_id)
    username, password = booth.regenerate_credentials()
    return render(request, 'admin_panel/credentials_shown.html', {
        'heading': f"New credentials for booth '{booth.name}'",
        'username': username,
        'password': password,
        'back_url': 'admin_panel:booth_list',
    })


@admin_required
def booth_delete(request, booth_id):
    booth = get_object_or_404(Booth, id=booth_id)
    if request.method == 'POST':
        user = booth.user
        booth.delete()
        user.delete()
        messages.success(request, "Booth deleted.")
    return redirect('admin_panel:booth_list')


# ---------------------------------------------------------------------------
# Election Commissioner
# ---------------------------------------------------------------------------
@admin_required
def commissioner_view(request):
    commissioner = ElectionCommissioner.objects.first()
    form = CommissionerForm()
    return render(request, 'admin_panel/commissioner.html', {'commissioner': commissioner, 'form': form})


@admin_required
def commissioner_create(request):
    if ElectionCommissioner.objects.exists():
        messages.error(request, "An Election Commissioner account already exists. Regenerate its credentials instead.")
        return redirect('admin_panel:commissioner_view')

    if request.method == 'POST':
        form = CommissionerForm(request.POST)
        if form.is_valid():
            commissioner, username, password = ElectionCommissioner.create_with_credentials(
                full_name=form.cleaned_data['full_name']
            )
            return render(request, 'admin_panel/credentials_shown.html', {
                'heading': "Election Commissioner account created",
                'username': username,
                'password': password,
                'back_url': 'admin_panel:commissioner_view',
            })
    return redirect('admin_panel:commissioner_view')


@admin_required
def commissioner_regenerate(request):
    commissioner = get_object_or_404(ElectionCommissioner)
    username, password = commissioner.regenerate_credentials()
    return render(request, 'admin_panel/credentials_shown.html', {
        'heading': "New Election Commissioner credentials",
        'username': username,
        'password': password,
        'back_url': 'admin_panel:commissioner_view',
    })


# ---------------------------------------------------------------------------
# Categories
# ---------------------------------------------------------------------------
@admin_required
def category_list(request):
    categories = Category.objects.all()
    return render(request, 'admin_panel/categories.html', {'categories': categories})


@admin_required
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Category created.")
            return redirect('admin_panel:category_list')
    else:
        form = CategoryForm()
    return render(request, 'admin_panel/category_form.html', {'form': form, 'mode': 'Create'})


@admin_required
def category_edit(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Category updated.")
            return redirect('admin_panel:category_list')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'admin_panel/category_form.html', {'form': form, 'mode': 'Edit'})


@admin_required
def category_delete(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    if request.method == 'POST':
        category.delete()
        messages.success(request, "Category deleted.")
    return redirect('admin_panel:category_list')


# ---------------------------------------------------------------------------
# Students
# ---------------------------------------------------------------------------
@admin_required
def student_list(request):
    query = request.GET.get('q', '').strip()
    students = Student.objects.all().prefetch_related('categories')
    if query:
        students = students.filter(
            Q(name__icontains=query) | Q(student_id__icontains=query) |
            Q(student_class__icontains=query) | Q(house__icontains=query)
        )
    return render(request, 'admin_panel/students.html', {'students': students, 'query': query})


@admin_required
def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Student added.")
            return redirect('admin_panel:student_list')
    else:
        form = StudentForm()
    return render(request, 'admin_panel/student_form.html', {'form': form, 'mode': 'Add'})


@admin_required
def student_edit(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Student updated.")
            return redirect('admin_panel:student_list')
    else:
        form = StudentForm(instance=student)
    return render(request, 'admin_panel/student_form.html', {'form': form, 'mode': 'Edit'})


@admin_required
def student_delete(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    if request.method == 'POST':
        student.delete()
        messages.success(request, "Student deleted.")
    return redirect('admin_panel:student_list')


@admin_required
def student_import(request):
    from elections.utils import import_students_from_excel

    result = None
    if request.method == 'POST':
        form = StudentImportForm(request.POST, request.FILES)
        if form.is_valid():
            result = import_students_from_excel(request.FILES['excel_file'])
            if result.created or result.updated:
                messages.success(
                    request,
                    f"Import complete: {result.created} created, {result.updated} updated."
                )
    else:
        form = StudentImportForm()
    return render(request, 'admin_panel/student_import.html', {'form': form, 'result': result})


# ---------------------------------------------------------------------------
# Candidates
# ---------------------------------------------------------------------------
@admin_required
def candidate_list(request):
    candidates = Candidate.objects.select_related('category').all()
    return render(request, 'admin_panel/candidates.html', {'candidates': candidates})


@admin_required
def candidate_create(request):
    if request.method == 'POST':
        form = CandidateForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Candidate added.")
            return redirect('admin_panel:candidate_list')
    else:
        form = CandidateForm()
    return render(request, 'admin_panel/candidate_form.html', {'form': form, 'mode': 'Add'})


@admin_required
def candidate_edit(request, candidate_id):
    candidate = get_object_or_404(Candidate, id=candidate_id)
    if request.method == 'POST':
        form = CandidateForm(request.POST, request.FILES, instance=candidate)
        if form.is_valid():
            form.save()
            messages.success(request, "Candidate updated.")
            return redirect('admin_panel:candidate_list')
    else:
        form = CandidateForm(instance=candidate)
    return render(request, 'admin_panel/candidate_form.html', {'form': form, 'mode': 'Edit'})


@admin_required
def candidate_delete(request, candidate_id):
    candidate = get_object_or_404(Candidate, id=candidate_id)
    if request.method == 'POST':
        candidate.delete()
        messages.success(request, "Candidate deleted.")
    return redirect('admin_panel:candidate_list')
