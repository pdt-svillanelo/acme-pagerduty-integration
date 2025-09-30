# Acme Hotel PagerDuty Integration Tools

A collection of Python scripts and tools for managing PagerDuty user accounts and integrations. Developed by PagerDuty Professional Services for Acme Hotel.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Scripts](#scripts)
- [Examples](#examples)
- [Troubleshooting](#troubleshooting)
- [Support](#support)

## Overview

This repository contains production-ready Python scripts for interacting with the PagerDuty REST API v2. The tools are designed to help manage user accounts, retrieve user information, and generate reports for organizational analysis.

## Features

- **User Retrieval**: Fetch all users or search by name/email
- **Team Filtering**: Filter users by team membership
- **Detailed Information**: Include contact methods, notification rules, and team assignments
- **CSV Export**: Export user data to CSV for reporting and analysis
- **Rate Limiting**: Automatic handling of API rate limits
- **Error Handling**: Comprehensive error handling and logging
- **Pagination**: Automatic pagination for large datasets

## Prerequisites

Before using these scripts, ensure you have:

- **Python 3.6+** installed on your system
- **PagerDuty API Token** with appropriate permissions
- **Network Access** to api.pagerduty.com

### Python Package Requirements

```
requests>=2.25.0
tabulate>=0.8.9
```

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/pdt-svillanelo/acme-pagerduty-integration.git
cd acme-pagerduty-integration
```

### 2. Install Python Dependencies

```bash
pip install requests tabulate
```

Or using a virtual environment (recommended):

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install requests tabulate
```

## Configuration

### Setting Up Your API Token

The scripts require a PagerDuty API token for authentication. You can obtain an API token from your PagerDuty account:

1. Log in to PagerDuty
2. Navigate to **Integrations** → **API Access Keys**
3. Click **Create New API Key**
4. Give it a description (e.g., "User Management Script")
5. Copy the generated token

### Environment Variables

Set your API token as an environment variable:

**Linux/macOS:**
```bash
export PAGERDUTY_API_TOKEN="your_api_token_here"
```

**Windows (Command Prompt):**
```cmd
set PAGERDUTY_API_TOKEN=your_api_token_here
```

**Windows (PowerShell):**
```powershell
$env:PAGERDUTY_API_TOKEN="your_api_token_here"
```

### Optional Configuration

You can also set a customer identifier:

```bash
export PAGERDUTY_CUSTOMER="acme-hotel"
```

## Usage

### Basic Usage

Navigate to the scripts directory and run:

```bash
cd "Python Templates"
python get_pagerduty_users.py
```

This will retrieve all users and display them in a formatted table.

### Command-Line Options

```
usage: get_pagerduty_users.py [-h] [--query QUERY] [--team-ids TEAM_IDS]
                               [--include INCLUDE] [--output OUTPUT]
                               [--log-level {DEBUG,INFO,WARNING,ERROR,CRITICAL}]
                               [--user-id USER_ID]

Retrieve and manage PagerDuty user information

optional arguments:
  -h, --help            show this help message and exit
  --query QUERY         Search users by name or email
  --team-ids TEAM_IDS   Comma-separated list of team IDs to filter by
  --include INCLUDE     Additional details to include (comma-separated):
                        contact_methods,notification_rules,teams
  --output OUTPUT       Output file path for CSV export
  --log-level {DEBUG,INFO,WARNING,ERROR,CRITICAL}
                        Set logging level
  --user-id USER_ID     Retrieve a specific user by ID
```

## Scripts

### get_pagerduty_users.py

**Purpose**: Retrieve and manage PagerDuty user information through the REST API.

**Key Features**:
- Search users by name or email
- Filter by team membership
- Include detailed information (contact methods, teams, notification rules)
- Export to CSV format
- Retrieve specific user by ID

**API Endpoints Used**:
- `GET /users` - List users
- `GET /users/{id}` - Get user by ID

**Authentication**: Requires PagerDuty API token with user read permissions

## Examples

### Example 1: List All Users

```bash
python get_pagerduty_users.py
```

**Output:**
```
┌────────────┬──────────────────┬─────────────────────────┬──────┬───────────┐
│ id         │ name             │ email                   │ role │ time_zone │
├────────────┼──────────────────┼─────────────────────────┼──────┼───────────┤
│ PXXXXXX    │ John Doe         │ john.doe@acme.com       │ user │ UTC       │
│ PYYYYYY    │ Jane Smith       │ jane.smith@acme.com     │ admin│ UTC       │
└────────────┴──────────────────┴─────────────────────────┴──────┴───────────┘

Total users: 2
```

### Example 2: Search for Specific Users

```bash
python get_pagerduty_users.py --query "john"
```

This searches for users whose name or email contains "john" (case-insensitive).

### Example 3: Filter by Team

```bash
python get_pagerduty_users.py --team-ids PXXXXXX,PYYYYYY
```

Returns only users who are members of the specified teams.

### Example 4: Include Detailed Information

```bash
python get_pagerduty_users.py --include contact_methods,teams,notification_rules
```

Includes additional details:
- **contact_methods**: Email, phone, SMS contact information
- **teams**: Team memberships
- **notification_rules**: User's notification rule configurations

### Example 5: Export to CSV

```bash
python get_pagerduty_users.py --output users_report.csv
```

Exports user data to a CSV file for analysis in Excel or other tools.

### Example 6: Get Specific User

```bash
python get_pagerduty_users.py --user-id PXXXXXX --include contact_methods,teams
```

Retrieves detailed information for a single user.

### Example 7: Combined Query with Export

```bash
python get_pagerduty_users.py \
  --query "engineer" \
  --team-ids PXXXXXX \
  --include contact_methods,teams \
  --output engineering_users.csv
```

Searches for users with "engineer" in their name/email, filters by team, includes detailed information, and exports to CSV.

### Example 8: Debug Mode

```bash
python get_pagerduty_users.py --log-level DEBUG
```

Enables detailed logging for troubleshooting.

## Troubleshooting

### Common Issues

#### 1. Missing API Token

**Error:**
```
ValueError: PagerDuty API token is required. Set PAGERDUTY_API_TOKEN environment variable.
```

**Solution:**
```bash
export PAGERDUTY_API_TOKEN="your_token_here"
```

#### 2. Rate Limiting

**Symptom:** Script pauses and displays "Rate limited. Waiting for X seconds."

**Solution:** This is normal behavior. The script automatically waits and retries. If you encounter this frequently, consider:
- Reducing the scope of your queries
- Running scripts during off-peak hours
- Contact PagerDuty to increase your rate limit

#### 3. Authentication Errors

**Error:**
```
401 Unauthorized
```

**Solutions:**
- Verify your API token is correct
- Check that the token hasn't expired
- Ensure the token has user read permissions

#### 4. Connection Errors

**Error:**
```
requests.exceptions.ConnectionError
```

**Solutions:**
- Check your internet connection
- Verify you can access api.pagerduty.com
- Check firewall settings

#### 5. Import Errors

**Error:**
```
ModuleNotFoundError: No module named 'requests'
```

**Solution:**
```bash
pip install requests tabulate
```

### Enabling Debug Logging

For detailed troubleshooting, enable debug logging:

```bash
python get_pagerduty_users.py --log-level DEBUG
```

This will show:
- API request details
- Response status codes
- Pagination information
- Detailed error messages

## API Reference

### PagerDuty REST API v2

The scripts use the PagerDuty REST API v2. For complete API documentation, visit:
- [PagerDuty API Documentation](https://developer.pagerduty.com/api-reference/)
- [Users API Reference](https://developer.pagerduty.com/api-reference/b3A6Mjc0ODE0Mg-list-users)

### Authentication

All API requests require an authentication token passed in the Authorization header:

```
Authorization: Token token=YOUR_API_TOKEN
```

### Rate Limits

PagerDuty API has rate limits:
- **Default**: 960 requests per minute per API key
- **Rate Limit Headers**: Check `X-RateLimit-Limit` and `X-RateLimit-Remaining` headers

The scripts automatically handle rate limiting by detecting 429 responses and waiting before retrying.

## Security Best Practices

1. **Never hardcode API tokens** in scripts
2. **Use environment variables** for sensitive data
3. **Restrict token permissions** to minimum required access
4. **Rotate tokens regularly**
5. **Store tokens securely** (use password managers or secret management tools)
6. **Review audit logs** regularly for API token usage

## Support

### Internal Support

For questions or issues with these scripts, contact:
- **DevOps Team**: devops@acme-hotel.com
- **PagerDuty Admin**: pagerduty-admin@acme-hotel.com

### PagerDuty Support

For PagerDuty platform issues:
- **Support Portal**: https://support.pagerduty.com
- **Community**: https://community.pagerduty.com
- **Documentation**: https://developer.pagerduty.com

## Contributing

When contributing to this repository:

1. Test scripts thoroughly before committing
2. Update documentation for any new features
3. Follow existing code style and conventions
4. Add examples for new functionality
5. Update CLAUDE.md for any architectural changes

## License

This project is provided as-is under the PagerDuty Professional Services agreement. See PagerDuty Terms of Service Section 13(c) for warranty information.

## Changelog

### Version 1.0.0 (2025-09-30)
- Initial release
- User retrieval script with full pagination support
- CSV export functionality
- Team filtering and search capabilities
- Comprehensive error handling and rate limit management

---

**Maintained by**: PagerDuty Professional Services
**Customer**: Acme Hotel
**Last Updated**: September 30, 2025
