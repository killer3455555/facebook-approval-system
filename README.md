# Facebook Approval System - Enhanced Version

A comprehensive key management and approval system for controlling access to the Facebook Main Tool.

## Features

### Key Management
- **Generate Keys**: Create standard or secure access keys for users
- **Approval System**: Approve, reject, or manage pending key requests
- **Usage Tracking**: Monitor key usage statistics and activity
- **Bulk Operations**: Approve or reject multiple keys simultaneously

### Admin Dashboard
- **Real-time Statistics**: View total, pending, approved, and rejected keys
- **User Management**: Track usernames, emails, and key types
- **Export Functionality**: Export key data for backup and analysis
- **Activity Monitoring**: Track daily active users and usage patterns

### Security Features
- **Admin Authentication**: Secure password-based admin access
- **Session Management**: Automatic session timeout and security
- **Key Validation**: Robust key verification for main tool access
- **Audit Trail**: Complete logging of all key operations

## API Endpoints

### Public Endpoints
- `POST /check_key` - Verify access key validity (used by main tool)
- `GET /health` - System health check

### Admin Endpoints
- `GET /admin` - Admin login page
- `GET /manage` - Key management dashboard
- `GET /export_keys` - Export keys to JSON
- `GET /api/stats` - Get system statistics
- `GET /admin_logout` - Admin logout

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables:
```bash
export SECRET_KEY="your-admin-secret-key"
export ADMIN_PASSWORD="your-admin-password"
```

3. Run the application:
```bash
python app.py
```

## Deployment

### Heroku
```bash
git init
git add .
git commit -m "Initial commit"
heroku create your-approval-app-name
heroku config:set ADMIN_PASSWORD="your-secure-password"
heroku config:set SECRET_KEY="your-secret-key"
git push heroku main
```

### Environment Variables
- `SECRET_KEY`: Flask secret key for admin sessions
- `ADMIN_PASSWORD`: Password for admin access (default: admin123)
- `PORT`: Port number (default: 5001)

## Usage

### For Administrators
1. **Login**: Access `/admin` with admin password
2. **Generate Keys**: Create new access keys for users
3. **Manage Approvals**: Approve or reject pending key requests
4. **Monitor Usage**: Track key usage and system statistics
5. **Export Data**: Download key data for backup

### For Main Tool Integration
The main Facebook tool will automatically verify user keys by calling:
```
POST /check_key
{
    "key": "user-access-key"
}
```

## Key Types

### Standard Keys
- UUID-based keys for general users
- Basic security and tracking

### Secure Keys
- URL-safe token-based keys with enhanced security
- Recommended for sensitive operations

## Data Storage

Keys are stored in `keys.json` with the following structure:
```json
{
    "key-id": {
        "username": "user123",
        "email": "user@example.com",
        "status": "approved",
        "key_type": "secure",
        "created_at": "2025-01-01T00:00:00",
        "approved_at": "2025-01-01T01:00:00",
        "last_used": "2025-01-01T12:00:00",
        "usage_count": 5
    }
}
```

## Security Considerations

- Change default admin password in production
- Use HTTPS in production environments
- Regularly backup key data
- Monitor usage patterns for suspicious activity
- Implement rate limiting for API endpoints

## API Response Formats

### Successful Key Verification
```json
{
    "status": "approved",
    "username": "user123",
    "email": "user@example.com",
    "key_type": "secure",
    "message": "Key is valid and approved"
}
```

### Failed Key Verification
```json
{
    "status": "invalid",
    "message": "Invalid key"
}
```

## Support

For technical support or system administration questions, contact the development team.

## License

This project is proprietary software. All rights reserved.
