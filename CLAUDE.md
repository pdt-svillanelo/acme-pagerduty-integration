# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Purpose

This is a PagerDuty Professional Services template repository containing reusable templates and resources for customer delivery projects. It includes proposal templates, Python script templates, and API schema references.

## Key Components

### 1. Professional Services Proposal Template
- **Location**: `[TEMPLATE] {CUSTOMER NAME} PagerDuty Professional Services Proposal {PURPOSE} {DATE}.md`
- **Purpose**: Standard template for scoping and documenting customer PS engagements
- **Structure**: Solution Request → Requirements → Proposal → Assumptions → Pricing → Disclaimer
- **Key sections**:
  - Solution proposal with use case breakdown
  - Technical implementation details (webhooks, REST APIs, business rules)
  - Service assumptions and delivery model
  - Pricing options using PS On-Demand hours or one-time fees

### 2. Python Script Template
- **Location**: `Python Templates/python_script_template.py`
- **Architecture**: Production-ready template with PagerDuty API client
- **Key classes**:
  - `PagerDutyClient`: Handles authentication, pagination, rate limiting, and error handling
  - Methods: `get_resource_collection()`, `get_resource_by_id()`
- **Security patterns**:
  - API tokens via environment variables (never hardcoded)
  - Certificate validation considerations
  - 30-second timeout on all requests
- **Features**: Logging, CSV export, argument parsing, config file support
- **Authentication**: Uses `Authorization: Token token={api_token}` header with API v2

### 3. REST API Schema
- **Location**: `REST API Schema/pagerduty_openapiv3.json`
- **Purpose**: PagerDuty OpenAPI v3 specification for reference
- **Use cases**: API exploration, validation, integration development

## Development Guidelines

### Python Script Development
When creating new PagerDuty Python scripts:

1. **Use the template**: Start from `Python Templates/python_script_template.py`
2. **Update header block**: Customer name, script purpose, author, dates
3. **Configure authentication**:
   ```python
   # Always use environment variables
   pd_client = PagerDutyClient(
       api_token=os.environ.get("PAGERDUTY_API_TOKEN"),
       customer=config.get('customer')
   )
   ```
4. **Leverage built-in methods**:
   - `get_resource_collection()` for paginated lists (users, incidents, services, etc.)
   - `get_resource_by_id()` for single resource retrieval
   - Both handle rate limiting (429 responses) and error handling automatically

### Professional Services Proposals
When creating new PS proposals:

1. **Copy template**: Duplicate the proposal template and rename with customer/date
2. **Replace placeholders**: Search for `{CUSTOMER NAME}`, `{PURPOSE}`, `{DATE}` and marked sections `[text]{.mark}`
3. **Customize sections**:
   - Solution Requirements: Detailed customer use cases
   - Solution Proposal: Technical approach with PagerDuty/integration specifics
   - Assumptions: Environment details, delivery model, support terms
   - Pricing: Use available OD hours or quote one-time fees
4. **Common integration patterns**:
   - Webhook v3 subscriptions for event forwarding
   - Scripted REST APIs for inbound integrations
   - Business rules for bidirectional sync
   - Custom fields for metadata mapping

### API Schema Reference
- Use `pagerduty_openapiv3.json` to look up endpoint details, parameters, and response schemas
- API base URL: `https://api.pagerduty.com`
- API version header: `Accept: application/vnd.pagerduty+json;version=2`
- Resource types: incidents, users, services, teams, escalation policies, schedules, etc.

## Common Patterns

### PagerDuty Integration Architecture
Most PS engagements follow these patterns:
- **Event forwarding**: PagerDuty Webhooks → External system REST API
- **Bidirectional sync**: PagerDuty API ↔ External system API via business rules/webhooks
- **Data mapping**: Custom fields for maintaining references between systems
- **State synchronization**: Incident state changes trigger actions in connected systems

### Deliverables
- Python scripts: Delivered as standalone `.py` files with requirements
- ServiceNow solutions: Delivered as update sets
- Integrations: Delivered as-is with 30-day warranty per PagerDuty ToS
- Support: Recommend Gold/Silver services for ongoing maintenance
