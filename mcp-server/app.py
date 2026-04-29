from fastapi import FastAPI

app = FastAPI(title="Local MCP Tool Server")


@app.get("/tools")
def list_tools():
    return {
        "tools": [
            "get_open_bugs",
            "get_recent_commits",
            "get_system_status"
        ]
    }


@app.get("/run/get_open_bugs")
def get_open_bugs():
    return {
        "tool": "get_open_bugs",
        "result": [
            "BUG-101 Login token expired",
            "BUG-205 Password reset failure"
        ]
    }


@app.get("/run/get_recent_commits")
def get_recent_commits():
    return {
        "tool": "get_recent_commits",
        "result": [
            "Updated auth middleware",
            "Fixed session timeout issue"
        ]
    }


@app.get("/run/get_system_status")
def get_system_status():
    return {
        "tool": "get_system_status",
        "result": "All systems operational"
    }