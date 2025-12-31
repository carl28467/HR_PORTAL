from django.views.generic import View
from django.shortcuts import get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.mixins import LoginRequiredMixin
from .services import ChatService
from .models import TeamMessage

class TeamChatAPI(LoginRequiredMixin, View):
    def get(self, request, team_id):
        # Return messages
        try:
            service = ChatService(request.user)
            messages = service.get_messages(team_id)
            data = [{
                'id': msg.id,
                'sender': msg.sender.get_full_name() or msg.sender.email,
                'message': msg.message,
                'created_at': msg.created_at.strftime('%Y-%m-%d %H:%M')
            } for msg in messages]
            return JsonResponse({'messages': data})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=403)

    def post(self, request, team_id):
        # Post message
        message = request.POST.get('message')
        if not message:
            return JsonResponse({'error': 'Message required'}, status=400)
            
        try:
            service = ChatService(request.user)
            service.send_message(team_id, message)
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=403)
