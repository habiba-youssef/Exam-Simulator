#!/usr/bin/env python3
"""Reusable offline CSV exam launcher. Requires only Python 3.9+.

Run: python exam.py
Or:  python exam.py path/to/questions.csv
Keep exam.html and style.css beside this script. The default CSV is Question Bank/questions.csv.
"""
import argparse
import base64
import csv
import json
import mimetypes
import re
import shutil
import tempfile
import webbrowser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BANKS_DIR = BASE_DIR / "Question Bank"
HTML_TEMPLATE = BASE_DIR / "exam.html"
CSS_FILE = BASE_DIR / "style.css"


def load_images(value, csv_folder):
    """Optional pipe-separated image paths, resolved relative to the CSV.

    Image data URIs also work, allowing a fully self-contained CSV.
    """
    images = []
    for item in value.split('|'):
        item = item.strip()
        if not item:
            continue
        if re.fullmatch(r'data:image/(?:png|jpeg|gif|webp);base64,[A-Za-z0-9+/=]+', item):
            images.append(item)
            continue
        path = csv_folder / item
        if not path.is_file():
            parts = Path(item.replace('\\', '/')).parts
            if parts and parts[0] in ('images', 'exhibits'):
                alternative = csv_folder.joinpath('images' if parts[0] == 'exhibits' else 'exhibits', *parts[1:])
                if alternative.is_file():
                    path = alternative
        mime, _ = mimetypes.guess_type(str(path))
        if mime not in {'image/png', 'image/jpeg', 'image/gif', 'image/webp'}:
            raise ValueError(f'Unsupported exhibit image format: {item}')
        if not path.is_file():
            raise ValueError(f'Exhibit image not found: {path}')
        data = base64.b64encode(path.read_bytes()).decode('ascii')
        images.append(f'data:{mime};base64,{data}')
    return images


def cell(row, name):
    return (row.get(name) or '').strip()


def boolean(value, default=True):
    if not value:
        return default
    if value.lower() in ('yes', 'true', '1'):
        return True
    if value.lower() in ('no', 'false', '0'):
        return False
    raise ValueError(f'Expected Yes or No, got {value!r}.')


def load_cases(csv_folder):
    """Optional shared scenarios, one section per row in case_studies.csv."""
    path = csv_folder / 'case_studies.csv'
    cases = {}
    if not path.exists():
        return cases
    with path.open(encoding='utf-8-sig', newline='') as file:
        reader = csv.DictReader(file)
        if not {'Case ID', 'Title', 'Section', 'Content'}.issubset(reader.fieldnames or []):
            raise ValueError('case_studies.csv requires Case ID, Title, Section, Content.')
        for row in reader:
            if not any(str(v or '').strip() for v in row.values()):
                continue
            try:
                if None in row:
                    raise ValueError('Extra CSV fields; check quoting.')
                cid, title, section = (cell(row, x) for x in ('Case ID', 'Title', 'Section'))
                if not cid or not title or not section:
                    raise ValueError('Case ID, Title and Section cannot be empty.')
                case = cases.setdefault(cid, {'title': title, 'sections': []})
                if case['title'] != title:
                    raise ValueError(f'Inconsistent title for {cid}.')
                case['sections'].append({'title': section, 'content': cell(row, 'Content'),
                    'images': load_images(cell(row, 'Exhibit Images'), csv_folder)})
            except (ValueError, OSError) as exc:
                raise ValueError(f'case_studies.csv line {reader.line_num}: {exc}') from exc
    return cases


