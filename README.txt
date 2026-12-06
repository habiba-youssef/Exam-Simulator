REUSABLE PRACTICE EXAM SIMULATOR

1. Extract the ZIP into a folder.
2. Keep exam.py, exam.html and questions.csv together.
3. Open a terminal in the folder and run: python exam.py
   On Windows, py exam.py is also an option if python is not recognized.
4. The browser opens automatically. No external Python packages are needed.

FOR A NEW EXAM
Replace questions.csv with your new CSV, preserving the column headings.
Alternatively run: python exam.py "another_exam.csv"
Optional custom heading: python exam.py --title " Maths Practice Exam"
The number of nonblank question rows is detected automatically. You can choose
how many questions to draw in the browser before starting a new shuffled exam.
Relaunch Python after editing the CSV; restarting in the browser uses the loaded bank.
