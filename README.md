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

### Extraction and quality requirements for LLMs

1. **Inspect the entire source.** Review text and rendered pages, including images, tables, diagrams, answer areas and corrections. Do not rely on text extraction alone. Transcribe all readable question and answer content, regardless of its presentation.
2. **Preserve content.** Keep the original wording, option order, answer meaning and necessary context. Clean accidental line breaks while preserving real paragraphs, lists and code. Remove genuine duplicates only after comparing the full question, context and options.
3. **Choose the appropriate representation.** Convert every question that can be faithfully represented as single- or multiple-choice into selectable options. Do not leave readable options solely in an image. If a question cannot be represented by this simulator without changing its meaning, report it separately rather than forcing an incompatible format.
4. **Preserve supporting images.** Save necessary exhibits in `images/` as PNG, JPEG, GIF or WebP, using unique names. Paths are relative to the CSV: `images/q03_1.png` for one image, or `images/q03_1.png|images/q03_2.png` for multiple images. Remove answer markings from question exhibits; do not expose solutions before answering.
5. **Handle answers carefully.** Preserve supplied keys and explicit source corrections. Flag missing, uncertain or conflicting answers rather than guessing. If technical verification is requested, use official sources and document any changes. Report unresolved questions that cannot be imported with a reliable key.
6. **Validate content and compatibility.** Use a CSV writer to handle commas, quotes and multiline cells. Account for every source question; check that all available options and supporting information were captured, IDs are unique, correct letters match existing choices and all image paths exist. Test the generated bank with the existing simulator. Successful CSV loading alone is not sufficient.
7. **Deliver the replacement bank.** Return a ZIP containing `Question Bank/questions.csv` and its required images, excluding demo content. Summarize source question count, imported count, duplicates removed and unresolved or omitted questions. Do not modify application code.

## Run the exam

Replace the existing `Question Bank` folder with the generated one. From the project root, run:

```bash
python exam.py
```

Requires Python 3.9+ and a browser; no extra packages are needed. The question count and shuffled answer keys are handled automatically. Multiple-answer questions require all correct choices and no extras.
