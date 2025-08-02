# Task Management System - Architecture Guide

## Overview

This is a Django-based task management web application with user management, role-based access control, and file attachment capabilities. The system uses PostgreSQL for data persistence and follows Django's MVT (Model-View-Template) architecture pattern with RESTful API endpoints using Django REST Framework.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture
- **Framework**: Django (Python web framework)
- **Database ORM**: Django ORM with built-in migration system
- **API Framework**: Django REST Framework for RESTful API endpoints
- **CORS**: Django-CORS-Headers for cross-origin resource sharing
- **URL Routing**: Django's URL dispatcher with app-based organization

### Authentication & Authorization
- **Password Security**: Django's built-in password hashing utilities
- **Role-Based Access**: Three-tier role system (SUPERADMIN, ADMIN, TASK_OWNER)
- **API Authentication**: Token-based authentication via Django REST Framework
- **User Status Control**: Active/Inactive status with blocking capabilities

## Key Components

### Database Models
- **User Model**: Complete user management with hierarchical reporting structure
- **Task/SubTask Models**: Hierarchical task organization (implied from routes)
- **Attachment System**: File management for tasks and subtasks
- **Tagging System**: Flexible labeling for tasks and subtasks
- **Reminder System**: Time-based notifications for tasks
- **Notes System**: Additional documentation capabilities

### File Management
- **Upload Directory**: Configurable file storage location
- **File Validation**: Whitelist-based file type filtering
- **Unique Naming**: Timestamp and UUID-based filename generation
- **Size Limits**: 50MB maximum file size restriction
- **Organized Storage**: Subfolder support for file organization

### User Management Features
- **Hierarchical Structure**: Reporting manager relationships
- **Profile Management**: Complete user profiles with images
- **Role-Based Permissions**: Three-tier access control system
- **Soft Delete**: Non-destructive user removal
- **Contact Information**: Phone numbers with international dial codes

## Data Flow

### User Operations
1. User registration/creation with role assignment
2. Password hashing and secure storage
3. Role-based access control validation
4. Profile image upload and management
5. Hierarchical reporting structure maintenance

### File Upload Process
1. File type validation against allowed extensions
2. Unique filename generation with timestamps
3. Organized storage in subfolders
4. File size validation and limits enforcement
5. Database reference storage for retrieval

### Task Management (Implied Structure)
1. Task creation with owner assignment
2. Subtask hierarchy management
3. Status progression tracking
4. Attachment association
5. Tag-based organization
6. Reminder scheduling

## External Dependencies

### Core Framework Dependencies
- **Django**: Web application framework
- **Django REST Framework**: API development framework
- **Django-CORS-Headers**: Cross-origin request handling
- **PostgreSQL Driver**: Database connectivity (psycopg2-binary)
- **Gunicorn**: WSGI HTTP Server for production deployment

### Database Requirements
- **PostgreSQL**: Primary database (configurable via DATABASE_URL)
- **Connection Pooling**: Configured for production reliability
- **Migration Support**: Version-controlled schema changes

### File System Dependencies
- **Local Storage**: File uploads stored in local filesystem
- **Directory Management**: Automatic creation of required folders
- **File Type Validation**: Extension-based security filtering

## Deployment Strategy

### Environment Configuration
- **Database URL**: Environment-variable based database connection
- **Secret Key**: Configurable session security key
- **Debug Mode**: Development vs production configuration
- **Upload Directory**: Configurable file storage location

### Production Considerations
- **Proxy Support**: ProxyFix middleware for reverse proxy deployments
- **Connection Pooling**: Database connection optimization
- **CORS Configuration**: Cross-origin request handling
- **File Size Limits**: 50MB upload restriction
- **Logging**: Debug-level logging configuration

### Development Setup
- **Hot Reload**: Debug mode enabled for development
- **Local Database**: Default PostgreSQL connection
- **File Uploads**: Local directory-based storage
- **Migration Support**: Database schema version control

The application follows Django best practices with clear separation of concerns, proper error handling, and scalable architecture patterns. The modular design with Django apps allows for easy extension and maintenance while providing robust user and task management capabilities.