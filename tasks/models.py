from django.db import models
from django.utils import timezone
from users.models import User


class TaskStatus(models.TextChoices):
    IN_TRANSIT = 'in_transit', 'In Transit'
    ONGOING = 'ongoing', 'Ongoing'
    COMPLETED = 'completed', 'Completed'
    ARCHIVED = 'archived', 'Archived'
    ON_HOLD = 'on_hold', 'On Hold'


class Task(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    recording = models.CharField(max_length=255, blank=True, null=True)  # single recording file path
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='assigned_tasks'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_tasks'
    )
    timeline = models.DateTimeField(blank=True, null=True)
    task_status = models.CharField(
        max_length=20,
        choices=TaskStatus.choices,
        default=TaskStatus.IN_TRANSIT
    )
    created_date = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'tasks'

    def __str__(self):
        return self.title

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'recording': self.recording,
            'assigned_to_id': self.assigned_to_id,
            'created_by_id': self.created_by_id,
            'timeline': self.timeline.isoformat() if self.timeline else None,
            'task_status': self.task_status,
            'created_date': self.created_date.isoformat() if self.created_date else None,
            'assigned_to': self.assigned_to.to_dict() if self.assigned_to else None,
            'created_by': self.created_by.to_dict() if self.created_by else None,
        }


class TaskAttachment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='attachments')
    filename = models.CharField(max_length=255)
    file_path = models.CharField(max_length=500)
    file_size = models.IntegerField(blank=True, null=True)
    content_type = models.CharField(max_length=100, blank=True, null=True)
    uploaded_date = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'task_attachments'

    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'filename': self.filename,
            'file_path': self.file_path,
            'file_size': self.file_size,
            'content_type': self.content_type,
            'uploaded_date': self.uploaded_date.isoformat() if self.uploaded_date else None,
        }


class TaskTag(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='tags')
    tag_name = models.CharField(max_length=100)

    class Meta:
        db_table = 'task_tags'

    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'tag_name': self.tag_name,
        }


class SubTask(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='subtasks')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_subtasks'
    )
    recording = models.CharField(max_length=255, blank=True, null=True)
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='assigned_subtasks'
    )
    timeline = models.DateTimeField(blank=True, null=True)
    status = models.CharField(
        max_length=20,
        choices=TaskStatus.choices,
        default=TaskStatus.IN_TRANSIT
    )
    created_date = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'subtasks'

    def __str__(self):
        return f"{self.task.title} - {self.title}"

    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'title': self.title,
            'description': self.description,
            'created_by_id': self.created_by_id,
            'recording': self.recording,
            'assigned_to_id': self.assigned_to_id,
            'timeline': self.timeline.isoformat() if self.timeline else None,
            'status': self.status,
            'created_date': self.created_date.isoformat() if self.created_date else None,
            'assigned_to': self.assigned_to.to_dict() if self.assigned_to else None,
            'created_by': self.created_by.to_dict() if self.created_by else None,
        }


class SubTaskAttachment(models.Model):
    subtask = models.ForeignKey(SubTask, on_delete=models.CASCADE, related_name='attachments')
    filename = models.CharField(max_length=255)
    file_path = models.CharField(max_length=500)
    file_size = models.IntegerField(blank=True, null=True)
    content_type = models.CharField(max_length=100, blank=True, null=True)
    uploaded_date = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'subtask_attachments'

    def to_dict(self):
        return {
            'id': self.id,
            'subtask_id': self.subtask_id,
            'filename': self.filename,
            'file_path': self.file_path,
            'file_size': self.file_size,
            'content_type': self.content_type,
            'uploaded_date': self.uploaded_date.isoformat() if self.uploaded_date else None,
        }


class SubTaskTag(models.Model):
    subtask = models.ForeignKey(SubTask, on_delete=models.CASCADE, related_name='tags')
    tag_name = models.CharField(max_length=100)

    class Meta:
        db_table = 'subtask_tags'

    def to_dict(self):
        return {
            'id': self.id,
            'subtask_id': self.subtask_id,
            'tag_name': self.tag_name,
        }


class TaskReminder(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='reminders')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='task_reminders')
    reminder_time = models.DateTimeField()
    message = models.TextField(blank=True, null=True)
    is_sent = models.BooleanField(default=False)
    created_date = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'task_reminders'

    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'user_id': self.user_id,
            'reminder_time': self.reminder_time.isoformat() if self.reminder_time else None,
            'message': self.message,
            'is_sent': self.is_sent,
            'created_date': self.created_date.isoformat() if self.created_date else None,
        }


class SubTaskReminder(models.Model):
    subtask = models.ForeignKey(SubTask, on_delete=models.CASCADE, related_name='reminders')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subtask_reminders')
    reminder_time = models.DateTimeField()
    message = models.TextField(blank=True, null=True)
    is_sent = models.BooleanField(default=False)
    created_date = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'subtask_reminders'

    def to_dict(self):
        return {
            'id': self.id,
            'subtask_id': self.subtask_id,
            'user_id': self.user_id,
            'reminder_time': self.reminder_time.isoformat() if self.reminder_time else None,
            'message': self.message,
            'is_sent': self.is_sent,
            'created_date': self.created_date.isoformat() if self.created_date else None,
        }


class TaskNote(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='notes')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='task_notes')
    note = models.TextField()
    created_date = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'task_notes'

    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'user_id': self.user_id,
            'note': self.note,
            'created_date': self.created_date.isoformat() if self.created_date else None,
            'user': self.user.to_dict() if self.user else None,
        }
