from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from .services import PersonalNoteService
from .forms import PersonalNoteForm

@login_required
def note_list(request):
    notes = PersonalNoteService.get_user_notes(request.user)
    return render(request, 'personal_notes/note_list.html', {'notes': notes})

@login_required
def note_create(request):
    if request.method == "POST":
        form = PersonalNoteForm(request.POST)
        if form.is_valid():
            PersonalNoteService.create_note(request.user, form.cleaned_data)
            return redirect('personal_notes:list')
    else:
        form = PersonalNoteForm()
    return render(request, 'personal_notes/note_form.html', {'form': form, 'title': 'Create Note'})

@login_required
def note_update(request, note_id):
    note = PersonalNoteService.get_note_by_id(request.user, note_id)
    if request.method == "POST":
        form = PersonalNoteForm(request.POST, instance=note)
        if form.is_valid():
            PersonalNoteService.update_note(request.user, note, form.cleaned_data)
            return redirect('personal_notes:list')
    else:
        form = PersonalNoteForm(instance=note)
    return render(request, 'personal_notes/note_form.html', {'form': form, 'title': 'Edit Note'})

@login_required
@require_http_methods(["POST"])
def note_delete(request, note_id):
    note = PersonalNoteService.get_note_by_id(request.user, note_id)
    PersonalNoteService.delete_note(request.user, note)
    return redirect('personal_notes:list')
