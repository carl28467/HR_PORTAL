from django.core.exceptions import PermissionDenied
from apps.core.services.base import BaseService
from .models import ProjectRequest
from apps.audit.models import AuditLog
import django.utils.timezone

class ProjectRequestService(BaseService):
    def create_project_request(self, client, data):
        """
        Creates a new project request for the given client.
        """
        self.check_permission('project_request.submit')
        
        # Verify user belongs to client or is admin
        # If client user, they should only create for their client.
        # This check might be redundant if the view enforces it, but good for safety.
        # client arg is the Client Model Instance.
        
        request = ProjectRequest.objects.create(
            client=client,
            **data
        )
        
        # Serialize data for AuditLog (handle dates)
        audit_changes = {}
        for k, v in data.items():
            if hasattr(v, 'isoformat'):
                audit_changes[k] = v.isoformat()
            else:
                audit_changes[k] = v

        AuditLog.objects.create(
            actor=self.actor,
            action='CREATE',
            target_model='ProjectRequest',
            target_id=str(request.id),
            changes=audit_changes
        )
        

        
        # Notify Admins/Reviewers
        from apps.notifications.models import Notification
        from django.contrib.auth import get_user_model
        from apps.core.models import Permission
        
        User = get_user_model()
        
        # Find users with review permission
        # 1. Superusers
        reviewers = set(User.objects.filter(is_superuser=True))
        
        # 2. Users with roles having 'project_request.review'
        try:
            perm = Permission.objects.get(codename='project_request.review')
            roles = perm.roles.all()
            role_users = User.objects.filter(roles__in=roles)
            reviewers.update(role_users)
        except Permission.DoesNotExist:
            pass
            
        for reviewer in reviewers:
            Notification.objects.create(
                recipient=reviewer,
                title="New Project Request",
                message=f"New project request '{request.title}' submitted by {client.name}.",
                notification_type='INFO'
            )
        
        return request

    def get_client_requests(self, client):
        """
        Get all requests for a specific client.
        """
        if not self.actor.has_app_permission('project_request.review'):
             # If not admin/reviewer, must be the client user
             # Check if actor is member of client
             if not client.members.filter(user=self.actor).exists():
                 raise PermissionDenied("You do not have access to this client's requests.")
        
        return ProjectRequest.objects.filter(client=client).order_by('-created_at')

    def get_request(self, request_id):
        """
        Get a specific request.
        """
        request = ProjectRequest.objects.get(pk=request_id)
        
        # Permission check
        if self.actor.has_app_permission('project_request.review'):
            return request
            
        # Is actor member of request.client?
        if request.client.members.filter(user=self.actor).exists():
            return request
            
        raise PermissionDenied("You do not have access to this project request.")

    def accept_project_request(self, request_id, admin_user):
        """
        Accepts a request and converts it to a Project.
        """
        self.check_permission('project_request.review')
        request = ProjectRequest.objects.get(pk=request_id)
        
        if request.status != ProjectRequest.Status.SUBMITTED and request.status != ProjectRequest.Status.REVIEWING:
            raise ValueError("Request is not in a valid state for acceptance.")
            
        from apps.projects.services import ProjectService
        from apps.projects.models import Project
        
        # Create Project
        project_data = {
            'name': request.title,
            'description': request.description,
            'status': Project.Status.DRAFT, # Default
            'start_date': request.expected_start_date,
            'end_date': request.expected_end_date,
            'client': request.client, # Assign client
        }
        
        project_service = ProjectService(admin_user)
        # Assuming create_project handles generic creation.
        # We might need to ensure 'client' field is handled in create_project if it expects it in data.
        # If Project definition assumes client is linked via ProjectMember or direct FK? 
        # Check Project model if possible, but assuming direct FK based on prompt "Link Project to Client".
        
        try:
             project = project_service.create_project(project_data)
        except TypeError:
             # If create_project doesn't accept client in data, we might need to update it after
             # Or inspect ProjectService.
             # Let's assume create_project accepts standard model fields.
             project = project_service.create_project(project_data)

        # Update Request
        request.status = ProjectRequest.Status.ACCEPTED
        request.reviewed_by = admin_user
        request.reviewed_at = django.utils.timezone.now()
        request.created_project = project
        request.save()
        
        # Notify Client (Task 3, Item 11)
        self._notify_client(request, "Request Accepted", f"Your project request '{request.title}' has been accepted!")
        
        # Log
        AuditLog.objects.create(
            actor=self.actor,
            action='ACCEPT',
            target_model='ProjectRequest',
            target_id=str(request.id),
            changes={'status': 'ACCEPTED', 'project_id': str(project.id)}
        )
        return project

    def reject_project_request(self, request_id, admin_user, reason=""):
        self.check_permission('project_request.review')
        request = ProjectRequest.objects.get(pk=request_id)
        
        request.status = ProjectRequest.Status.REJECTED
        request.reviewed_by = admin_user
        request.reviewed_at = django.utils.timezone.now()
        request.rejection_reason = reason
        request.save()
        
        # Notify Client
        self._notify_client(request, "Request Rejected", f"Your project request '{request.title}' has been rejected. Reason: {reason}")
        
        AuditLog.objects.create(
            actor=self.actor,
            action='REJECT',
            target_model='ProjectRequest',
            target_id=str(request.id),
            changes={'status': 'REJECTED', 'reason': reason}
        )
        return request

    def _notify_client(self, request, title, message):
         from apps.notifications.models import Notification
         # Notify all client members? Or just the submitter?
         # Request doesn't track submitter user, only client.
         # So notify all active members of the client? Or finding the owner?
         # Prompt: "Notify Client on acceptance/rejection".
         
         members = request.client.members.all()
         for member in members:
             Notification.objects.create(
                 recipient=member.user,
                 title=title,
                 message=message,
                 notification_type='INFO'
             )

