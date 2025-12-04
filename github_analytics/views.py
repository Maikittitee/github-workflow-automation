

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .services import GitHubService
from .models import PullRequest
from .serializers import PullRequestSerializer
import logging

logger = logging.getLogger(__name__)

@api_view(['GET'])
def analyze_pull_requests(request):
	"""
	ดึงและวิเคราะห์ PRs
	GET /api/analyze?repo=username/repo-name
	"""
	print( f'{settings.GITHUB_TOKEN=}')
	repo_name = request.query_params.get('repo')
	print( f'{repo_name=}')
	if not repo_name:
		return Response(
			{'error': 'repo parameter is required'}, 
			status=status.HTTP_400_BAD_REQUEST
		)
	
	try:
		service = GitHubService(settings.GITHUB_TOKEN)
		print( 'bp1')
		prs = service.fetch_pull_requests(repo_name)
		print( 'bp2')
		serializer = PullRequestSerializer(prs, many=True)
		print( 'bp3')
		
		return Response(serializer.data)
	
	except Exception as e:
		logger.error(f"Error analyzing PRs: {str(e)}")
		return Response(
			{'error': str(e)}, 
			status=status.HTTP_500_INTERNAL_SERVER_ERROR
		)

@api_view(['POST'])
def assign_reviewers(request):
	"""
	Auto-assign reviewers
	POST /api/assign-reviewers
	Body: {"repo": "username/repo", "pr_number": 123}
	"""
	repo_name = request.data.get('repo')
	pr_number = request.data.get('pr_number')
	
	if not repo_name or not pr_number:
		return Response(
			{'error': 'repo and pr_number are required'}, 
			status=status.HTTP_400_BAD_REQUEST
		)
	
	try:
		service = GitHubService(settings.GITHUB_TOKEN)
		reviewers = service.auto_assign_reviewers(repo_name, pr_number)
		
		return Response({
			'message': 'Reviewers assigned successfully',
			'reviewers': reviewers
		})
	
	except Exception as e:
		logger.error(f"Error assigning reviewers: {str(e)}")
		return Response(
			{'error': str(e)}, 
			status=status.HTTP_500_INTERNAL_SERVER_ERROR
		)

@api_view(['GET'])
def get_stats(request):
	"""
	ดึง statistics
	GET /api/stats?repo=username/repo-name
	"""
	repo_name = request.query_params.get('repo')
	
	if not repo_name:
		return Response(
			{'error': 'repo parameter is required'}, 
			status=status.HTTP_400_BAD_REQUEST
		)
	
	try:
		service = GitHubService(settings.GITHUB_TOKEN)
		stats = service.get_stats(repo_name)
		
		return Response(stats)
	
	except Exception as e:
		logger.error(f"Error getting stats: {str(e)}")
		return Response(
			{'error': str(e)}, 
			status=status.HTTP_500_INTERNAL_SERVER_ERROR
		)