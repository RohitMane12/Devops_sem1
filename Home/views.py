from django.shortcuts import render, redirect, get_object_or_404
from .models import Event
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .forms import EventForm
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_GET, require_POST, require_http_methods
from datetime import date

# Home page - list events
@require_GET
def home(request):
    events = Event.objects.all().order_by('-date')
    return render(request, 'home.html', {'events': events})

# User registration
@require_http_methods(["GET", "POST"])
def register(request):
    if request.method == "POST":
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        if not username or not password:
            messages.error(request, "Username and password cannot be empty.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
        else:
            user = User.objects.create_user(username=username, password=password)
            messages.success(request, "Registration successful! Please log in.")
            return redirect('login')

    return render(request, 'register.html')

# User login
@require_http_methods(["GET", "POST"])
def login_user(request):
    if request.method == "POST":
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'login.html')

# Logout
@require_GET
def logout_user(request):
    logout(request)
    return redirect('home')

# Admin dashboard - list events
@staff_member_required
@require_GET
def admin_dashboard(request):
    events = Event.objects.all().order_by('-date')
    return render(request, 'home/admin/dashboard.html', {'events': events})

# Create event
@staff_member_required
@require_http_methods(["GET", "POST"])
def create_event(request):
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Event created successfully.')
            return redirect('admin_dashboard')
        # If form is invalid, fall through to render with errors
    else:
        form = EventForm()

    return render(request, 'home/admin/event_form.html', {
        'form': form,
        'action': 'Create',
        'today_date': date.today()
    })

# Update event
@staff_member_required
@require_http_methods(["GET", "POST"])
def update_event(request, pk):
    event = get_object_or_404(Event, pk=pk)

    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, 'Event updated successfully.')
            return redirect('admin_dashboard')
        # If form is invalid, fall through to render with errors
    else:
        form = EventForm(instance=event)

    return render(request, 'home/admin/event_form.html', {
        'form': form,
        'action': 'Update',
        'event': event,
        'today_date': date.today()
    })

# Delete event
@staff_member_required
@require_http_methods(["GET", "POST"])
def delete_event(request, pk):
    event = get_object_or_404(Event, pk=pk)

    if request.method == 'POST':
        event.delete()
        messages.success(request, 'Event deleted successfully.')
        return redirect('admin_dashboard')

    return render(request, 'home/admin/confirm_delete.html', {'event': event})
