# Job Vacancy and Skills Demand Analyzer

Finds the most requested skills, locations, experience levels and salary ranges in a
set of job vacancies, and shows which skills you are missing for each job.

The data in `data/jobs.csv` is fictional sample data.

## Run
    pip install -r requirements.txt
    python main.py

## Test
    python -m unittest discover -s tests -t .

## Files
- `analyzer.py` - cleaning, regex parsing, filtering, charts
- `matcher.py` - skill gap matcher
- `main.py` - menu
- `website/index.html` - interactive web version (open in any browser, no install needed)
- `docs/` - reports and presentation

## Team
Vignesh Mohan, Ivan Issac Ajith, Jenil Mathew
