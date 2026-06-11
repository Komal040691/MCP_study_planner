# Study Planner MCP Agent

A LangGraph + MCP based Study Planner Assistant.

## Features
- Log study sessions
- View study history
- Calculate total hours studied
- Suggest next topic from syllabus
- Generate overall study summary

## MCP Tools
1. add_study_session
2. list_sessions
3. total_hours_studied
4. suggest_next_topic
5. study_summary

## Data Files
- data/study_log.json
- data/syllabus.json

## Setup
pip install -r requirements.txt

Create .env from .env.example and add your OpenAI API key.

## Run
python agent.py

## Sample Queries
- I just studied Python Functions for 90 minutes
- Show all my Python study sessions
- How many hours have I studied for Machine Learning?
- What should I study next for Data Structures?
- Give me a study summary
