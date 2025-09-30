# Acme PagerDuty Integration

This repository contains PagerDuty integration tools and documentation for Acme Hotel.

## Contents

- **Scripts**: Python scripts for interacting with PagerDuty API
- **Docs**: Documentation and proposals for PagerDuty integrations

## Getting Started

### Prerequisites

- Python 3.6+
- PagerDuty API token
- Required Python packages: requests, tabulate

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/pdt-svillanelo/acme-pagerduty-integration.git
   ```

2. Install dependencies:
   ```bash
   pip install requests tabulate
   ```

3. Set your PagerDuty API token:
   ```bash
   export PAGERDUTY_API_TOKEN=your_token_here
   ```

### Usage Examples

```bash
# List all users
python scripts/get_pagerduty_users.py

# Search users by name or email
python scripts/get_pagerduty_users.py --query "john smith"

# Include contact methods and teams in output
python scripts/get_pagerduty_users.py --include contact_methods,teams

# Export users to CSV
python scripts/get_pagerduty_users.py --output users.csv
```

## Documentation

See the [Confluence page](https://acme-hotel.atlassian.net/wiki/spaces/AH/pages/pagerduty-integration) for detailed information.