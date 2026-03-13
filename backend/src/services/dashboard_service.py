import json
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from .dynamodb_service import DynamoDBService

class DashboardService:
    def __init__(self, dynamodb_service: DynamoDBService):
        self.dynamodb = dynamodb_service

    def get_user_dashboard_overview(self, user_id: str) -> Dict[str, Any]:
        """Get comprehensive dashboard overview for a user"""
        try:
            # Get user statistics
            stats_result = self.dynamodb.get_user_dashboard_stats(user_id)
            if not stats_result['success']:
                return stats_result

            stats = stats_result['stats']

            # Get recent workflows
            recent_workflows = self._get_recent_workflows(user_id, limit=5)

            # Get workflow distribution
            workflow_distribution = self._get_workflow_distribution(user_id)

            # Calculate activity metrics
            activity_metrics = self._calculate_activity_metrics(user_id)

            dashboard_overview = {
                'success': True,
                'stats': stats,
                'recent_workflows': recent_workflows,
                'workflow_distribution': workflow_distribution,
                'activity_metrics': activity_metrics,
                'quick_actions': self._get_quick_actions(user_id)
            }

            return dashboard_overview

        except Exception as e:
            print(f"Error getting dashboard overview: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def _get_recent_workflows(self, user_id: str, limit: int = 5) -> List[Dict]:
        """Get recent workflows for the user"""
        try:
            result = self.dynamodb.list_workflows(user_id)
            if not result['success']:
                return []

            workflows = result.get('workflows', [])
            # Sort by updated_at and take the most recent
            sorted_workflows = sorted(
                workflows, 
                key=lambda x: x.get('updated_at', ''), 
                reverse=True
            )[:limit]

            return sorted_workflows

        except Exception as e:
            print(f"Error getting recent workflows: {e}")
            return []

    def _get_workflow_distribution(self, user_id: str) -> Dict[str, Any]:
        """Get workflow distribution by type and status"""
        try:
            result = self.dynamodb.list_workflows(user_id)
            if not result['success']:
                return {}

            workflows = result.get('workflows', [])
            
            distribution = {
                'by_type': {},
                'by_status': {},
                'by_type_and_status': {}
            }

            for workflow in workflows:
                workflow_type = workflow.get('type', 'workflow')
                status = workflow.get('status', 'draft')

                # Count by type
                distribution['by_type'][workflow_type] = distribution['by_type'].get(workflow_type, 0) + 1

                # Count by status
                distribution['by_status'][status] = distribution['by_status'].get(status, 0) + 1

                # Count by type and status
                key = f"{workflow_type}_{status}"
                distribution['by_type_and_status'][key] = distribution['by_type_and_status'].get(key, 0) + 1

            return distribution

        except Exception as e:
            print(f"Error getting workflow distribution: {e}")
            return {}

    def _calculate_activity_metrics(self, user_id: str) -> Dict[str, Any]:
        """Calculate user activity metrics"""
        try:
            result = self.dynamodb.list_workflows(user_id)
            if not result['success']:
                return {}

            workflows = result.get('workflows', [])
            
            # Calculate metrics
            total_workflows = len(workflows)
            published_workflows = len([w for w in workflows if w.get('status') == 'published'])
            private_workflows = len([w for w in workflows if w.get('status') == 'private'])
            draft_workflows = len([w for w in workflows if w.get('status') == 'draft'])

            # Calculate completion rate
            completion_rate = (published_workflows + private_workflows) / total_workflows * 100 if total_workflows > 0 else 0

            # Get recent activity (last 30 days)
            thirty_days_ago = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
            recent_workflows = [
                w for w in workflows 
                if w.get('updated_at') and datetime.fromisoformat(w['updated_at'].replace('Z', '+00:00')) > thirty_days_ago
            ]

            activity_metrics = {
                'total_workflows': total_workflows,
                'published_workflows': published_workflows,
                'private_workflows': private_workflows,
                'draft_workflows': draft_workflows,
                'completion_rate': round(completion_rate, 1),
                'recent_activity': len(recent_workflows),
                'publishing_rate': round(published_workflows / total_workflows * 100, 1) if total_workflows > 0 else 0
            }

            return activity_metrics

        except Exception as e:
            print(f"Error calculating activity metrics: {e}")
            return {}

    def _get_quick_actions(self, user_id: str) -> List[Dict[str, Any]]:
        """Get quick actions for the user"""
        try:
            result = self.dynamodb.list_workflows(user_id)
            if not result['success']:
                return []

            workflows = result.get('workflows', [])
            
            quick_actions = []

            # Check if user has drafts that need attention
            draft_workflows = [w for w in workflows if w.get('status') == 'draft']
            if draft_workflows:
                quick_actions.append({
                    'type': 'continue_draft',
                    'title': 'Continue Draft',
                    'description': f'You have {len(draft_workflows)} draft(s) to complete',
                    'count': len(draft_workflows),
                    'action': 'view_drafts'
                })

            # Check if user has private workflows that could be published
            private_workflows = [w for w in workflows if w.get('status') == 'private']
            if private_workflows:
                quick_actions.append({
                    'type': 'publish_private',
                    'title': 'Publish Private',
                    'description': f'You have {len(private_workflows)} private workflow(s) ready to publish',
                    'count': len(private_workflows),
                    'action': 'view_private'
                })

            # Check if user has published workflows
            published_workflows = [w for w in workflows if w.get('status') == 'published']
            if published_workflows:
                quick_actions.append({
                    'type': 'view_published',
                    'title': 'View Published',
                    'description': f'You have {len(published_workflows)} published workflow(s)',
                    'count': len(published_workflows),
                    'action': 'view_published'
                })

            return quick_actions

        except Exception as e:
            print(f"Error getting quick actions: {e}")
            return []

    def create_private_version_from_published(self, user_id: str, published_workflow_id: str) -> Dict[str, Any]:
        """Create a private version from a published workflow"""
        try:
            result = self.dynamodb.create_private_version(user_id, published_workflow_id)
            return result

        except Exception as e:
            print(f"Error creating private version: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def publish_workflow_to_marketplace(self, user_id: str, workflow_id: str, publish_data: Dict[str, Any]) -> Dict[str, Any]:
        """Publish a workflow to marketplace"""
        try:
            result = self.dynamodb.publish_workflow(user_id, workflow_id, publish_data)
            return result

        except Exception as e:
            print(f"Error publishing workflow: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def get_workflow_versions(self, user_id: str, workflow_id: str) -> Dict[str, Any]:
        """Get all versions of a workflow (private and published)"""
        try:
            # Get the workflow
            workflow_result = self.dynamodb.get_workflow(user_id, workflow_id)
            if not workflow_result['success']:
                return workflow_result

            workflow = workflow_result['data']
            versions = {
                'current': workflow,
                'private_version': None,
                'published_version': None
            }

            # Get private version if this is a published workflow
            if workflow.get('status') == 'published' and workflow.get('private_workflow_id'):
                private_result = self.dynamodb.get_workflow(user_id, workflow['private_workflow_id'])
                if private_result['success']:
                    versions['private_version'] = private_result['data']

            # Get published version if this is a private workflow
            if workflow.get('status') == 'private' and workflow.get('published_workflow_id'):
                published_result = self.dynamodb.get_workflow(user_id, workflow['published_workflow_id'])
                if published_result['success']:
                    versions['published_version'] = published_result['data']

            return {
                'success': True,
                'versions': versions
            }

        except Exception as e:
            print(f"Error getting workflow versions: {e}")
            return {
                'success': False,
                'error': str(e)
            } 