#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
#####################################################################
#
# PagerDuty Professional Services - User Retrieval and Management
# Platform: Python v3.6+
#
# Developed by: PagerDuty Professional Services
# Author: Sebastian Villanelo
# Date: 2025-09-30, Updated: 2025-09-30
#
# PagerDuty Terms of Service: https://www.pagerduty.com/terms-of-service/
# Section 13(c) provides guidance on Professional Services warranty.
#
#####################################################################

Description:
-----------
Retrieve and manage PagerDuty user information through the REST API.
Supports filtering by team, role, and query parameters. Exports results
to CSV format for reporting and analysis.

Requirements:
-----------
- Python 3.6+
- Required packages: requests, tabulate

Usage:
-----
python get_pagerduty_users.py [options]

Examples:
-----
# List all users
python get_pagerduty_users.py

# Search for users by name or email
python get_pagerduty_users.py --query "john smith"

# Filter users by team
python get_pagerduty_users.py --team-ids PXXXXXX,PYYYYYY

# Include additional details
python get_pagerduty_users.py --include contact_methods,notification_rules,teams

# Export to CSV
python get_pagerduty_users.py --output users.csv

Configuration:
------------
This script requires proper configuration before use:
1. Set API token in environment variable PAGERDUTY_API_TOKEN
2. Optionally set PAGERDUTY_CUSTOMER for customer identification
"""

import os
import sys
import requests
import json
import csv
import logging
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from collections import OrderedDict
import argparse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# Disable insecure request warnings - consider proper certificate validation in production
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class PagerDutyClient:
    """PagerDuty API client for user management operations."""

    def __init__(self, api_token: str = None, customer: str = None, base_url: str = "https://api.pagerduty.com"):
        """
        Initialize the PagerDuty client.

        Args:
            api_token: PagerDuty API token (default: from environment variable)
            customer: Customer name (default: from environment variable)
            base_url: PagerDuty API base URL
        """
        # Load API token securely - prefer environment variables over hardcoded values
        self.api_token = api_token or os.environ.get("PAGERDUTY_API_TOKEN")
        if not self.api_token:
            raise ValueError("PagerDuty API token is required. Set PAGERDUTY_API_TOKEN environment variable.")

        self.customer = customer or os.environ.get("PAGERDUTY_CUSTOMER", "customer_name")
        self.base_url = base_url
        self.headers = {
            "Content-Type": "application/json",
            "Accept": "application/vnd.pagerduty+json;version=2",
            "Authorization": f"Token token={self.api_token}"
        }
        logger.info(f"Initialized PagerDuty client for customer: {self.customer}")

    def get_users(self, query: str = None, team_ids: List[str] = None,
                  include: List[str] = None) -> List[Dict]:
        """
        Fetch all users with pagination handling.

        Args:
            query: Query string to filter users by name or email
            team_ids: List of team IDs to filter users by team membership
            include: Additional details to include (contact_methods, notification_rules, teams)

        Returns:
            List of user dictionaries
        """
        offset = 0
        limit = 100
        all_users = []

        # Prepare query parameters
        params = {
            "limit": limit,
            "offset": offset
        }

        if query:
            params["query"] = query

        if team_ids:
            params["team_ids[]"] = team_ids

        if include:
            params["include[]"] = include

        while True:
            try:
                logger.debug(f"Fetching users (offset: {offset}, limit: {limit})")
                response = requests.get(
                    f"{self.base_url}/users",
                    headers=self.headers,
                    params=params,
                    timeout=30
                )

                # Check for API rate limiting
                if response.status_code == 429:
                    retry_after = int(response.headers.get("Retry-After", 30))
                    logger.warning(f"Rate limited. Waiting for {retry_after} seconds.")
                    time.sleep(retry_after)
                    continue

                response.raise_for_status()
                data = response.json()

                # Add users to collection
                users = data.get("users", [])
                all_users.extend(users)

                logger.info(f"Retrieved {len(users)} users (total: {len(all_users)})")

                # Check if there are more users to fetch
                if not data.get("more", False):
                    break

                # Update offset for next page
                offset += limit
                params["offset"] = offset

            except requests.exceptions.RequestException as e:
                logger.error(f"Error fetching users: {str(e)}")
                if hasattr(e, 'response') and e.response:
                    logger.error(f"Response: {e.response.text}")
                raise

        return all_users

    def get_user_by_id(self, user_id: str, include: List[str] = None) -> Dict:
        """
        Fetch a single user by ID.

        Args:
            user_id: The ID of the user to fetch
            include: List of related objects to include

        Returns:
            User data as dictionary
        """
        params = {}
        if include:
            params["include[]"] = include

        try:
            response = requests.get(
                f"{self.base_url}/users/{user_id}",
                headers=self.headers,
                params=params,
                timeout=30
            )
            response.raise_for_status()
            return response.json().get("user", {})
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching user/{user_id}: {str(e)}")
            if hasattr(e, 'response') and e.response:
                logger.error(f"Response: {e.response.text}")
            raise

def format_user_data(users: List[Dict], include_fields: List[str] = None) -> List[Dict]:
    """
    Format user data for output.

    Args:
        users: List of user dictionaries from API
        include_fields: Additional fields to include in output

    Returns:
        List of formatted user dictionaries
    """
    formatted_users = []

    for user in users:
        user_data = OrderedDict([
            ("id", user.get("id")),
            ("name", user.get("name")),
            ("email", user.get("email")),
            ("role", user.get("role")),
            ("job_title", user.get("job_title")),
            ("time_zone", user.get("time_zone")),
            ("color", user.get("color")),
            ("description", user.get("description")),
            ("invitation_sent", user.get("invitation_sent")),
            ("html_url", user.get("html_url"))
        ])

        # Add optional included fields
        if include_fields:
            if "contact_methods" in include_fields and "contact_methods" in user:
                contact_methods = user.get("contact_methods", [])
                user_data["contact_methods"] = "; ".join([
                    f"{cm.get('type')}: {cm.get('address', cm.get('phone_number', 'N/A'))}"
                    for cm in contact_methods
                ])

            if "teams" in include_fields and "teams" in user:
                teams = user.get("teams", [])
                user_data["teams"] = "; ".join([team.get("summary", "N/A") for team in teams])

            if "notification_rules" in include_fields and "notification_rules" in user:
                rules = user.get("notification_rules", [])
                user_data["notification_rules_count"] = len(rules)

        formatted_users.append(user_data)

    return formatted_users

def write_csv(data: List[Dict], file_path: str) -> None:
    """
    Write data to CSV file.

    Args:
        data: List of dictionaries to write to CSV
        file_path: Output file path
    """
    if not data:
        logger.warning("No data to write to CSV")
        return

    try:
        with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        logger.info(f"Data written to {file_path}")
    except Exception as e:
        logger.error(f"Error writing CSV file: {str(e)}")
        raise

def display_table(data: List[Dict]) -> None:
    """
    Display data as a formatted table.

    Args:
        data: List of dictionaries to display
    """
    try:
        from tabulate import tabulate
        if data:
            print("\n" + tabulate(data, headers="keys", tablefmt="grid"))
            print(f"\nTotal users: {len(data)}\n")
        else:
            print("\nNo users found.\n")
    except ImportError:
        logger.warning("tabulate package not installed. Displaying as JSON.")
        print(json.dumps(data, indent=2))

def parse_arguments():
    """
    Parse command line arguments.

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description='Retrieve and manage PagerDuty user information',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument('--query',
                        help='Search users by name or email',
                        default=None)

    parser.add_argument('--team-ids',
                        help='Comma-separated list of team IDs to filter by',
                        default=None)

    parser.add_argument('--include',
                        help='Additional details to include (comma-separated): contact_methods,notification_rules,teams',
                        default=None)

    parser.add_argument('--output',
                        help='Output file path for CSV export',
                        default=None)

    parser.add_argument('--log-level',
                        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
                        default='INFO',
                        help='Set logging level')

    parser.add_argument('--user-id',
                        help='Retrieve a specific user by ID',
                        default=None)

    return parser.parse_args()