def parse_fields(row, kind):
    """Each dropdown/yes-no/matching field has its own options and correct index."""
    data = json.loads(cell(row, 'Answer Data'))
    if not isinstance(data, list) or not data:
        raise ValueError('Answer Data must be a nonempty JSON array of fields.')
    fields = []
    for field in data:
        if not isinstance(field, dict) or not isinstance(field.get('label'), str) or not field['label'].strip():
            raise ValueError('Every field requires a nonempty label.')
        choices = field.get('options', ['Yes', 'No'] if kind == 'yes_no' else None)
        if (not isinstance(choices, list) or len(choices) < 2 or
                any(not isinstance(x, str) or not x.strip() for x in choices) or len(set(choices)) != len(choices)):
            raise ValueError('Each field needs at least two distinct text options.')
        if kind == 'yes_no' and set(choices) != {'Yes', 'No'}:
            raise ValueError('yes_no fields must use Yes and No.')
        answer = field.get('correct')
        if answer not in choices:
            raise ValueError(f'Field correct answer must match an option: {answer!r}.')
        fields.append({'label': field['label'], 'options': choices, 'correct': answer})
    return fields


def load_questions(csv_path, cases=None):
    """Legacy MCQ CSVs work unchanged. New fields are optional."""
    csv_path = Path(csv_path)
    if cases is None:
        cases = load_cases(csv_path.parent)
    questions, ids = [], set()
    # Large JSON cells or embedded images may exceed the standard CSV field limit.
    csv.field_size_limit(32 * 1024 * 1024)
    with csv_path.open(encoding='utf-8-sig', newline='') as file:
        reader = csv.DictReader(file)
        headers = reader.fieldnames or []
        if 'Question' not in headers:
            raise ValueError('CSV must contain a Question column.')
        option_headers = sorted(h for h in headers if re.fullmatch(r'Option [A-Z]', h))
        for row in reader:
            if not any(str(v or '').strip() for v in row.values()):
                continue
            try:
                if None in row:
                    raise ValueError('Extra CSV fields; check quotation marks and commas.')
                question = cell(row, 'Question')
                if not question:
                    raise ValueError('Question is empty.')
                number = cell(row, 'Question Number')
                qid = int(number) if number else len(questions) + 1
                if qid in ids or qid < 1:
                    raise ValueError(f'Duplicate or invalid Question Number: {qid}')
                kind = cell(row, 'Question Type').lower().replace('-', '_')
                kind = {'drag_drop': 'sequence', 'drag_and_drop': 'sequence', 'hotspot': 'hotspot',
                        'true_false': 'yes_no', 'match': 'matching'}.get(kind, kind)
                cid = cell(row, 'Case ID')
                if cid and cid not in cases:
                    raise ValueError(f'Unknown Case ID {cid!r}; check case_studies.csv.')
                q = {'id': qid, 'question': question, 'caseId': cid,
                     'groupId': cell(row, 'Group ID'), 'topic': cell(row, 'Topic'),
                     'explanation': cell(row, 'Explanation'), 'sourcePage': cell(row, 'Source Page'),
                     'images': load_images(cell(row, 'Exhibit Images'), csv_path.parent),
                     'exhibitReference': cell(row, 'Exhibit Reference'),
                     'answerImages': load_images(cell(row, 'Answer Images'), csv_path.parent),
                     'reviewNote': cell(row, 'Review Note')}
                if kind == 'manual':
                    q.update(type='manual', options={}, correct=[], answerText=cell(row, 'Correct Answer Text'))
                elif kind in ('dropdown', 'yes_no', 'matching') or (kind == 'hotspot' and cell(row, 'Answer Data')):
                    q['fields'] = parse_fields(row, kind)
                    q['correct'] = [field['correct'] for field in q['fields']]
                    q['options'] = {}
                    q['type'] = kind
                else:
                    options = {h[-1]: cell(row, h) for h in option_headers if cell(row, h)}
                    if len(options) < 2:
                        raise ValueError('At least two nonempty Option columns required.')
                    key = re.sub(r'[\s,;|/]+', '', cell(row, 'Correct Answer').upper())
                    correct = list(key)
                    if not correct or len(set(correct)) != len(correct) or not set(correct).issubset(options):
                        raise ValueError(f'Correct Answer must contain distinct valid letters; got {key!r}.')
                    kind = kind or ('multiple' if len(correct) > 1 else 'single')
                    if kind not in ('single', 'multiple', 'sequence', 'hotspot'):
                        raise ValueError(f'Unsupported Question Type: {kind!r}.')
                    if kind == 'single' and len(correct) != 1:
                        raise ValueError('Single-answer question requires exactly one correct letter.')
                    if kind == 'multiple' and len(correct) < 2:
                        raise ValueError('Multiple-answer question requires two or more correct letters.')
                    q.update(type=kind, options=options, correct=correct)
                questions.append(q)
                ids.add(qid)
            except (ValueError, OSError, TypeError) as exc:
                raise ValueError(f'CSV row ending on line {reader.line_num}: {exc}') from exc
    if not questions:
        raise ValueError('The CSV contains no questions.')
    return questions


