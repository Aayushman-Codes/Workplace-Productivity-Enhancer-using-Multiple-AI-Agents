from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ---- Agent definitions ----

class Task:
    def __init__(self, name, context, requirements=None):
        self.name = name
        self.context = context
        self.requirements = requirements or []

class Agent:
    def __init__(self, name):
        self.name = name
    def handle_task(self, task):
        raise NotImplementedError()

# --- Individual agents ---

class WorkflowAnalysisAgent(Agent):
    def handle_task(self, task):
        suggestion = f"Time-blocking & batching suggested for: {task.context['description']}"
        task.requirements.append(suggestion)
        return suggestion

class MeetingSchedulerAgent(Agent):
    def handle_task(self, task):
        meeting_time = "Thu, 2:00 PM - 2:30 PM"
        return f"Meeting scheduled at {meeting_time} for participants: {', '.join(task.context.get('participants', []))}"

class EmailNotificationAgent(Agent):
    def handle_task(self, task):
        recipients = task.context.get('participants', [])
        meeting_time = "Thu, 2:00 PM"
        return f"Email invites sent to {', '.join(recipients)} for meeting at {meeting_time}"

class KnowledgeResourceAgent(Agent):
    def handle_task(self, task):
        docs = ["Workflow Guide.pdf", "Productivity Tips.docx"]
        return f"Recommended docs: {', '.join(docs)}"

class ProductivityAnalyticsAgent(Agent):
    def handle_task(self, task):
        stats = "Weekly: 5 meetings, 20 tasks, avg. focus 90 mins"
        return stats

class TimeWasterAgent(Agent):
    def handle_task(self, task):
        wasted = "Detected 1.5 hours wasted daily on redundant emails"
        improvement = "Suggest template automation and meeting pruning"
        return wasted + ". " + improvement

class AutomationAgent(Agent):
    def handle_task(self, task):
        auto_tasks = ["Daily status email", "Weekly report upload"]
        return f"Automated: {', '.join(auto_tasks)}"

# ---- Agent registry ----

agent_classes = {
    "WorkflowAnalysisAgent": WorkflowAnalysisAgent,
    "MeetingSchedulerAgent": MeetingSchedulerAgent,
    "EmailNotificationAgent": EmailNotificationAgent,
    "KnowledgeResourceAgent": KnowledgeResourceAgent,
    "ProductivityAnalyticsAgent": ProductivityAnalyticsAgent,
    "TimeWasterAgent": TimeWasterAgent,
    "AutomationAgent": AutomationAgent,
}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/execute_task_filtered", methods=["POST"])
def execute_task_filtered():
    data = request.json
    description = data.get("description", "")
    participants = data.get("participants", [])
    selected_agents = set(data.get("agents", []))

    base_task = Task("WorkflowTask", {"description": description, "participants": participants})

    results = {}
    for agent_key in selected_agents:
        agent_class = agent_classes.get(agent_key)
        if agent_class:
            agent = agent_class(agent_key)
            results[agent_key] = agent.handle_task(base_task)
    
    return jsonify(results)

if __name__ == "__main__":
    app.run(debug=True)
