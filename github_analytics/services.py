# github_analytics/services.py

from github import Github
from datetime import datetime, timezone
from .models import PullRequest, Commit, Branch
import logging

logger = logging.getLogger(__name__)

class GitHubService:
	def __init__(self, token):
		self.github = Github(token)
	
	def fetch_pull_requests(self, repo_name):
		"""ดึง PRs จาก GitHub"""
		try:
			repo = self.github.get_repo(repo_name)
			prs = repo.get_pulls(state='all')
			
			pr_data = []
			for pr in prs:
				# คำนวณ review time
				review_time_hours = None
				if pr.merged_at:
					delta = pr.merged_at - pr.created_at
					review_time_hours = delta.total_seconds() / 3600
				
				# สร้าง/update ใน database
				pr_obj, created = PullRequest.objects.update_or_create(
					number=pr.number,
					defaults={
						'title': pr.title,
						'author': pr.user.login,
						'state': pr.state,
						'created_at': pr.created_at,
						'merged_at': pr.merged_at,
						'files_changed': pr.changed_files,
						'additions': pr.additions,
						'deletions': pr.deletions,
						'review_time_hours': review_time_hours,
						'repo_name': repo_name,
					}
				)
				pr_data.append(pr_obj)
			
			logger.info(f"Fetched {len(pr_data)} PRs from {repo_name}")
			return pr_data
		
		except Exception as e:
			logger.error(f"Error fetching PRs: {str(e)}")
			raise
	
	def fetch_commits(self, repo_name, limit=100):
		"""ดึง commits จาก GitHub"""
		try:
			repo = self.github.get_repo(repo_name)
			commits = repo.get_commits()[:limit]
			
			commit_data = []
			for commit in commits:
				message = commit.commit.message
				
				# ตรวจสอบ commit message compliance
				has_ticket = '[' in message and ']' in message
				has_type = any(t in message.lower() for t in ['feat', 'fix', 'docs', 'refactor'])
				message_length = len(message.split('\n')[0])
				compliant = has_ticket and has_type and message_length > 20
				
				commit_obj, created = Commit.objects.update_or_create(
					sha=commit.sha,
					defaults={
						'author': commit.author.login if commit.author else 'unknown',
						'message': message,
						'date': commit.commit.author.date,
						'compliant': compliant,
						'repo_name': repo_name,
					}
				)
				commit_data.append(commit_obj)
			
			logger.info(f"Fetched {len(commit_data)} commits from {repo_name}")
			return commit_data
		
		except Exception as e:
			logger.error(f"Error fetching commits: {str(e)}")
			raise
	
	def auto_assign_reviewers(self, repo_name, pr_number):
		"""Auto-assign reviewers ให้ PR"""
		try:
			repo = self.github.get_repo(repo_name)
			pr = repo.get_pull_request(pr_number)
			
			# ดึง files ที่เปลี่ยนแปลง
			files = pr.get_files()
			
			# หา contributors ที่เคยแก้ไฟล์เหล่านี้
			contributors = set()
			for file in files:
				commits = repo.get_commits(path=file.filename)
				for commit in list(commits)[:10]:  # เอา 10 commits ล่าสุด
					if commit.author and commit.author.login != pr.user.login:
						contributors.add(commit.author.login)
			
			# เลือก 2 คนแรก
			reviewers = list(contributors)[:2]
			
			if reviewers:
				reviewer_users = [self.github.get_user(r) for r in reviewers]
				pr.create_review_request(reviewers=reviewer_users)
				logger.info(f"Assigned reviewers {reviewers} to PR #{pr_number}")
				return reviewers
			
			return []
		
		except Exception as e:
			logger.error(f"Error assigning reviewers: {str(e)}")
			raise
	
	def get_stats(self, repo_name):
		"""ดึง statistics"""
		prs = PullRequest.objects.filter(repo_name=repo_name)
		
		total_prs = prs.count()
		open_prs = prs.filter(state='open').count()
		
		# คำนวณ average review time
		merged_prs = prs.filter(merged_at__isnull=False, review_time_hours__isnull=False)
		avg_review_time = merged_prs.aggregate(models.Avg('review_time_hours'))['review_time_hours__avg']
		
		# Commit compliance rate
		commits = Commit.objects.filter(repo_name=repo_name)
		total_commits = commits.count()
		compliant_commits = commits.filter(compliant=True).count()
		compliance_rate = (compliant_commits / total_commits * 100) if total_commits > 0 else 0
		
		return {
			'total_prs': total_prs,
			'open_prs': open_prs,
			'avg_review_time_hours': round(avg_review_time, 2) if avg_review_time else None,
			'total_commits': total_commits,
			'compliance_rate': round(compliance_rate, 1),
		}