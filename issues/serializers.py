from rest_framework import serializers
from .models import Reporter, Issue, Task
    
class ReporterSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField(max_length=36)
    email = serializers.EmailField()
    team = serializers.CharField(max_length=50)

class IssueSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField(max_length=200)
    description = serializers.CharField()
    status = serializers.ChoiceField(choices=Issue.ALLOWED_STATUSES)
    priority = serializers.ChoiceField(choices=Issue.ALLOWED_PRIORITIES)
    reporter_id = serializers.IntegerField()

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = "__all__"
