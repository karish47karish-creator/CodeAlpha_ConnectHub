
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .models import Post, Profile, Like, Comment, Follow


# HOME PAGE
def home(request):
    posts = Post.objects.all().order_by('-id')

    for post in posts:
        post.like_count = Like.objects.filter(post=post).count()

        if request.user.is_authenticated:
            post.is_liked = Like.objects.filter(
                post=post,
                user=request.user
            ).exists()
        else:
            post.is_liked = False

    return render(request, 'social/home.html', {
        'posts': posts
    })


# USER REGISTRATION
def register(request):
    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:
            messages.error(request, 'Please enter username and password.')

        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')

        else:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )

            Profile.objects.get_or_create(user=user)

            messages.success(
                request,
                'Registration successful! Please login.'
            )

            return redirect('login')

    return render(request, 'social/register.html')


# USER LOGIN
def user_login(request):

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            messages.success(
                request,
                'Login successful! Welcome to ConnectHub.'
            )

            return redirect('home')

        else:
            messages.error(
                request,
                'Invalid username or password!'
            )

    return render(request, 'social/login.html')


# USER LOGOUT
@login_required
def user_logout(request):

    if request.method == 'POST':

        logout(request)

        messages.success(
            request,
            'You have logged out successfully!'
        )

    return redirect('login')


# MY PROFILE
@login_required
def profile(request):

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        profile.bio = request.POST.get('bio', '')

        if 'profile_picture' in request.FILES:
            profile.profile_picture = request.FILES['profile_picture']

        profile.save()

        messages.success(
            request,
            'Profile updated successfully!'
        )

    return render(request, 'social/profile.html', {
        'profile': profile
    })


# CREATE POST
@login_required
def create_post(request):

    if request.method == 'POST':

        caption = request.POST.get('caption')
        image = request.FILES.get('image')

        if caption and image:

            Post.objects.create(
                user=request.user,
                caption=caption,
                image=image
            )

            messages.success(
                request,
                'Post shared successfully!'
            )

            return redirect('home')

        messages.error(
            request,
            'Please enter a caption and select an image.'
        )

    return render(request, 'social/create_post.html')


# DELETE POST
@login_required
def delete_post(request, post_id):

    if request.method == 'POST':

        post = Post.objects.filter(
            id=post_id,
            user=request.user
        ).first()

        if post:
            post.delete()

            messages.success(
                request,
                'Post deleted successfully!'
            )

        else:
            messages.error(
                request,
                'Post not found!'
            )

    return redirect('home')


# LIKE AND UNLIKE POST
@login_required
def like_post(request, post_id):

    if request.method == 'POST':

        post = get_object_or_404(
            Post,
            id=post_id
        )

        like = Like.objects.filter(
            post=post,
            user=request.user
        ).first()

        if like:
            like.delete()

        else:
            Like.objects.create(
                post=post,
                user=request.user
            )

    return redirect('home')


# ADD COMMENT
@login_required
def add_comment(request, post_id):

    if request.method == 'POST':

        post = get_object_or_404(
            Post,
            id=post_id
        )

        comment_text = request.POST.get('comment', '').strip()

        if comment_text:

            Comment.objects.create(
                post=post,
                user=request.user,
                text=comment_text
            )

    return redirect('home')


# VIEW ANOTHER USER PROFILE
@login_required
def user_profile(request, username):

    profile_user = get_object_or_404(
        User,
        username=username
    )

    posts = Post.objects.filter(
        user=profile_user
    ).order_by('-id')

    is_following = Follow.objects.filter(
        follower=request.user,
        following=profile_user
    ).exists()

    followers_count = Follow.objects.filter(
        following=profile_user
    ).count()

    following_count = Follow.objects.filter(
        follower=profile_user
    ).count()

    return render(request, 'social/user_profile.html', {
        'profile_user': profile_user,
        'posts': posts,
        'is_following': is_following,
        'followers_count': followers_count,
        'following_count': following_count
    })


# FOLLOW AND UNFOLLOW USER
@login_required
def follow_user(request, username):

    profile_user = get_object_or_404(
        User,
        username=username
    )

    if request.method == 'POST' and profile_user != request.user:

        follow = Follow.objects.filter(
            follower=request.user,
            following=profile_user
        )

        if follow.exists():
            follow.delete()

        else:
            Follow.objects.create(
                follower=request.user,
                following=profile_user
            )

    return redirect(
        'user_profile',
        username=username
    )
