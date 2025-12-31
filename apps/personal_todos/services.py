from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from .models import PersonalTodo

class PersonalTodoService:
    @staticmethod
    def create_todo(user, data):
        """
        Creates a new todo for the user.
        data matches the model fields: title, description, due_date, is_completed
        """
        return PersonalTodo.objects.create(user=user, **data)

    @staticmethod
    def update_todo(user, todo, data):
        """
        Updates a todo if it belongs to the user.
        """
        if todo.user != user:
            raise PermissionDenied("You do not have permission to update this todo.")
        
        for key, value in data.items():
            setattr(todo, key, value)
        todo.save()
        return todo

    @staticmethod
    def delete_todo(user, todo):
        """
        Deletes a todo if it belongs to the user.
        """
        if todo.user != user:
            raise PermissionDenied("You do not have permission to delete this todo.")
        todo.delete()

    @staticmethod
    def get_user_todos(user):
        """
        Returns all todos for the specific user.
        """
        return PersonalTodo.objects.filter(user=user).order_by('-created_at')

    @staticmethod
    def get_todo_by_id(user, todo_id):
        """
        Retrieves a todo by ID, enforcing ownership.
        """
        todo = get_object_or_404(PersonalTodo, id=todo_id)
        if todo.user != user:
            raise PermissionDenied("You do not have permission to view this todo.")
        return todo
