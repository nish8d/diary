import calendar
from datetime import datetime
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from .models import DiaryEntry, UserProfile
from .forms import DiaryEntryForm, UserForm, ProfileForm

@login_required(login_url='/login/')
def diary_list(request):
    entries = DiaryEntry.objects.filter(user=request.user).order_by('-entry_date', '-created_at')
    return render(request, 'diary/diary_list.html', {'entries': entries})

@login_required(login_url='/login/')
def diary_detail(request, pk):
    entry = get_object_or_404(DiaryEntry, pk=pk, user=request.user)
    return render(request, 'diary/diary_detail.html', {'entry': entry})

@login_required
def diary_create(request):
    initial_data = {}
    date_param = request.GET.get('date')
    if date_param:
        try:
            initial_data['entry_date'] = datetime.strptime(date_param, '%Y-%m-%d').date()
        except ValueError:
            pass  # Invalid date, ignore

    if request.method == 'POST':
        form = DiaryEntryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.user = request.user
            entry.save()
            messages.success(request, 'Diary entry created successfully!')
            return redirect('diary_list')
    else:
        form = DiaryEntryForm(initial=initial_data)
    return render(request, 'diary/diary_form.html', {'form': form, 'title': 'Create Diary Entry'})

@login_required
def diary_update(request, pk):
    entry = get_object_or_404(DiaryEntry, pk=pk, user=request.user)
    if request.method == 'POST':
        form = DiaryEntryForm(request.POST, instance=entry)
        if form.is_valid():
            form.save()
            messages.success(request, 'Diary entry updated successfully!')
            return redirect('diary_detail', pk=entry.pk)
    else:
        form = DiaryEntryForm(instance=entry)
    return render(request, 'diary/diary_form.html', {'form': form, 'title': 'Update Diary Entry'})

@login_required
def diary_delete(request, pk):
    entry = get_object_or_404(DiaryEntry, pk=pk, user=request.user)
    if request.method == 'POST':
        entry.delete()
        messages.success(request, 'Diary entry deleted successfully!')
        return redirect('diary_list')
    return render(request, 'diary/diary_confirm_delete.html', {'entry': entry})

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('diary_list')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'diary/login.html')

def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        password2 = request.POST['password2']
        email = request.POST['email']
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        if password == password2:
            from django.contrib.auth.models import User
            try:
                user = User.objects.create_user(username=username, password=password, email=email, first_name=first_name, last_name=last_name)
                UserProfile.objects.create(user=user)
                login(request, user)
                return redirect('diary_list')
            except:
                messages.error(request, 'Username already exists.')
        else:
            messages.error(request, 'Passwords do not match.')
    return render(request, 'diary/register.html')

@login_required(login_url='/login/')
def diary_calendar(request):
    year = int(request.GET.get('year', datetime.now().year))
    month = int(request.GET.get('month', datetime.now().month))

    # Calculate start and end dates for the month
    from datetime import date
    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)

    # Get entries for the user in the current month
    entries = DiaryEntry.objects.filter(
        user=request.user,
        entry_date__gte=start_date,
        entry_date__lt=end_date
    )

    # Create a set of days with entries
    entry_days = set(entry.entry_date.day for entry in entries)

    # Generate calendar
    cal = calendar.monthcalendar(year, month)
    month_name = calendar.month_name[month]

    # Calculate previous and next month
    prev_month = month - 1 if month > 1 else 12
    prev_year = year if month > 1 else year - 1
    next_month = month + 1 if month < 12 else 1
    next_year = year if month < 12 else year + 1

    context = {
        'calendar': cal,
        'month_name': month_name,
        'year': year,
        'month': month,
        'entry_days': entry_days,
        'prev_year': prev_year,
        'prev_month': prev_month,
        'next_year': next_year,
        'next_month': next_month,
    }
    return render(request, 'diary/diary_calendar.html', context)

@login_required(login_url='/login/')
def diary_entries_by_date(request, year, month, day):
    date = datetime(int(year), int(month), int(day)).date()
    entries = DiaryEntry.objects.filter(
        user=request.user,
        entry_date=date
    ).order_by('-created_at')
    return render(request, 'diary/diary_entries_by_date.html', {
        'entries': entries,
        'date': date
    })

@login_required
def profile_view(request):
    profile = UserProfile.objects.filter(user=request.user).first()
    if not profile:
        profile = UserProfile.objects.create(user=request.user)
    return render(request, 'diary/profile.html', {'profile': profile})

@login_required
def profile_edit(request):
    profile = UserProfile.objects.filter(user=request.user).first()
    if not profile:
        profile = UserProfile.objects.create(user=request.user)
    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        user_form = UserForm(instance=request.user)
        profile_form = ProfileForm(instance=profile)
    return render(request, 'diary/profile_edit.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })

def logout_view(request):
    logout(request)
    return redirect('login')
