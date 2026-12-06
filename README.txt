REUSABLE PRACTICE EXAM SIMULATOR

1. Extract the ZIP into a folder.
2. Keep exam.py, exam.html and questions.csv together.
3. Open a terminal in the folder and run: python exam.py
   On Windows, py exam.py is also an option if python is not recognized.
4. The browser opens automatically. No external Python packages are needed.

FOR A NEW EXAM
Replace questions.csv with your new CSV, preserving the column headings.
Alternatively run: python exam.py "another_exam.csv"
Optional custom heading: python exam.py --title "NCS-Core 6.8 Practice Exam"
The number of nonblank question rows is detected automatically. You can choose
how many questions to draw in the browser before starting a new shuffled exam.
Relaunch Python after editing the CSV; restarting in the browser uses the loaded bank.

CSV FORMAT
Required: Question, Option A, Option B (and any other lettered option columns), Correct Answer.
Correct Answer: C for one answer; "A,D" (or AD) for multiple answers.
Optional: Question Number (unique positive integer; auto-assigned if absent),
Correct Answer Text (for your reference; grading uses Correct Answer),
Exhibit Reference (displayed if no image), Exhibit Images (optional relative
image file paths separated by |, or embedded base64 image data URIs).
Use UTF-8 CSV format. Empty optional answer choices are ignored.
The provided exhibits folder contains the ten original images from nine questions.
Keep those files for the supplied NCS-Core exam; for a new text-only exam the folder
is not needed. For a new exam with exhibits, add those images and reference them
in the CSV, or embed image data directly in the CSV (large cells may not work in Excel).

The exam is a local practice tool, not an official certification exam. Answer
reveal use is tracked and included in the score. Source answers are not independently verified.
