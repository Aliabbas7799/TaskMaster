from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from .models import User, UserRole, UserStatus, Gender


@api_view(['GET'])
def home(request):
    """Home page with API documentation"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Task Management System - Django</title>
        <link href="https://cdn.replit.com/agent/bootstrap-agent-dark-theme.min.css" rel="stylesheet">
    </head>
    <body>
        <div class="container mt-5">
            <div class="row justify-content-center">
                <div class="col-md-8">
                    <div class="card">
                        <div class="card-header">
                            <h1 class="card-title mb-0">Task Management System - Django</h1>
                        </div>
                        <div class="card-body">
                            <p class="card-text">Welcome to the Django Task Management System API. All endpoints are ready:</p>
                            
                            <h5>User Management</h5>
                            <ul>
                                <li><code>GET /api/users/</code> - Get all users</li>
                                <li><code>POST /api/users/</code> - Create new user</li>
                                <li><code>GET /api/users/{id}/</code> - Get specific user</li>
                                <li><code>PUT /api/users/{id}/</code> - Update user</li>
                                <li><code>DELETE /api/users/{id}/</code> - Delete user</li>
                            </ul>
                            
                            <h5>Task Management</h5>
                            <ul>
                                <li><code>GET /api/tasks/</code> - Get all tasks</li>
                                <li><code>POST /api/tasks/</code> - Create new task</li>
                                <li><code>GET /api/tasks/{id}/</code> - Get specific task</li>
                                <li><code>PUT /api/tasks/{id}/</code> - Update task</li>
                                <li><code>DELETE /api/tasks/{id}/</code> - Delete task</li>
                            </ul>
                            
                            <h5>File Upload & More</h5>
                            <ul>
                                <li><code>POST /api/tasks/{id}/upload-recording/</code> - Upload task recording</li>
                                <li><code>POST /api/tasks/{id}/upload-attachment/</code> - Upload task attachment</li>
                                <li><code>GET /api/tasks/{id}/subtasks/</code> - Get task subtasks</li>
                                <li><code>POST /api/tasks/{id}/subtasks/</code> - Create subtask</li>
                                <li><code>GET /api/tasks/{id}/notes/</code> - Get task notes</li>
                                <li><code>POST /api/tasks/{id}/notes/</code> - Create task note</li>
                                <li><code>GET /api/tasks/{id}/reminders/</code> - Get task reminders</li>
                                <li><code>POST /api/tasks/{id}/reminders/</code> - Create task reminder</li>
                            </ul>
                            
                            <div class="alert alert-success mt-4">
                                <strong>Django System Ready:</strong> All models created with PostgreSQL backend. 
                                User management, task hierarchy, file attachments, and reminder systems are operational.
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    from django.http import HttpResponse
    return HttpResponse(html_content)


@api_view(['GET', 'POST'])
def user_list(request):
    """List users or create new user"""
    if request.method == 'GET':
        users = User.objects.filter(is_deleted=False)
        
        # Apply filters
        role = request.GET.get('role')
        user_status = request.GET.get('status')
        
        if role:
            users = users.filter(role=role)
        if user_status:
            users = users.filter(status=user_status)
        
        # Pagination
        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('per_page', 20)
        result_page = paginator.paginate_queryset(users, request)
        
        return paginator.get_paginated_response([user.to_dict() for user in result_page])
    
    elif request.method == 'POST':
        data = request.data
        
        # Check if user already exists
        if User.objects.filter(email_id=data.get('email_id')).exists():
            return Response({'error': 'User with this email already exists'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        if User.objects.filter(employee_id=data.get('employee_id')).exists():
            return Response({'error': 'User with this employee ID already exists'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User(
                employee_id=data['employee_id'],
                first_name=data['first_name'],
                last_name=data['last_name'],
                email_id=data['email_id'],
                phone=data.get('phone'),
                dial_code=data.get('dial_code'),
                role=data.get('role', UserRole.TASK_OWNER),
                is_admin=data.get('is_admin', False),
                reporting_manager_id=data.get('reporting_manager_id'),
                status=data.get('status', UserStatus.ACTIVE),
                gender=data.get('gender')
            )
            user.set_password(data['password'])
            user.save()
            
            return Response({
                'message': 'User created successfully',
                'user': user.to_dict()
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({'error': str(e)}, 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'PUT', 'DELETE'])
def user_detail(request, user_id):
    """Get, update, or delete a specific user"""
    user = get_object_or_404(User, id=user_id, is_deleted=False)
    
    if request.method == 'GET':
        return Response(user.to_dict())
    
    elif request.method == 'PUT':
        data = request.data
        
        try:
            # Update fields
            for field in ['first_name', 'last_name', 'email_id', 'phone', 'dial_code', 
                         'reporting_manager_id', 'image']:
                if field in data:
                    setattr(user, field, data[field])
            
            if 'role' in data:
                user.role = data['role']
            if 'status' in data:
                user.status = data['status']
            if 'gender' in data:
                user.gender = data['gender']
            if 'is_admin' in data:
                user.is_admin = data['is_admin']
            if 'is_blocked' in data:
                user.is_blocked = data['is_blocked']
            if 'password' in data:
                user.set_password(data['password'])
            
            user.save()
            return Response({
                'message': 'User updated successfully',
                'user': user.to_dict()
            })
            
        except Exception as e:
            return Response({'error': str(e)}, 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    elif request.method == 'DELETE':
        try:
            user.is_deleted = True
            user.save()
            return Response({'message': 'User deleted successfully'})
        except Exception as e:
            return Response({'error': str(e)}, 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