def main():
    """Main function to execute the script."""
    start_time = datetime.now()
    logger.info(f"Script started at: {start_time}")

    # Parse arguments
    args = parse_arguments()

    # Set log level from arguments
    logger.setLevel(getattr(logging, args.log_level))

    try:
        # Initialize PagerDuty client
        pd_client = PagerDutyClient(
            api_token=os.environ.get("PAGERDUTY_API_TOKEN")
        )

        # Parse optional arguments
        team_ids = args.team_ids.split(',') if args.team_ids else None
        include_fields = args.include.split(',') if args.include else None

        # Fetch users
        if args.user_id:
            logger.info(f"Fetching user: {args.user_id}")
            user = pd_client.get_user_by_id(args.user_id, include=include_fields)
            users = [user]
        else:
            logger.info("Fetching all users...")
            users = pd_client.get_users(
                query=args.query,
                team_ids=team_ids,
                include=include_fields
            )

        logger.info(f"Retrieved {len(users)} users")

        # Format results
        formatted_users = format_user_data(users, include_fields)

        # Display results
        display_table(formatted_users)

        # Export to CSV if requested
        if args.output:
            write_csv(formatted_users, args.output)

        logger.info(f"Script completed successfully")

    except Exception as e:
        logger.error(f"Error: {str(e)}")
        logger.exception("Stack trace:")
        return 1
    finally:
        end_time = datetime.now()
        duration = end_time - start_time
        logger.info(f"Script ended at: {end_time}")
        logger.info(f"Total duration: {duration}")

    return 0

if __name__ == "__main__":
    sys.exit(main())
