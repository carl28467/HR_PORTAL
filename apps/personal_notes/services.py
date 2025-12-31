from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from .models import PersonalNote

class PersonalNoteService:
    @staticmethod
    def create_note(user, data):
        return PersonalNote.objects.create(user=user, **data)

    @staticmethod
    def update_note(user, note, data):
        if note.user != user:
            raise PermissionDenied("You do not have permission to update this note.")
        
        for key, value in data.items():
            setattr(note, key, value)
        note.save()
        return note

    @staticmethod
    def delete_note(user, note):
        if note.user != user:
            raise PermissionDenied("You do not have permission to delete this note.")
        note.delete()

    @staticmethod
    def get_user_notes(user):
        return PersonalNote.objects.filter(user=user).order_by('-updated_at')

    @staticmethod
    def get_note_by_id(user, note_id):
        note = get_object_or_404(PersonalNote, id=note_id)
        if note.user != user:
            raise PermissionDenied("You do not have permission to view this note.")
        return note
