from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import booth_required
from elections.models import Candidate, Student, Vote, VotingSession


@booth_required
def entry(request):
    """
    Student types their Student ID at the booth.

    The student must already have been authenticated by the Election
    Commissioner (from the Commissioner's own screen) BEFORE arriving
    here. If so, they go straight to voting - no waiting, no polling.
    If not, they're told to see the Commissioner first.
    """
    error = None
    if request.method == 'POST':
        student_id = request.POST.get('student_id', '').strip()
        student = Student.objects.filter(student_id__iexact=student_id).first()

        if not student:
            error = "Student ID not found. Please check and try again."
        elif student.has_voted_all():
            error = f"{student.name} has already voted in all eligible categories. Thank you!"
        else:
            session = VotingSession.objects.filter(student=student, status=VotingSession.ACTIVE).first()
            if not session:
                error = "This student hasn't been authenticated yet. Please visit the Election Commissioner first."
            else:
                if session.booth and session.booth != request.user.booth:
                    messages.info(request, f"{student.name} was previously checked in at '{session.booth.name}'. Continuing here.")
                session.booth = request.user.booth
                session.save()
                return redirect('booth:vote', session_id=session.id)

    return render(request, 'booth/student_id_entry.html', {'error': error, 'booth': request.user.booth})


@booth_required
def vote(request, session_id):
    """
    Show one remaining category - that's both available at THIS booth and
    not yet voted - at a time, as large tappable candidate cards.
    """
    session = get_object_or_404(VotingSession, id=session_id, booth=request.user.booth, status=VotingSession.ACTIVE)
    student = session.student
    booth = session.booth

    remaining_here = list(student.remaining_categories(booth=booth))

    if not remaining_here:
        if student.has_voted_all():
            session.status = VotingSession.CLOSED
            session.closed_at = timezone.now()
            session.save()
            return redirect('booth:done', session_id=session.id)
        # Nothing left to vote on at THIS booth, but categories remain elsewhere.
        # Keep the session ACTIVE so the student can check in at the right
        # booth later without needing to be re-authenticated.
        remaining_elsewhere = student.remaining_categories()
        return render(request, 'booth/no_categories_here.html', {
            'student': student, 'booth': booth, 'remaining_elsewhere': remaining_elsewhere,
        })

    category = remaining_here[0]
    candidates = Candidate.objects.filter(category=category, is_active=True)

    all_eligible_here = [c for c in student.categories.filter(is_active=True) if c.available_at(booth)]
    total_here = len(all_eligible_here)
    completed_here = total_here - len(remaining_here)

    error = None
    if request.method == 'POST':
        candidate_id = request.POST.get('candidate_id')
        candidate = candidates.filter(id=candidate_id).first()
        if not candidate:
            error = "Please select a candidate before submitting."
        else:
            # unique_together(student, category) guarantees only one vote per category
            Vote.objects.get_or_create(
                student=student, category=category,
                defaults={'candidate': candidate, 'booth': booth},
            )
            return redirect('booth:vote', session_id=session.id)

    return render(request, 'booth/voting.html', {
        'session': session,
        'student': student,
        'category': category,
        'candidates': candidates,
        'completed': completed_here,
        'total_categories': total_here,
        'error': error,
    })


@booth_required
def done(request, session_id):
    session = get_object_or_404(VotingSession, id=session_id, status=VotingSession.CLOSED)
    return render(request, 'booth/thank_you.html', {'student': session.student})