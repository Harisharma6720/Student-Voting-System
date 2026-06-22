from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import commissioner_required
from elections.models import Student, VotingSession


@commissioner_required
def panel(request):
    """
    The Commissioner's main screen: type a Student ID, verify the student
    in person, and authenticate them. Authentication happens here, BEFORE
    the student goes to any booth - once authenticated, they can check in
    at whichever booth they like.
    """
    error = None
    if request.method == 'POST':
        student_id = request.POST.get('student_id', '').strip()
        student = Student.objects.filter(student_id__iexact=student_id).first()

        if not student:
            error = "Student ID not found. Please check and try again."
        elif student.has_voted_all():
            error = f"{student.name} has already voted in all eligible categories."
        elif student.has_active_session():
            error = f"{student.name} is already authenticated and waiting to vote."
        elif not student.categories.filter(is_active=True).exists():
            error = "This student is not assigned to any active voting category."
        else:
            VotingSession.objects.create(
                student=student,
                status=VotingSession.ACTIVE,
                authenticated_by_username=request.user.username,
            )
            messages.success(request, f"{student.name} ({student.student_id}) is authenticated. They may now vote at any booth.")
            return redirect('commissioner:panel')

    waiting = VotingSession.objects.filter(status=VotingSession.ACTIVE, booth__isnull=True).select_related('student')
    voting_now = VotingSession.objects.filter(status=VotingSession.ACTIVE, booth__isnull=False).select_related('student', 'booth')
    recent = VotingSession.objects.exclude(status=VotingSession.ACTIVE).select_related('student', 'booth')[:15]

    return render(request, 'commissioner/panel.html', {
        'error': error, 'waiting': waiting, 'voting_now': voting_now, 'recent': recent,
    })


@commissioner_required
def active_json(request):
    """Polled by commissioner/panel.html JavaScript to refresh the live lists."""
    waiting = VotingSession.objects.filter(status=VotingSession.ACTIVE, booth__isnull=True).select_related('student')
    voting_now = VotingSession.objects.filter(status=VotingSession.ACTIVE, booth__isnull=False).select_related('student', 'booth')

    def serialize(qs, include_booth=False):
        out = []
        for s in qs:
            row = {
                'id': s.id,
                'student_id': s.student.student_id,
                'student_name': s.student.name,
                'student_class': s.student.student_class,
                'authenticated_at': s.authenticated_at.strftime('%H:%M:%S'),
            }
            if include_booth:
                row['booth_name'] = s.booth.name
            out.append(row)
        return out

    return JsonResponse({
        'waiting': serialize(waiting),
        'voting_now': serialize(voting_now, include_booth=True),
    })


@commissioner_required
def revoke(request, session_id):
    """Cancel a mistaken authentication (e.g. wrong Student ID typed)."""
    session = get_object_or_404(VotingSession, id=session_id, status=VotingSession.ACTIVE)
    if request.method == 'POST':
        session.status = VotingSession.REVOKED
        session.closed_at = timezone.now()
        session.save()
        messages.info(request, f"Authentication for {session.student.name} revoked.")
    return redirect('commissioner:panel')