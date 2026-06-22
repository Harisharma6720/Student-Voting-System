from django.db import models
from django.db.models import Q

from accounts.models import Booth


class Category(models.Model):
    """An election category / position, e.g. School Captain, Vice Captain,
    House Captain.

    `booths` controls WHERE this category can be voted on. If left empty,
    the category is available at every booth. If one or more booths are
    selected, the category is only shown to students standing at one of
    those booths (e.g. a "House Captain - Red House" category can be
    restricted to the booth physically located in that house's block).
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    booths = models.ManyToManyField(
        Booth, related_name='categories', blank=True,
        help_text="Booths where this category can be voted on. Leave empty to allow it at every booth.",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name

    def available_at(self, booth):
        """True if this category can be voted on at the given booth."""
        if not self.booths.exists():
            return True  # unrestricted = available everywhere
        return self.booths.filter(id=booth.id).exists()

    def booth_names(self):
        names = list(self.booths.values_list('name', flat=True))
        return ", ".join(names) if names else "All booths"


class Student(models.Model):
    """A student who is eligible to vote in one or more categories."""
    student_id = models.CharField(max_length=30, unique=True, help_text="Unique school ID used to check in.")
    name = models.CharField(max_length=150)
    student_class = models.CharField(max_length=50, verbose_name="Class")
    house = models.CharField(max_length=50, blank=True)
    categories = models.ManyToManyField(Category, related_name='eligible_students', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.student_id})"

    def remaining_categories(self, booth=None):
        """Categories this student is eligible for but hasn't voted in yet.
        Pass `booth` to additionally restrict to categories votable at that
        specific booth; omit it to get the full system-wide remaining list
        (used to decide whether the student is completely finished)."""
        voted_category_ids = self.votes.values_list('category_id', flat=True)
        qs = self.categories.filter(is_active=True).exclude(id__in=voted_category_ids)
        if booth is not None:
            qs = qs.filter(Q(booths__isnull=True) | Q(booths=booth)).distinct()
        return qs

    def has_voted_all(self):
        return not self.remaining_categories().exists()

    def has_active_session(self):
        return self.sessions.filter(status=VotingSession.ACTIVE).exists()


class Candidate(models.Model):
    """A candidate contesting in a specific category."""
    name = models.CharField(max_length=150)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='candidates')
    photo = models.ImageField(upload_to='candidates/photos/', blank=True, null=True)
    symbol = models.ImageField(upload_to='candidates/symbols/', blank=True, null=True)
    student_class = models.CharField(max_length=50, blank=True, verbose_name="Class")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['category__name', 'name']

    def __str__(self):
        return f"{self.name} - {self.category.name}"


class VotingSession(models.Model):
    """
    Tracks a student's authentication and voting progress.

    NEW FLOW: the Election Commissioner authenticates a student directly
    (by typing their Student ID) BEFORE the student goes to any booth.
    `booth` starts out empty and is only filled in once the student
    actually checks in somewhere to vote - and gets reassigned if they
    check in at a different booth later (e.g. to vote in a category only
    available there). Only one ACTIVE session is allowed per student at a
    time, which is what prevents double authentication / double voting.
    """
    ACTIVE = 'ACTIVE'      # authenticated by the Commissioner; voting in progress or not yet started
    CLOSED = 'CLOSED'      # student has voted in every eligible category
    REVOKED = 'REVOKED'    # Commissioner cancelled this authentication (e.g. wrong ID)
    STATUS_CHOICES = [
        (ACTIVE, 'Authenticated'),
        (CLOSED, 'Completed'),
        (REVOKED, 'Revoked'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='sessions')
    booth = models.ForeignKey(Booth, on_delete=models.SET_NULL, null=True, blank=True, related_name='sessions')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=ACTIVE)
    authenticated_at = models.DateTimeField(auto_now_add=True)
    authenticated_by_username = models.CharField(max_length=150, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-authenticated_at']

    def __str__(self):
        booth_label = self.booth.name if self.booth else "not checked in yet"
        return f"{self.student.student_id} @ {booth_label} [{self.status}]"


class Vote(models.Model):
    """
    One vote = one student's choice of candidate in one category.
    The unique_together constraint is the database-level guarantee that a
    student can never cast more than one vote per category (and therefore
    never vote twice overall for the same position) - this holds true no
    matter which booth(s) they pass through.
    """
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='votes')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='votes')
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='votes')
    booth = models.ForeignKey(Booth, on_delete=models.SET_NULL, null=True, related_name='votes')
    voted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'category')
        ordering = ['-voted_at']

    def __str__(self):
        return f"{self.student.student_id} -> {self.candidate.name} ({self.category.name})"