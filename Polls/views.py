from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Poll, Choice, Vote

def poll_list(request):
    polls = Poll.objects.filter(is_active=True).order_by('-created_at')
    return render(request, 'polls/poll_list.html', {'polls': polls})

def poll_detail(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id, is_active=True)
    
    if not request.session.session_key:
        request.session.create()
    
    has_voted = Vote.objects.filter(
        poll=poll, 
        session_key=request.session.session_key
    ).exists()
    
    return render(request, 'polls/poll_detail.html', {
        'poll': poll,
        'has_voted': has_voted
    })

@require_POST
def vote(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id, is_active=True)
    
    if not request.session.session_key:
        request.session.create()
    
    if Vote.objects.filter(poll=poll, session_key=request.session.session_key).exists():
        messages.error(request, 'You have already voted on this poll.')
        return redirect('poll_detail', poll_id=poll.id)
    
    choice_id = request.POST.get('choice')
    if not choice_id:
        messages.error(request, 'Please select a choice.')
        return redirect('poll_detail', poll_id=poll.id)
    
    try:
        choice = poll.choices.get(id=choice_id)
        choice.votes += 1
        choice.save()
        
        Vote.objects.create(
            poll=poll,
            ip_address=request.META.get('REMOTE_ADDR'),
            session_key=request.session.session_key
        )
        
        messages.success(request, 'Your vote has been recorded!')
    except Choice.DoesNotExist:
        messages.error(request, 'Invalid choice selected.')
    
    return redirect('poll_detail', poll_id=poll.id)

def poll_results(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id)
    return render(request, 'polls/poll_results.html', {'poll': poll})

def admin_polls(request):
    polls = Poll.objects.all().order_by('-created_at')
    return render(request, 'polls/admin_polls.html', {'polls': polls})

def admin_add_poll(request):
    if request.method == 'POST':
        question = request.POST.get('question')
        choices = request.POST.getlist('choices')
        
        if question and len(choices) >= 2:
            poll = Poll.objects.create(question=question)
            for choice_text in choices:
                if choice_text.strip():
                    Choice.objects.create(poll=poll, text=choice_text.strip())
            messages.success(request, 'Poll created successfully!')
            return redirect('admin_polls')
        else:
            messages.error(request, 'Please provide a question and at least 2 choices.')
    
    return render(request, 'polls/admin_add_poll.html')

def admin_edit_poll(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id)
    
    if request.method == 'POST':
        question = request.POST.get('question')
        poll.question = question
        poll.save()
        
        existing_choices = {str(choice.id): choice for choice in poll.choices.all()}
        choice_ids = request.POST.getlist('choice_ids')
        choice_texts = request.POST.getlist('choice_texts')
        
        for i, choice_text in enumerate(choice_texts):
            if i < len(choice_ids) and choice_ids[i] in existing_choices:
                existing_choices[choice_ids[i]].text = choice_text
                existing_choices[choice_ids[i]].save()
            elif choice_text.strip():
                Choice.objects.create(poll=poll, text=choice_text.strip())
        
        messages.success(request, 'Poll updated successfully!')
        return redirect('admin_polls')
    
    return render(request, 'polls/admin_edit_poll.html', {'poll': poll})

def admin_delete_poll(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id)
    
    if request.method == 'POST':
        poll.delete()
        messages.success(request, 'Poll deleted successfully!')
        return redirect('admin_polls')
    
    return render(request, 'polls/admin_delete_poll.html', {'poll': poll})

def admin_toggle_poll(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id)
    poll.is_active = not poll.is_active
    poll.save()
    
    status = 'activated' if poll.is_active else 'deactivated'
    messages.success(request, f'Poll {status} successfully!')
    return redirect('admin_polls')
