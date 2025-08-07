from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required


def user_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, email=email, password=password)

        if user is not None:
            if user.role == 'employee' and user.status == 'inactive':
                messages.error(request, 'Your account is inactive. Please contact the administrator.')
                return redirect('login')
            
            login(request, user)
            if user.role == 'admin':
                return redirect('adminportal:dashboard')  # assuming no namespace for admin
            elif user.role == 'employee':
                return redirect('employeeportal:employee_dashboard')  # updated with namespace
            else:
                messages.error(request, 'Invalid role assigned.')
        else:
            messages.error(request, 'Invalid email or password.')

    return render(request, 'login.html')


@login_required
def user_logout(request):
    logout(request)
    messages.success(request, '✅ You have been logged out successfully.')
    return redirect('login')


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.hashers import make_password
from .models import User, Comment  # make sure this is your custom User model
from django.http import JsonResponse

from .models import User, Client # make sure this is your custom User model and import Client

def signup_client(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        username = request.POST.get('username')
        phone = request.POST.get('phone') # Get phone number
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('signup_client')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect('signup_client')

        user = User.objects.create(
            email=email,
            username=username,
            role='client',
            password=make_password(password),
        )
        
        # Create a Client object
        Client.objects.create(
            name=username, # Using username as client name
            email=email,
            phone=phone,
        )

        login(request, user)
        messages.success(request, "Account created successfully!")
        return redirect('login')

    return render(request, 'signup_client.html')


@login_required
def toggle_bookmark(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    user = request.user

    if user in comment.bookmarked_by.all():
        comment.bookmarked_by.remove(user)
        bookmarked = False
    else:
        comment.bookmarked_by.add(user)
        bookmarked = True

    return JsonResponse({'bookmarked': bookmarked})


@login_required
def toggle_pin(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    
    if request.user.role != 'admin':
        return JsonResponse({'error': 'You do not have permission to perform this action.'}, status=403)

    comment.is_pinned = not comment.is_pinned
    comment.save()

    return JsonResponse({'is_pinned': comment.is_pinned})


@login_required
def toggle_like(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    user = request.user

    if user in comment.likes.all():
        comment.likes.remove(user)
        liked = False
    else:
        comment.likes.add(user)
        liked = True

    return JsonResponse({'liked': liked, 'likes_count': comment.likes.count()})
