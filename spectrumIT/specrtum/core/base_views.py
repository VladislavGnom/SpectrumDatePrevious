from django.shortcuts import render
from django.http import HttpRequest, JsonResponse, HttpResponseBadRequest, HttpResponseNotFound
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from core.models import ChatRoom, UserMessageStorage, UserLikedStatusStorage
from core.utils import get_chats_of_user, get_cur_user, get_user_by_id, create_slug_field_between_two_users

User = get_user_model()

def main_page_view(request: HttpRequest):
    context = {
        'title': 'Spectrum Date'
    }

    return render(request, 'core/main_page.html', context=context)

def chat_user(request: HttpRequest, chat_user: int):

    context = {
        'title': 'Spectrum Date'
    }

    return render(request, 'core/chat_user.html', context=context)

@login_required
def chats(request: HttpRequest):
    cur_user = get_cur_user(request)
    chats_of_user = get_chats_of_user(cur_user)

    context = {
        'title': 'Spectrum Date',
        'chats': chats_of_user,
    }

    return render(request, 'core/chat_user.html', context=context)

@login_required
def search_page_view(request):
    query = request.GET.get('q', '')
    results = []
    
    if query:
        # Search across multiple models
        users = User.objects.filter(
            Q(first_name__icontains=query) | Q(last_name__icontains=query) |  Q(username__icontains=query)
        )
        
        # Combine results
        results = list(users)
    
    # Pagination
    paginator = Paginator(results, 10)  # Show 10 items per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'title': 'Spectrum Date',
        'query': query,
        'results': page_obj,
        'page_obj': page_obj,
        'is_paginated': page_obj.has_other_pages(),
    }
    
    return render(request, 'core/search_page.html', context)

def load_another_user(request: HttpRequest):
    cur_user = get_cur_user(request)
    users = User.objects.all()
    # users = User.objects.all().exclude(username=cur_user.username)

    # Pagination
    paginator = Paginator(users, 1) 
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    if page_obj.has_next():
        next_page = page_obj.next_page_number()
    else:
        next_page = None

    data = {
        'title': 'Spectrum Date',
        'user': list(page_obj.object_list.values())[0] if page_obj else None,
        'has_next': page_obj.has_next(),
        'next_page': next_page,
        'debug': {  # Добавьте эту информацию для отладки
            'total_users': paginator.count,
            'total_pages': paginator.num_pages,
            'current_page': page_obj.number,
        }
    }

    return JsonResponse(data)


@login_required
def slider(request: HttpRequest):
    # currentPage = request.GET.get('page', 1)
    # user_data = requests.get(request.build_absolute_uri(f'/load-another-user?page={currentPage}'))

    context = {
        'title': 'Spectrum Date',
        # 'user': user_data,
    }

    return render(request, 'core/slider_page.html', context=context)

@login_required
def slider_by_id(request: HttpRequest, user_id=None):

    # currentPage = request.GET.get('page', 1)
    # user_data = requests.get(request.build_absolute_uri(f'/load-another-user?page={currentPage}'))
    if not user_id: return HttpResponseNotFound("Ошибка! Не найдено")

    user_data = get_user_by_id(user_id)

    context = {
        'title': 'Spectrum Date',
        'slider_of_user': user_data,
    }

    return render(request, 'core/user_form_page.html', context=context)

def has_liked_status_between_two_users(user1: User, user2: User) -> bool:
    users_search_slug = create_slug_field_between_two_users(user1, user2)

    try:
        liked_status_between_two_users = UserLikedStatusStorage.objects.get(users_search_slug=users_search_slug)
    except:
        liked_status_between_two_users = None

    if liked_status_between_two_users:
        return True
    else:
        return False

def process_creating_new_chat_with_validation(cur_user_id: HttpRequest, target_user_id: int):
    cur_user = get_user_by_id(cur_user_id)
    target_user = get_user_by_id(target_user_id)
 
    if not has_liked_status_between_two_users(cur_user, target_user):
        create_user_liked_status_between_two_users()
    else:
        check_possibility_to_start_new_chat_between_two_users()

def create_user_liked_status_between_two_users():
    ...
    
def check_possibility_to_start_new_chat_between_two_users():
    ...


def create_user_notification(request: HttpRequest, user_id: int):
    # if request.method == 'GET': return HttpResponseBadRequest

    target_user = get_user_by_id(user_id)
    message = request.GET.get('message')

    if not message: return JsonResponse({'status': 500})

    created_message = UserMessageStorage.objects.create(
        target_user=target_user,
        message=message,
    )
    
    if created_message:
        return JsonResponse({'status': 200})
    else:
        return JsonResponse({'status': 500})
    
@login_required
def user_notifications(request):
    cur_user = get_cur_user(request)
    user_notifications = UserMessageStorage.objects.filter(target_user=cur_user)

    context = {
        'title': 'SpectrumDate - Notifications',
        'notifications': user_notifications,
    }

    return render(request, 'core/show_notifications_page.html', context=context) 
