# Data Directory

Storage for data exports, samples, and test data.

## Contents

This directory contains:

- **User data exports** - JSON exports from DynamoDB
- **Sample data** - Example agents, workflows, and configurations
- **Test data** - Data used for testing and development
- **Migration data** - Data from migrations and imports

## Files

- `all_user_data_export.json` - Complete user data export
- `mvp_agents_with_users.json` - MVP agent configurations
- `user_pool_output.json` - Cognito user pool configuration
- `user_pool_client_output.json` - Cognito client configuration

## Usage

### Export User Data

```bash
python scripts/utilities/fetch_all_users_data.py
```

Output: `data/all_user_data_export.json`

### Export Emails

```bash
python scripts/utilities/fetch_all_emails.py
```

Output: `data/user_emails.json`

## Data Privacy

⚠️ **Important**: This directory may contain sensitive user data.

- **Never commit** actual user data to git
- **Use .gitignore** to exclude sensitive files
- **Sanitize data** before sharing
- **Follow GDPR** and privacy regulations

## .gitignore

The following files are ignored by git:

```
data/*.json
```

Only `.gitkeep` and `README.md` are tracked.

## Data Format

### User Data Export

```json
{
  "users": [
    {
      "user_id": "uuid",
      "name": "User Name",
      "email": "user@example.com",
      "workflows_created": 5,
      "created_at": "2026-03-13T..."
    }
  ],
  "total_users": 10,
  "export_date": "2026-03-13T..."
}
```

### Agent Configuration

```json
{
  "agent_id": "uuid",
  "name": "Agent Name",
  "description": "Agent description",
  "configuration": {
    "model": "claude-3-sonnet",
    "tools": ["web_search"],
    "memory": {"enabled": true}
  }
}
```

## Best Practices

1. **Sanitize exports** - Remove PII before sharing
2. **Use descriptive names** - Include date in filename
3. **Document format** - Add schema documentation
4. **Compress large files** - Use gzip for large exports
5. **Regular cleanup** - Remove old exports

## Backup

For production data backups:

1. Use AWS DynamoDB backups
2. Enable point-in-time recovery
3. Export to S3 for long-term storage
4. Test restore procedures regularly

## Support

For data-related issues:
- Check AWS credentials
- Verify DynamoDB table access
- Review export script logs
- Contact support team
