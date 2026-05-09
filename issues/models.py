from abc import ABC, abstractmethod
from django.db import models
from django.contrib.auth.models import User

class BaseEntity(ABC):
    @abstractmethod
    def validate(self):
        pass

    def to_dict(self):
        return {key: value for key, value in self.__dict__.items()}


class Reporter(BaseEntity):
    def __init__(self, id, name, email, team):
        self.id = id
        self.name = name
        self.email = email
        self.team = team

    def validate(self):
        if not self.name:
            raise ValueError("Name cannot be empty")
        if '@' not in self.email:
            raise ValueError("Invalid email")
        

class Issue(BaseEntity):
    ALLOWED_STATUSES = ["open", "in_progress", "resolved", "closed"]
    ALLOWED_PRIORITIES = ["low", "medium", "high", "critical"]

    def __init__(self, id, title, description, status, priority, reporter_id, created_at=None):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority
        self.reporter_id = reporter_id

    def validate(self):
        if not self.title:
            raise ValueError("Title cannot be empty")
        if self.status not in self.ALLOWED_STATUSES:
            raise ValueError("Invalid status")
        if self.priority not in self.ALLOWED_PRIORITIES:
            raise ValueError("Invalid priority")

    def describe(self):
        return f"{self.title} [{self.priority}]"


class CriticalIssue(Issue):
    def describe(self):
        return f"[URGENT] {self.title} — needs immediate attention"


class LowPriorityIssue(Issue):
    def describe(self):
        return f"{self.title} — low priority, handle when free"
    
class Task(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="tasks")
    title = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=[("PENDING", "Pending"), ("COMPLETED", "Completed")])
    due_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.title


