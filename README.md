What this project does

This project reads plumbing drawings using AI.

You give INPUT DATA:
    a Legend image

    a Flow diagram image

The system gives two outputs:

    Legend Sheet Extract – everything written in the legend

    Project Analysis – component count, pipe count, cost, CSV

How it works    

    Legend Image  ──► AI ──► Legend JSON (Answer 1)

    Flow Diagram + Legend ──► AI ──► Counts + Cost + CSV (Answer 2)


How to run

1️. Create virtual environment
python -m venv .venv

2️. Activate

Windows
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\activate

3️. Install dependencies
pip install -r requirements.txt

4.Start the server
uvicorn main:app --reload

5.Postman Testing

URL

POST http://127.0.0.1:8000/api/process


Body--> Form-data

legend
flow_diagram
component_costs
