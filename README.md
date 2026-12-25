# Alberta In-Demand Occupations Pipeline

A data pipeline and dashboard that tracks which occupations Alberta expects to be in demand, with a focus on data analyst and machine learning roles.

Built by Youju — Machine Learning Analyst | Data Analyst, Edmonton.

## Why this project
I am looking for junior data / ML roles in Edmonton. Instead of guessing which skills matter, I built a pipeline that uses Alberta's own labour-market forecast data to answer:
- Which occupations are forecast to be in demand in Alberta?
- Where do data analyst and ML roles sit in that forecast?
- Which skills should I learn next?

## Data source
Alberta open data (open.alberta.ca):
- Short-Term Employment Forecast (STEF) — 3-year in-demand occupations
- Alberta Occupational Outlook — 10-year supply/demand forecast
- Alberta job vacancy report and wage survey (supporting context)

## Pipeline
```mermaid
flowchart LR
    A["Alberta open data<br/>STEF / Outlook"] --> B["Collect<br/>Python"]
    B --> C["Clean + store<br/>pandas · SQL"]
    C --> D["Analyse<br/>in-demand ranking"]
    D --> E["Dashboard<br/>Streamlit · Power BI"]
```

## Stack
Python · SQL · pandas · Streamlit · Power BI · GitHub Actions

## Status
🚧 In progress — Step 3: project folder and README. Next: find the exact dataset file and build the collector.

## Contact
- GitHub: [Ujjwol719](https://github.com/Ujjwol719)
- LinkedIn: [Ujjwol Parajuli](https://www.linkedin.com/in/ujjwol-parajuli-3b9219317/)
- Email: ujjwolparajuli842@gmail.com
