# Exam Simulator

A reusable offline exam simulator for multiple-choice questions. Questions and answer choices are shuffled for each attempt.

## Creating a new Question Bank (instructions for an LLM)

The existing `Question Bank/questions.csv` and images are demo content. Replace them with the questions, answers and exhibits from the exam document provided by the user. Keep `exam.py`, `exam.html` and `style.css` unchanged.

### Folder structure

```text
Question Bank/
├── questions.csv
└── images/
    ├── q03_1.png
    └── q03_2.png
```

### CSV format

Use the following column names and save the file as UTF-8 CSV. Each row represents one question.

| Column | Description |
|---|---|
| `Question Number` | Unique positive question number. |
| `Question` | Complete question text. |
| `Option A`, `Option B`, `Option C`, `Option D` | Answer choices, without letter prefixes. Add `Option E`, `Option F`, etc. up to `Option Z` if needed. Leave unused options blank; at least two are required. |
| `Correct Answer` | Correct option letter(s): `B` for one answer or `AD` for multiple answers. |
| `Correct Answer Text` | Full text of the correct answer(s), for reference. Optional. |
| `Exhibit Reference` | Optional reference to an exhibit in the source document. |
| `Exhibit Images` | Relative path(s) to question images. Leave blank if none. |

Example:

```csv
Question Number,Question,Option A,Option B,Option C,Option D,Correct Answer,Correct Answer Text,Exhibit Reference,Exhibit Images
1,Which planet is known as the Red Planet?,Venus,Mars,Jupiter,Saturn,B,Mars,,
2,Which two animals are mammals?,Dolphin,Crocodile,Penguin,Elephant,AD,Dolphin; Elephant,,
3,How many sides do the two shapes have in total?,Five,Six,Seven,Eight,C,Seven,,images/q03_1.png|images/q03_2.png
```

### Extraction instructions

1. Extract all questions, answer choices and supplied correct answers from the document. Check images and visible answer corrections as well as the text. Preserve the original option order and meaningful formatting; remove accidental PDF line breaks.
2. Extract relevant question images into `images/`, using unique names such as `q03_1.png`. Use PNG, JPEG, GIF or WebP. Reference one image as `images/q03_1.png` or multiple images as `images/q03_1.png|images/q03_2.png`. Do not include answer markings in question images.
3. Remove genuine duplicates, retaining distinct questions and scenarios. Flag missing or conflicting answers instead of inventing them. If answer verification is requested, use official sources.
4. Use a CSV writer to escape commas, quotes and multiline text correctly. Check that question IDs are unique, correct letters refer to existing choices and all image paths exist. Report any unresolved items or questions that cannot be represented by multiple-choice answers.
5. Return a ZIP containing the replacement `Question Bank` folder with `questions.csv` and its images (if any). Do not include the demo questions or unrelated files.

## Run the exam

Replace the existing `Question Bank` folder with the generated one. From the project root, run:

```bash
python exam.py
```

Requires Python 3.9+ and a browser; no extra packages are needed. The question count and randomized answer keys are handled automatically.
