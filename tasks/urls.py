from django.urls import path
from . import views

urlpatterns = [
    path('', views.task_list, name='task_list'),
    path('<int:task_id>/', views.task_detail, name='task_detail'),
    path('<int:task_id>/upload-recording/', views.upload_task_recording, name='upload_task_recording'),
    path('<int:task_id>/upload-attachment/', views.upload_task_attachment, name='upload_task_attachment'),
    path('<int:task_id>/subtasks/', views.task_subtasks, name='task_subtasks'),
    path('<int:task_id>/notes/', views.task_notes, name='task_notes'),
    path('<int:task_id>/reminders/', views.task_reminders, name='task_reminders'),
    path('subtasks/<int:subtask_id>/', views.subtask_detail, name='subtask_detail'),
]