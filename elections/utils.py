"""
Helpers for bulk-importing students from an Excel (.xlsx) workbook.

Expected header row (case-insensitive, any column order):
    Student ID | Name | Class | House | Categories

"Categories" should contain comma-separated category names that already
exist in the system, e.g.  "School Captain, House Captain"
"""
import openpyxl

from elections.models import Category, Student

REQUIRED_HEADERS = ['student id', 'name', 'class', 'house', 'categories']


class ImportResult:
    def __init__(self):
        self.created = 0
        self.updated = 0
        self.errors = []  # list of (row_number, message)

    @property
    def total_processed(self):
        return self.created + self.updated


def import_students_from_excel(file_obj):
    """Parse the uploaded file and create/update Student records.
    Returns an ImportResult. Does not raise on row-level errors; those are
    collected in result.errors so the admin can fix and re-import."""
    result = ImportResult()

    try:
        workbook = openpyxl.load_workbook(file_obj, data_only=True)
    except Exception as exc:  # noqa: BLE001 - surfaced to the user as a friendly message
        result.errors.append((0, f"Could not read the Excel file: {exc}"))
        return result

    sheet = workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    if not rows:
        result.errors.append((0, "The Excel sheet is empty."))
        return result

    header = [str(cell).strip().lower() if cell is not None else '' for cell in rows[0]]
    col_index = {}
    for required in REQUIRED_HEADERS:
        if required not in header:
            result.errors.append((0, f"Missing required column: '{required.title()}'"))
        else:
            col_index[required] = header.index(required)

    if result.errors:
        return result

    category_cache = {c.name.strip().lower(): c for c in Category.objects.all()}

    for row_number, row in enumerate(rows[1:], start=2):
        if row is None or all(cell in (None, '') for cell in row):
            continue  # skip blank rows

        try:
            student_id = str(row[col_index['student id']]).strip()
            name = str(row[col_index['name']]).strip()
            student_class = str(row[col_index['class']] or '').strip()
            house = str(row[col_index['house']] or '').strip()
            categories_raw = str(row[col_index['categories']] or '').strip()
        except Exception as exc:  # noqa: BLE001
            result.errors.append((row_number, f"Could not read row: {exc}"))
            continue

        if not student_id or not name:
            result.errors.append((row_number, "Student ID and Name are required."))
            continue

        category_names = [c.strip() for c in categories_raw.split(',') if c.strip()]
        matched_categories = []
        unmatched = []
        for cname in category_names:
            cat = category_cache.get(cname.lower())
            if cat:
                matched_categories.append(cat)
            else:
                unmatched.append(cname)

        if unmatched:
            result.errors.append((
                row_number,
                f"Unknown category name(s): {', '.join(unmatched)}. "
                f"Create these categories first or fix the spelling.",
            ))
            continue

        student, created = Student.objects.update_or_create(
            student_id=student_id,
            defaults={'name': name, 'student_class': student_class, 'house': house},
        )
        student.categories.set(matched_categories)

        if created:
            result.created += 1
        else:
            result.updated += 1

    return result
