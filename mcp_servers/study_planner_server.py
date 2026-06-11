from mcp.server.fastmcp import FastMCP
from pathlib import Path
from datetime import datetime
import json, sys

mcp = FastMCP("StudyPlanner")

ROOT = Path(__file__).parent.parent
LOG = ROOT / "data" / "study_log.json"
SYL = ROOT / "data" / "syllabus.json"

def load_json(path, default):
    try:
        if not path.exists():
            return default
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return default
    except Exception as e:
        return {"error": str(e)}

def save_json(path, data):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return True
    except Exception as e:
        print(f"Save Error: {e}", file=sys.stderr)
        return False

@mcp.tool()
def add_study_session(subject:str, topic:str, duration_minutes:int, date:str=""):
    try:
        if duration_minutes <= 0:
            return {"status":"error","message":"Duration must be greater than 0"}
        sessions = load_json(LOG, [])
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
        session = {
            "subject":subject,
            "topic":topic,
            "duration_minutes":duration_minutes,
            "date":date
        }
        sessions.append(session)
        if save_json(LOG, sessions):
            return {"status":"success","session":session}
        return {"status":"error","message":"Failed to save session"}
    except Exception as e:
        return {"status":"error","message":str(e)}

@mcp.tool()
def list_sessions(subject:str=""):
    try:
        sessions = load_json(LOG, [])
        if subject:
            sessions = [s for s in sessions if s["subject"].lower()==subject.lower()]
        return sessions if sessions else {"message":"No study sessions found"}
    except Exception as e:
        return {"error":str(e)}

@mcp.tool()
def total_hours_studied(subject:str):
    try:
        sessions = load_json(LOG, [])
        mins = sum(s["duration_minutes"] for s in sessions if s["subject"].lower()==subject.lower())
        return {"subject":subject,"total_hours":round(mins/60,2)}
    except Exception as e:
        return {"error":str(e)}

@mcp.tool()
def suggest_next_topic(subject:str):
    try:
        syllabus = load_json(SYL, {})
        sessions = load_json(LOG, [])
        if subject not in syllabus:
            return {"status":"error","message":f"No syllabus found for {subject}"}
        completed = {s["topic"] for s in sessions if s["subject"].lower()==subject.lower()}
        for topic in syllabus[subject]:
            if topic not in completed:
                return {"subject":subject,"next_topic":topic}
        return {"subject":subject,"message":"All topics completed"}
    except Exception as e:
        return {"error":str(e)}

@mcp.tool()
def study_summary():
    try:
        sessions = load_json(LOG, [])
        total_minutes = sum(s["duration_minutes"] for s in sessions)
        subjects = {}
        for s in sessions:
            subjects[s["subject"]] = subjects.get(s["subject"],0)+s["duration_minutes"]
        return {
            "total_sessions":len(sessions),
            "total_hours":round(total_minutes/60,2),
            "subjects":{k:round(v/60,2) for k,v in subjects.items()}
        }
    except Exception as e:
        return {"error":str(e)}

if __name__ == "__main__":
    print("Starting Study Planner MCP Server...", file=sys.stderr)
    mcp.run(transport="stdio")
