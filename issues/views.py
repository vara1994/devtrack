import json, os
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .serializers import IssueSerializer, ReporterSerializer, TaskSerializer
from .models import Issue, CriticalIssue, LowPriorityIssue, Reporter, Task

REPORTERS_FILE = "reporters.json"
ISSUES_FILE = "issues.json"

def read_json(file):
    if os.path.exists(file):
        with open(file, "r") as f:
            return json.load(f)
    return []

def write_json(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=2)

@api_view(["GET", "POST"])
def reporters(request):
    if request.method == "POST":
        serializer = ReporterSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            reporter = Reporter(**data)
            try:
                reporter.validate()
            except ValueError as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

            reporters = read_json(REPORTERS_FILE)
            reporters.append(reporter.to_dict())
            write_json(REPORTERS_FILE, reporters)
            return Response(reporter.to_dict(), status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # GET
    reporter_id = request.GET.get("id")
    reporters = read_json(REPORTERS_FILE)
    if reporter_id:
        for r in reporters:
            if r["id"] == int(reporter_id):
                return Response(r)
        return Response({"error": "Reporter not found"}, status=status.HTTP_404_NOT_FOUND)
    return Response(reporters)

@api_view(["GET", "POST"])
def issues(request):
    if request.method == "POST":
        serializer = IssueSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            if data["priority"] == "critical":
                issue = CriticalIssue(**data)
            elif data["priority"] == "low":
                issue = LowPriorityIssue(**data)
            else:
                issue = Issue(**data)

            try:
                issue.validate()
            except ValueError as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

            issues = read_json(ISSUES_FILE)
            issue_dict = issue.to_dict()
            issue_dict["message"] = issue.describe()
            issues.append(issue_dict)
            write_json(ISSUES_FILE, issues)
            return Response(issue_dict, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # GET
    issue_id = request.GET.get("id")
    status_filter = request.GET.get("status")
    issues = read_json(ISSUES_FILE)

    if issue_id:
        for i in issues:
            if i["id"] == int(issue_id):
                return Response(i)
        return Response({"error": "Issue not found"}, status=status.HTTP_404_NOT_FOUND)

    if status_filter:
        filtered = [i for i in issues if i["status"] == status_filter]
        return Response(filtered)

    return Response(issues)