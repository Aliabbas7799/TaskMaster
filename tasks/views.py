from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_datetime
from .models import (
    Task, SubTask, TaskAttachment, SubTaskAttachment,
    TaskTag, SubTaskTag, TaskReminder, SubTaskReminder,
    TaskNote, TaskStatus
)
from users.models import User
import os
import uuid
from django.core.files.storage import default_storage
from django.conf import settings


def save_uploaded_file(file, subfolder=''):
    """Save uploaded file with unique filename"""
    # Generate unique filename
    filename = file.name
    name, ext = os.path.splitext(filename)
    unique_filename = f"{name}_{uuid.uuid4().hex[:8]}{ext}"
    
    # Create full path
    if subfolder:
        file_path = os.path.join(subfolder, unique_filename)
    else:
        file_path = unique_filename
    
    # Save file
    saved_path = default_storage.save(file_path, file)
    return saved_path


@api_view(['GET', 'POST'])
def task_list(request):
    """List tasks or create new task"""
    if request.method == 'GET':
        tasks = Task.objects.all()
        
        # Apply filters
        task_status = request.GET.get('status')
        assigned_to = request.GET.get('assigned_to')
        created_by = request.GET.get('created_by')
        
        if task_status:
            tasks = tasks.filter(task_status=task_status)
        if assigned_to:
            tasks = tasks.filter(assigned_to_id=assigned_to)
        if created_by:
            tasks = tasks.filter(created_by_id=created_by)
        
        # Pagination
        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('per_page', 20)
        result_page = paginator.paginate_queryset(tasks, request)
        
        return paginator.get_paginated_response([task.to_dict() for task in result_page])
    
    elif request.method == 'POST':
        data = request.data
        
        try:
            task = Task(
                title=data['title'],
                description=data.get('description'),
                assigned_to_id=data['assigned_to_id'],
                created_by_id=data['created_by_id'],
                timeline=parse_datetime(data['timeline']) if data.get('timeline') else None,
                task_status=data.get('task_status', TaskStatus.IN_TRANSIT)
            )
            task.save()
            
            # Add tags if provided
            if data.get('tags'):
                for tag_name in data['tags']:
                    TaskTag.objects.create(task=task, tag_name=tag_name)
            
            return Response({
                'message': 'Task created successfully',
                'task': task.to_dict()
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({'error': str(e)}, 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'PUT', 'DELETE'])
def task_detail(request, task_id):
    """Get, update, or delete a specific task"""
    task = get_object_or_404(Task, id=task_id)
    
    if request.method == 'GET':
        return Response(task.to_dict())
    
    elif request.method == 'PUT':
        data = request.data
        
        try:
            # Update fields
            for field in ['title', 'description', 'assigned_to_id']:
                if field in data:
                    setattr(task, field, data[field])
            
            if 'timeline' in data:
                task.timeline = parse_datetime(data['timeline']) if data['timeline'] else None
            if 'task_status' in data:
                task.task_status = data['task_status']
            
            # Update tags if provided  
            if 'tags' in data:
                task.tags.all().delete()
                for tag_name in data['tags']:
                    TaskTag.objects.create(task=task, tag_name=tag_name)
            
            task.save()
            return Response({
                'message': 'Task updated successfully',
                'task': task.to_dict()
            })
            
        except Exception as e:
            return Response({'error': str(e)}, 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    elif request.method == 'DELETE':
        try:
            task.delete()
            return Response({'message': 'Task deleted successfully'})
        except Exception as e:
            return Response({'error': str(e)}, 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def upload_task_recording(request, task_id):
    """Upload recording for a task"""
    task = get_object_or_404(Task, id=task_id)
    
    if 'recording' not in request.FILES:
        return Response({'error': 'No recording file provided'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    file = request.FILES['recording']
    if not file.name:
        return Response({'error': 'No file selected'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    try:
        file_path = save_uploaded_file(file, 'recordings')
        task.recording = file_path
        task.save()
        
        return Response({
            'message': 'Recording uploaded successfully',
            'file_path': file_path
        })
        
    except Exception as e:
        return Response({'error': str(e)}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def upload_task_attachment(request, task_id):
    """Upload attachment for a task"""
    task = get_object_or_404(Task, id=task_id)
    
    if 'attachment' not in request.FILES:
        return Response({'error': 'No attachment file provided'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    file = request.FILES['attachment']
    if not file.name:
        return Response({'error': 'No file selected'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    try:
        file_path = save_uploaded_file(file, 'attachments')
        
        attachment = TaskAttachment.objects.create(
            task=task,
            filename=file.name,
            file_path=file_path,
            file_size=file.size,
            content_type=file.content_type
        )
        
        return Response({
            'message': 'Attachment uploaded successfully',
            'attachment': attachment.to_dict()
        })
        
    except Exception as e:
        return Response({'error': str(e)}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'POST'])
def task_subtasks(request, task_id):
    """Get subtasks for a task or create new subtask"""
    task = get_object_or_404(Task, id=task_id)
    
    if request.method == 'GET':
        subtasks = task.subtasks.all()
        return Response([subtask.to_dict() for subtask in subtasks])
    
    elif request.method == 'POST':
        data = request.data
        
        try:
            subtask = SubTask.objects.create(
                task=task,
                title=data['title'],
                description=data.get('description'),
                created_by_id=data['created_by_id'],
                assigned_to_id=data['assigned_to_id'],
                timeline=parse_datetime(data['timeline']) if data.get('timeline') else None,
                status=data.get('status', TaskStatus.IN_TRANSIT)
            )
            
            # Add tags if provided
            if data.get('tags'):
                for tag_name in data['tags']:
                    SubTaskTag.objects.create(subtask=subtask, tag_name=tag_name)
            
            return Response({
                'message': 'Subtask created successfully',
                'subtask': subtask.to_dict()
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({'error': str(e)}, 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'POST'])
def task_notes(request, task_id):
    """Get notes for a task or create new note"""
    task = get_object_or_404(Task, id=task_id)
    
    if request.method == 'GET':
        notes = task.notes.all()
        return Response([note.to_dict() for note in notes])
    
    elif request.method == 'POST':
        data = request.data
        
        try:
            note = TaskNote.objects.create(
                task=task,
                user_id=data['user_id'],
                note=data['note']
            )
            
            return Response({
                'message': 'Note created successfully',
                'note': note.to_dict()
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({'error': str(e)}, 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'POST'])
def task_reminders(request, task_id):
    """Get reminders for a task or create new reminder"""
    task = get_object_or_404(Task, id=task_id)
    
    if request.method == 'GET':
        reminders = task.reminders.all()
        return Response([reminder.to_dict() for reminder in reminders])
    
    elif request.method == 'POST':
        data = request.data
        
        try:
            reminder = TaskReminder.objects.create(
                task=task,
                user_id=data['user_id'],
                reminder_time=parse_datetime(data['reminder_time']),
                message=data.get('message')
            )
            
            return Response({
                'message': 'Reminder created successfully',
                'reminder': reminder.to_dict()
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({'error': str(e)}, 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PUT', 'DELETE'])
def subtask_detail(request, subtask_id):
    """Update or delete a subtask"""
    subtask = get_object_or_404(SubTask, id=subtask_id)
    
    if request.method == 'PUT':
        data = request.data
        
        try:
            # Update fields
            for field in ['title', 'description', 'assigned_to_id']:
                if field in data:
                    setattr(subtask, field, data[field])
            
            if 'timeline' in data:
                subtask.timeline = parse_datetime(data['timeline']) if data['timeline'] else None
            if 'status' in data:
                subtask.status = data['status']
            
            # Update tags if provided
            if 'tags' in data:
                subtask.tags.all().delete()
                for tag_name in data['tags']:
                    SubTaskTag.objects.create(subtask=subtask, tag_name=tag_name)
            
            subtask.save()
            return Response({
                'message': 'Subtask updated successfully',
                'subtask': subtask.to_dict()
            })
            
        except Exception as e:
            return Response({'error': str(e)}, 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    elif request.method == 'DELETE':
        try:
            subtask.delete()
            return Response({'message': 'Subtask deleted successfully'})
        except Exception as e:
            return Response({'error': str(e)}, 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)