# Exam Simulator — Case Studies + Questions

A reusable offline simulator for multiple-choice questions, case studies, connected scenarios and interactive answer formats. Questions and choices stay in source order.

## Creating a new Question Bank (instructions for an LLM)

The existing CSV files and images in `Question Bank` are demo content. Replace them with the questions, answers, case studies and exhibits from the exam document provided by the user. Keep `exam.py`, `exam.html` and `style.css` unchanged.

### Folder structure

```text
Question Bank/
├── questions.csv
├── case_studies.csv        # Only needed when questions use a Case ID
└── images/
    ├── cs01_network.png
    ├── q04_1.png
    └── q04_answer.png
```

### 1. questions.csv

Save as UTF-8 CSV, one question per row. Use these exact column names. Leave unused cells blank.

| Column | Description |
|---|---|
| `Question Number` | Unique positive question number. |
| `Question` | Complete question text and instructions. |
| `Option A`, `Option B`, `Option C`, `Option D` | Answer choices or actions, without letter prefixes. Extend through `Option Z` as needed. |
| `Correct Answer` | Correct option letters, e.g. `B`, `AD` or ordered `BCA`. |
| `Correct Answer Text` | Human-readable answer; used for manual questions. |
| `Exhibit Reference` | Optional exhibit reference. |
| `Exhibit Images` | Images shown before answering. |
| `Case ID` | Shared case identifier from `case_studies.csv`. |
| `Group ID` | Identifier shared by connected scenario questions. |
| `Topic` | Technical subject for filtering. |
| `Question Type` | Answer format (see below). |
| `Answer Data` | JSON for questions with multiple answer fields. |
| `Explanation` | Explanation displayed after revealing the answer. |
| `Source Page` | Source document page number. |
| `Answer Images` | Solution images shown only when answers are revealed or submitted. |
| `Review Note` | Missing information, corrections or conflicting answers. |

### 2. Question types and answer formats

| Question Type | How to store the answer |
|---|---|
| `single` | Option columns + one correct letter (`B`). |
| `multiple` | Option columns + two or more distinct correct letters (`AD`). |
| `sequence` | Option columns containing all actions, including distractors + correct letters in exact order (`BCA`). |
| `yes_no` | Answer Data JSON, one field per statement. |
| `dropdown` | Answer Data JSON, one field per dropdown. |
| `matching` | Same JSON format as dropdown, one field per match. |
| `hotspot` | Answer Data for selectable fields, or option columns + correct letters for selectable settings. |
| `manual` | Correct Answer Text and/or Answer Images, plus a Review Note explaining why automatic grading is not possible. |

For ordinary multiple-choice questions, Question Type can be blank; the app infers it from the correct letters. For JSON-based questions, leave Option and Correct Answer cells empty.

**Yes/No — Answer Data example:**

```json
[
  {"label": "The van is available.", "correct": "Yes"},
  {"label": "The bicycle can carry the package.", "correct": "No"}
]
```

**Dropdown, matching or field-based hotspot — Answer Data example:**

```json
[
  {"label": "Office", "options": ["North", "South"], "correct": "North"},
  {"label": "Time", "options": ["Morning", "Evening"], "correct": "Morning"}
]
```

Each field needs a label. Dropdown fields require at least two distinct text options, and the correct value must exactly match an option. Yes/No defaults to `Yes` and `No`. Use `json.dumps()` and a CSV writer to store the JSON in one correctly escaped cell.

Convert readable screenshot-based Yes/No, dropdown, matching and ordered-action questions into these formats. Do not use manual simply because the source uses an image. True coordinate-clicking hotspots are not supported; use selectable settings where possible. All parts must be correct for automatic credit; manual questions are self-marked separately.

### 3. case_studies.csv

Store shared scenario information once, using one row per section. Use the same Case ID and Title for every section of that case.

```csv
Case ID,Title,Section,Content,Exhibit Images
CS01,Delivery case,Overview,The team must deliver a package to the North office.,
CS01,Delivery case,Environment,A van and bicycle are available.,
CS01,Delivery case,Requirements,The package is too large for the bicycle.,
```

In `questions.csv`, assign `CS01` to the Case ID of every question referring to this scenario. Keep the questions and case sections in source order. Include all required case tables, requirements and diagrams in the corresponding sections.

For connected questions with different proposed solutions, use the same unique Group ID (e.g. `G01`) and retain the shared scenario and each distinct solution in the question text. Keep related rows consecutive. Group ID takes precedence over Case ID for grouping, so leave Group ID blank for normal case study questions. Leave both IDs blank for standalone questions.

### 4. Images

Save relevant images in `images/` as PNG, JPEG, GIF or WebP, using unique names. Use relative paths such as `images/q04_1.png`; separate multiple paths with `|`, e.g. `images/q04_1.png|images/q04_2.png`.

Use Exhibit Images for question or case study exhibits and Answer Images for solved screenshots. Do not reveal correct-answer markings in question exhibits.

### 5. Extraction and validation instructions

1. Extract all questions, options, scenarios and supplied answers from the document, including image-only information and visible correction annotations. Preserve original order and meaningful formatting; clean accidental PDF line breaks.
2. Link shared cases and connected scenarios correctly. Convert all supported question types to automatic grading wherever the source provides enough information.
3. Remove genuine duplicates without removing distinct solutions or case contexts. Flag missing or conflicting answers in Review Note instead of guessing. If verification is requested, use official sources.
4. Use a CSV writer to escape commas, quotes and multiline text. Validate question IDs, case references, correct letters, JSON fields and image paths. Report question counts, remaining manual questions and unresolved issues.
5. Return a ZIP containing the replacement `Question Bank` folder with the required CSV files and images. Exclude demo content and unrelated files. An optional `import_review.csv` may document unresolved items.

## Run the exam

Replace the existing `Question Bank` folder with the generated one. From the project root:

```bash
python exam.py --no-browser
python exam.py
```

The first command validates the bank without opening a browser; the second launches the simulator. Requires Python 3.9+ and a browser, with no extra packages. The question count is detected automatically.
