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
        mime, _ = mimetypes.guess_type(str(path))
        if mime not in {'image/png', 'image/jpeg', 'image/gif', 'image/webp'}:
            raise ValueError(f'Unsupported exhibit image format: {item}')
        if not path.is_file():
            raise ValueError(f'Exhibit image not found: {path}')
        data = base64.b64encode(path.read_bytes()).decode('ascii')
        images.append(f'data:{mime};base64,{data}')
    return images


def load_questions(csv_path):
    """Read the CSV, validate each row and return a list of questions."""
    questions = []
    ids = set()
    with csv_path.open(encoding='utf-8-sig', newline='') as file:
        reader = csv.DictReader(file)
        # Accept extra columns, including Option E, Option F, etc.
        headers = reader.fieldnames or []
        required = {'Question', 'Correct Answer'}
        if not required.issubset(headers):
            raise ValueError('CSV must contain Question and Correct Answer columns.')
        option_headers = sorted(h for h in headers if re.fullmatch(r'Option [A-Z]', h))
        if len(option_headers) < 2:
            raise ValueError('CSV must have at least Option A and Option B columns (or other lettered options).')
        for row in reader:
            if not any(str(v or '').strip() for v in row.values()):
                continue
            try:
                if None in row:
                    raise ValueError('Extra CSV fields; check quotation marks and commas.')
                question = (row.get('Question') or '').strip()
                if not question:
                    raise ValueError('Question is empty.')
                number = (row.get('Question Number') or '').strip()
                qid = int(number) if number else len(questions) + 1
                if qid in ids or qid < 1:
                    raise ValueError(f'Duplicate or invalid Question Number: {qid}')
                options = {h[-1]: row[h].strip() for h in option_headers if (row.get(h) or '').strip()}
                if len(options) < 2:
                    raise ValueError('At least two non-empty options are required.')
                # Accept C, A,D, AD, A;D, A | D, etc.
                key = re.sub(r'[\s,;|/]+', '', (row.get('Correct Answer') or '').upper())
                correct = list(dict.fromkeys(key))
                if not correct or not set(correct).issubset(options):
                    raise ValueError(f'Correct Answer must contain valid option letters; got {key!r}.')
                images = load_images(row.get('Exhibit Images') or '', csv_path.parent)
                questions.append({'id': qid, 'question': question, 'options': options,
                                  'correct': correct, 'images': images,
                                  'exhibitReference': (row.get('Exhibit Reference') or '').strip()})
                ids.add(qid)
            except (ValueError, OSError) as exc:
                raise ValueError(f'CSV row ending on line {reader.line_num}: {exc}') from exc
    if not questions:
        raise ValueError('The CSV contains no questions.')
    return questions


def json_for_script(value):
    """Safely insert CSV text into an HTML script without interpreting it as HTML."""
    return json.dumps(value, ensure_ascii=True).replace('<', '\\u003c')


def build_exam(csv_path, title=None):
    """Combine the CSV data and reusable HTML; return the generated HTML."""
    questions = load_questions(csv_path)
    title = title or (csv_path.parent.name if csv_path.stem.lower() == 'questions' else csv_path.stem.replace('_', ' '))
    template = HTML_TEMPLATE.read_text(encoding='utf-8')
    # Single-pass replacement avoids treating question text as a template token.
    values = {'__QUESTION_BANK_JSON__': json_for_script(questions),
              '__EXAM_TITLE_JSON__': json_for_script(title)}
    html = re.sub(r'__QUESTION_BANK_JSON__|__EXAM_TITLE_JSON__', lambda m: values[m.group()], template)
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
    if not webbrowser.open(page.as_uri(), new=2):
        print('Copy the URL above into your browser.')


if __name__ == '__main__':
    main()
