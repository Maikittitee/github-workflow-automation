from django.db import models

# Create your models here.
# github_analytics/models.py

from django.db import models

class PullRequest(models.Model):
    number = models.IntegerField(primary_key=True)
    title = models.CharField(max_length=500)
    author = models.CharField(max_length=100)
    state = models.CharField(max_length=20)
    created_at = models.DateTimeField()
    merged_at = models.DateTimeField(null=True, blank=True)
    files_changed = models.IntegerField()
    additions = models.IntegerField()
    deletions = models.IntegerField()
    review_time_hours = models.FloatField(null=True, blank=True)
    repo_name = models.CharField(max_length=200)
    
    class Meta:
        db_table = 'pull_requests'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"PR #{self.number}: {self.title}"

class Commit(models.Model):
    sha = models.CharField(max_length=40, primary_key=True)
    author = models.CharField(max_length=100)
    message = models.TextField()
    date = models.DateTimeField()
    compliant = models.BooleanField(default=False)
    repo_name = models.CharField(max_length=200)
    
    class Meta:
        db_table = 'commits'
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.sha[:7]}: {self.message[:50]}"

class Branch(models.Model):
    name = models.CharField(max_length=200)
    last_commit_date = models.DateTimeField()
    age_days = models.IntegerField()
    is_stale = models.BooleanField(default=False)
    repo_name = models.CharField(max_length=200)
    
    class Meta:
        db_table = 'branches'
        unique_together = ['name', 'repo_name']
    
    def __str__(self):
        return self.name