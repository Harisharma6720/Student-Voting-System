from django import forms

from elections.models import Candidate, Category, Student


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description', 'booths', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. School Captain'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'booths': forms.CheckboxSelectMultiple(),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['student_id', 'name', 'student_class', 'house', 'categories']
        widgets = {
            'student_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. STU2026-014'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'student_class': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Grade 8 - A'}),
            'house': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Red House'}),
            'categories': forms.CheckboxSelectMultiple(),
        }


class StudentImportForm(forms.Form):
    excel_file = forms.FileField(
        label="Excel file (.xlsx)",
        widget=forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.xlsx'}),
        help_text="Columns required: Student ID, Name, Class, House, Categories "
                  "(comma-separated category names matching existing categories).",
    )


class CandidateForm(forms.ModelForm):
    class Meta:
        model = Candidate
        fields = ['name', 'category', 'student_class', 'photo', 'symbol', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'student_class': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Grade 10 - B'}),
            'photo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'symbol': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }