from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import render

from accounts.decorators import admin_required
from accounts.models import Booth
from elections.models import Candidate, Category, Student, Vote


def _gather_dashboard_data():
    """Builds the full dashboard payload once, used by both the initial
    page render (live) and the polling endpoint (data_json), so the two
    never drift apart."""
    total_students = Student.objects.count()
    students_who_voted = Student.objects.filter(votes__isnull=False).distinct().count()
    turnout_pct = round((students_who_voted / total_students) * 100, 1) if total_students else 0

    categories_qs = Category.objects.annotate(vote_count=Count('votes')).order_by('name')

    category_data = []
    candidate_data = []  # flat list, kept for the existing candidate-wise bar chart

    for cat in categories_qs:
        eligible = cat.eligible_students.count()

        cat_candidates_list = list(
            Candidate.objects.filter(category=cat, is_active=True)
            .annotate(vote_count=Count('votes'))
            .order_by('-vote_count', 'name')
        )
        leading_votes = cat_candidates_list[0].vote_count if cat_candidates_list else 0

        cat_candidates = []
        for c in cat_candidates_list:
            is_leading = c.vote_count == leading_votes and c.vote_count > 0
            cat_candidates.append({
                'id': c.id,
                'name': c.name,
                'vote_count': c.vote_count,
                'is_leading': is_leading,
                'pct_of_category': round((c.vote_count / cat.vote_count) * 100, 1) if cat.vote_count else 0,
            })
            candidate_data.append({'name': c.name, 'category': cat.name, 'vote_count': c.vote_count})

        category_data.append({
            'id': cat.id,
            'name': cat.name,
            'vote_count': cat.vote_count,
            'eligible': eligible,
            'turnout_pct': round((cat.vote_count / eligible) * 100, 1) if eligible else 0,
            'candidates': cat_candidates,
        })

    booth_data = [{
        'name': b.name,
        'votes_cast': Vote.objects.filter(booth=b).count(),
    } for b in Booth.objects.all()]

    return {
        'total_votes': Vote.objects.count(),
        'total_students': total_students,
        'students_who_voted': students_who_voted,
        'turnout_pct': turnout_pct,
        'categories': category_data,
        'candidates': candidate_data,
        'booths': booth_data,
    }


@admin_required
def live(request):
    data = _gather_dashboard_data()
    return render(request, 'dashboard/live.html', {'data': data})


@admin_required
def data_json(request):
    return JsonResponse(_gather_dashboard_data())