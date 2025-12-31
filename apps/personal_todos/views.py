from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from .services import PersonalTodoService
from .forms import PersonalTodoForm

@login_required
def todo_list(request):
    todos = PersonalTodoService.get_user_todos(request.user)
    form = PersonalTodoForm()
    if request.method == "POST":
        form = PersonalTodoForm(request.POST)
        if form.is_valid():
            PersonalTodoService.create_todo(request.user, form.cleaned_data)
            return redirect('personal_todos:list')
    
    return render(request, 'personal_todos/todo_list.html', {'todos': todos, 'form': form})

@login_required
def todo_update(request, todo_id):
    todo = PersonalTodoService.get_todo_by_id(request.user, todo_id)
    
    # Handle quick toggle from list view (POST only with specific flag)
    if request.method == "POST" and 'toggle_complete' in request.POST:
        is_completed = not todo.is_completed
        PersonalTodoService.update_todo(request.user, todo, {'is_completed': is_completed})
        return redirect('personal_todos:list')

    # Handle full update (GET/POST)
    if request.method == "POST":
        form = PersonalTodoForm(request.POST, instance=todo)
        if form.is_valid():
            PersonalTodoService.update_todo(request.user, todo, form.cleaned_data)
            return redirect('personal_todos:list')
    else:
        form = PersonalTodoForm(instance=todo)
    
    return render(request, 'personal_todos/todo_form.html', {'form': form, 'title': 'Edit To-Do'})

@login_required
@require_http_methods(["POST"])
def todo_delete(request, todo_id):
    todo = PersonalTodoService.get_todo_by_id(request.user, todo_id)
    PersonalTodoService.delete_todo(request.user, todo)
    return redirect('personal_todos:list')
