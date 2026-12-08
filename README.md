# Who Gets to Learn Computer Science?

An interactive dashboard showing which U.S. public high schools offer foundational computer science, from 2019-20 to 2025-26, and where the gaps are: by state, school size, locale, and share of low-income students.

## Run it on your computer

```bash
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py
```

It opens at http://localhost:8501.

## Put it online (free)

1. Create a GitHub repository and upload everything in this folder (app.py, requirements.txt, README.md, and the data folder).
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click "Create app", pick your repository, and set the main file to `app.py`.
4. Click Deploy. You'll get a public link to put in your submission.

## Data

| File | What's in it | Source |
|---|---|---|
| `data/state_access_by_year.csv` | Percent of public high schools offering foundational CS, for all 50 states and DC, 2019-20 to 2025-26 | CodeAI (formerly Code.org) (2026), *2026 State of Digital Fluency Report*, state profile pages at https://code.org/state-of-digital-fluency |
| `data/national_trend.csv` | National percent by school year, 2017-18 to 2025-26 | 2019-20 on: 2026 report. 2017-18 and 2018-19: Code.org, CSTA, ECEP Alliance (2024), *2024 State of Computer Science Education* |
| `data/access_gaps_2023_24.csv` | National percent by school size, locale, and free/reduced lunch share, 2023-24 | 2024 State of Computer Science Education |

## Limitations

- A school counts as "offering CS" if it lists at least one foundational course. That says nothing about how many students actually take it.
- Not every state reports every year. Only 24 of 51 reported for 2025-26, so rankings for that year cover only those states.
- The 2026 report revised some earlier numbers. For 2023-24, 21 states differ from what the 2024 report published. This dashboard uses the 2026 report's numbers for every year so they are consistent.
- Virginia's 2020-21 value was published as 0%, which looks like a data-collection gap, so it is treated as missing.
