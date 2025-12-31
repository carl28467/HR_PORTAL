from django.views.generic import DetailView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, get_object_or_404
from django.http import JsonResponse
from .services import ChatService
from apps.projects.models import Project

class ProjectChatView(LoginRequiredMixin, DetailView):
    template_name = "chat/room.html"
    context_object_name = "room"
    
    def get_object(self):
        service = ChatService(self.request.user)
        return service.get_room(self.kwargs['project_id'])
    
        context = super().get_context_data(**kwargs)
        service = ChatService(self.request.user)
        context['messages'] = service.get_messages(self.object.id)
        context['project'] = self.object.project
        
        # Determine base template
        # Check if user is Client (assuming 'Client' role name or checking is_staff)
        # We can use the 'user_type' from context processor if available, but view logic is safer
        if self.request.user.roles.filter(name='Client').exists():
            context['base_template'] = 'base_portal.html'
        else:
            context['base_template'] = 'base.html'
        
        return context

    def post(self, request, *args, **kwargs):
        service = ChatService(self.request.user)
        room = self.get_object() # Verifies access
        
        content = request.POST.get('content')
        attachment = request.FILES.get('attachment')
        
        if content or attachment:
            service.send_message(room.id, content, attachment)
        
        return redirect('chat:room', project_id=room.project.id)

        return redirect('chat:room', project_id=room.project.id)

class ClientChatView(LoginRequiredMixin, DetailView):
    template_name = "chat/room.html"
    context_object_name = "room"
    
    def get_object(self):
        service = ChatService(self.request.user)
        # Pass client_id here
        return service.get_room(client_id=self.kwargs['client_id'])
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        service = ChatService(self.request.user)
        context['messages'] = service.get_messages(self.object.id)
        context['client'] = self.object.client
        context['chat_type'] = 'client'
        
        # Determine base template
        if self.request.user.roles.filter(name='Client').exists():
            context['base_template'] = 'base/base_portal.html'
        else:
            context['base_template'] = 'base/base_custom.html'
        
        return context

    def post(self, request, *args, **kwargs):
        service = ChatService(self.request.user)
        room = self.get_object() # Verifies access
        
        content = request.POST.get('content')
        attachment = request.FILES.get('attachment')
        
        if content or attachment:
            service.send_message(room.id, content, attachment)
        
        return redirect('chat:client_room', client_id=room.client.id)

class ChatAPIView(LoginRequiredMixin, View):
    def get(self, request, project_id):
        # Return JSON messages for polling
        service = ChatService(request.user)
        try:
            room = service.get_room(project_id)
            messages = service.get_messages(room.id)
            data = [{
                'sender': m.sender.get_full_name() or m.sender.email,
                'content': m.content,
                'created_at': m.created_at.strftime("%H:%M"),
                'is_me': m.sender == request.user
            } for m in messages]
            return JsonResponse({'messages': data})
        except Exception as e:
             return JsonResponse({'error': str(e)}, status=403)