def json_for_script(value):
    """Safely insert CSV text into an HTML script without interpreting it as HTML."""
    return json.dumps(value, ensure_ascii=True).replace('<', '\\u003c')


def build_exam(csv_path, title=None):
    """Combine the CSV data and reusable HTML; return the generated HTML."""
    csv.field_size_limit(32 * 1024 * 1024)
    cases = load_cases(csv_path.parent)
    questions = load_questions(csv_path, cases)
    title = title or (csv_path.parent.name if csv_path.stem.lower() == 'questions' else csv_path.stem.replace('_', ' '))
    template = HTML_TEMPLATE.read_text(encoding='utf-8')
    # Single-pass replacement avoids treating question text as a template token.
    values = {'__QUESTION_BANK_JSON__': json_for_script(questions),
              '__EXAM_TITLE_JSON__': json_for_script(title),
              '__CASE_STUDIES_JSON__': json_for_script(cases)}
    html = re.sub(r'__QUESTION_BANK_JSON__|__EXAM_TITLE_JSON__|__CASE_STUDIES_JSON__', lambda m: values[m.group()], template)
    return html, len(questions)


def choose_csv(selection=None):
    """Load Question Bank/questions.csv by default, or an explicit CSV path."""
    if not selection:
        csv_path = BANKS_DIR / 'questions.csv'
        if not csv_path.is_file():
            raise ValueError(f'Question bank CSV not found: {csv_path}')
        return csv_path

    path = Path(selection).expanduser()
    for candidate in (path, BANKS_DIR / path, BASE_DIR / path):
        if candidate.is_dir() and (candidate / 'questions.csv').is_file():
            return candidate / 'questions.csv'
        if candidate.is_file() and candidate.suffix.lower() == '.csv':
            return candidate
    raise ValueError(f'Exam not found: {selection}. Supply a folder or CSV path.')


def main():
    parser = argparse.ArgumentParser(description='Launch an offline practice exam from Question Bank/questions.csv.')
    parser.add_argument('exam', nargs='?', help='Optional folder or CSV path (default: Question Bank/questions.csv)')
    parser.add_argument('--title', help='Optional exam display title')
    parser.add_argument('--no-browser', action='store_true', help='Generate page without opening a tab')
    args = parser.parse_args()
    try:
        csv_path = choose_csv(args.exam)
        html, count = build_exam(csv_path.resolve(), args.title)
        folder = Path(tempfile.mkdtemp(prefix='practice_exam_'))
        page = folder / 'practice_exam.html'
        # The HTML is generated in a temporary folder, so copy its stylesheet there.
        shutil.copyfile(CSS_FILE, folder / 'style.css')
        page.write_text(html, encoding='utf-8')
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f'Could not launch exam: {exc}\n')
    print(f'Loaded {count} questions from {csv_path}.')
    print(f'Exam URL: {page.as_uri()}')
    if not args.no_browser and not webbrowser.open(page.as_uri(), new=2):
        print('Copy the URL above into your browser.')


if __name__ == '__main__':
    main()
