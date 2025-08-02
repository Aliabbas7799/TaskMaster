from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from django.utils import timezone


class UserRole(models.TextChoices):
    SUPERADMIN = 'superadmin', 'Super Admin'
    ADMIN = 'admin', 'Admin'
    TASK_OWNER = 'task_owner', 'Task Owner'


class UserStatus(models.TextChoices):
    ACTIVE = 'active', 'Active'
    INACTIVE = 'inactive', 'Inactive'


class Gender(models.TextChoices):
    MALE = 'male', 'Male'
    FEMALE = 'female', 'Female'
    OTHER = 'other', 'Other'


class User(models.Model):
    employee_id = models.CharField(max_length=50, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email_id = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    dial_code = models.CharField(max_length=10, blank=True, null=True)
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.TASK_OWNER
    )
    is_admin = models.BooleanField(default=False)
    reporting_manager = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='subordinates'
    )
    status = models.CharField(
        max_length=10,
        choices=UserStatus.choices,
        default=UserStatus.ACTIVE
    )
    is_deleted = models.BooleanField(default=False)
    is_blocked = models.BooleanField(default=False)
    password_hash = models.CharField(max_length=256)
    last_login = models.DateTimeField(null=True, blank=True)
    image = models.CharField(max_length=255, blank=True, null=True)
    gender = models.CharField(
        max_length=10,
        choices=Gender.choices,
        blank=True,
        null=True
    )
    token = models.CharField(max_length=255, blank=True, null=True)
    created_date = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'users'

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.employee_id})"

    def set_password(self, password):
        """Set password with hashing"""
        self.password_hash = make_password(password)

    def check_password(self, password):
        """Check password against hash"""
        return check_password(password, self.password_hash)

    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'email_id': self.email_id,
            'phone': self.phone,
            'dial_code': self.dial_code,
            'role': self.role,
            'is_admin': self.is_admin,
            'reporting_manager_id': self.reporting_manager_id,
            'status': self.status,
            'is_deleted': self.is_deleted,
            'is_blocked': self.is_blocked,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'image': self.image,
            'gender': self.gender,
            'created_date': self.created_date.isoformat() if self.created_date else None,
        }
