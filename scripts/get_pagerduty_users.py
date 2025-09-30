#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
#####################################################################
#
# PagerDuty - User Information Retrieval Tool
# Platform: Python 3.6+
#
# Developed by: PagerDuty Professional Services
# Author: Generated with Claude
# Date: 2023-09-29, Updated: 2023-09-29
#
# PagerDuty Terms of Service: https://www.pagerduty.com/terms-of-service/
# Section 13(c) provides guidance on Professional Services warranty.
#
#####################################################################

Description:
-----------
A tool to retrieve and display information about users in a PagerDuty account.
Allows querying by name, email, ID, or team membership, with various output
options to control the level of detail.

Requirements:
-----------
- Python 3.6+
- Required packages: requests, argparse, tabulate

Usage:
-----
python get_pagerduty_users.py [options]

Examples:
  # List all users
  python get_pagerduty_users.py

  # Search users by name or email
  python get_pagerduty_users.py --query "john smith"

  # Get a specific user by ID
  python get_pagerduty_users.py --id P12ABC3

  # List users with specific team membership
  python get_pagerduty_users.py --team-ids PT1XYZ2,PT3ABC4

  # Include contact methods and teams in output
  python get_pagerduty_users.py --include contact_methods,teams

  # Export users to CSV
  python get_pagerduty_users.py --output users.csv

Configuration:
------------
This script requires proper configuration before use:
1. Set API token in environment variable PAGERDUTY_API_TOKEN or use --api-token option
2. Specify the domain with --domain or use the default api.pagerduty.com
"""

import os
import sys
import requests
import json
import csv
import logging
from typing import Dict, List, Any, Optional, Union
import argparse
from datetime import datetime
from tabulate import tabulate

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

class PagerDutyClient:
    """PagerDuty API client for interacting with the User endpoints."""

    def __init__(self, api_token: str = None, base_url: str = "https://api.pagerduty.com"):
        """
        Initialize the PagerDuty client.

        Args:
            api_token: PagerDuty API token (default: from environment variable)
            base_url: PagerDuty API base URL
        """
        # Load API token securely - prefer environment variables over hardcoded values
        self.api_token = api_token or os.environ.get("PAGERDUTY_API_TOKEN")
        if not self.api_token:
            raise ValueError("PagerDuty API token is required. Set PAGERDUTY_API_TOKEN environment variable or provide --api-token.")

        self.base_url = base_url
        self.headers = {
            "Content-Type": "application/json",
            "Accept": "application/vnd.pagerduty+json;version=2",
            "Authorization": f"Token token={self.api_token}"
        }
        logger.debug(f"Initialized PagerDuty client with base URL: {self.base_url}")

    def get_users(self, query: str = None, team_ids: List[str] = None,
                 include: List[str] = None, limit: int = 100) -> List[Dict]:
        """
        Get a list of users with optional filtering.

        Args:
            query: Search string to filter users by name or email
            team_ids: List of team IDs to filter users by team membership
            include: Additional data to include in the response
            limit: Maximum number of users to retrieve

        Returns:
            List of user objects
        """
        params = {"limit": limit}

        if query:
            params["query"] = query

        if team_ids:
            params["team_ids[]"] = team_ids

        if include:
            params["include[]"] = include

        return self.get_resource_collection('users', params=params)

    def get_user(self, user_id: str, include: List[str] = None) -> Dict:
        """
        Get a specific user by ID.

        Args:
            user_id: The ID of the user to retrieve
            include: Additional data to include in the response

        Returns:
            User object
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
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting user {user_id}: {str(e)}")
            if hasattr(e, 'response') and e.response:
                logger.error(f"Response: {e.response.text}")
            raise

    def get_current_user(self, include: List[str] = None) -> Dict:
        """
        Get the currently authenticated user.

        Args:
            include: Additional data to include in the response

        Returns:
            User object
        """
        params = {}
        if include:
            params["include[]"] = include

        try:
            response = requests.get(
                f"{self.base_url}/users/me",
                headers=self.headers,
                params=params,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting current user: {str(e)}")
            if hasattr(e, 'response') and e.response:
                logger.error(f"Response: {e.response.text}")
            raise

    def get_resource_collection(self, resource_type: str, params: Dict = None) -> List[Dict]:
        """
        Fetch a collection of resources with pagination handling.

        Args:
            resource_type: The type of resource to fetch (e.g., 'users')
            params: Query parameters

        Returns:
            List of resources
        """
        offset = 0
        limit = params.get("limit", 100) if params else 100
        all_resources = []

        # Prepare query parameters
        query_params = params.copy() if params else {}

        while True:
            try:
                query_params["offset"] = offset

                logger.debug(f"Fetching {resource_type} (offset: {offset}, limit: {limit})")
                response = requests.get(
                    f"{self.base_url}/{resource_type}",
                    headers=self.headers,
                    params=query_params,
                    timeout=30
                )

                # Check for API rate limiting
                if response.status_code == 429:
                    retry_after = int(response.headers.get("Retry-After", 30))
                    logger.warning(f"Rate limited. Waiting for {retry_after} seconds.")
                    import time
                    time.sleep(retry_after)
                    continue

                response.raise_for_status()
                data = response.json()

                # Add resources to collection
                resources = data.get(resource_type, [])
                all_resources.extend(resources)

                # Check if there are more resources to fetch
                if not data.get("more", False):
                    break

                # Update offset for next page
                offset += limit

            except requests.exceptions.RequestException as e:
                logger.error(f"Error fetching {resource_type}: {str(e)}")
                if hasattr(e, 'response') and e.response:
                    logger.error(f"Response: {e.response.text}")
                raise

        return all_resources


def parse_arguments():
    """
    Parse command line arguments.

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description='PagerDuty User Information Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List all users
  python get_pagerduty_users.py

  # Search users by name or email
  python get_pagerduty_users.py --query "john smith"

  # Get a specific user by ID
  python get_pagerduty_users.py --id P12ABC3

  # List users with specific team membership
  python get_pagerduty_users.py --team-ids PT1XYZ2,PT3ABC4

  # Include contact methods and teams in output
  python get_pagerduty_users.py --include contact_methods,teams

  # Export users to CSV
  python get_pagerduty_users.py --output users.csv
"""
    )

    # Authentication and connection options
    auth_group = parser.add_argument_group('Authentication')
    auth_group.add_argument('--api-token', help='PagerDuty API token (defaults to PAGERDUTY_API_TOKEN env variable)')
    auth_group.add_argument('--base-url', default='https://api.pagerduty.com',
                           help='PagerDuty API base URL (default: https://api.pagerduty.com)')

    # User lookup options
    lookup_group = parser.add_argument_group('User Lookup')
    lookup_group.add_argument('--id', help='Get a specific user by ID')
    lookup_group.add_argument('--query', help='Search users by name or email (case-insensitive partial match)')
    lookup_group.add_argument('--team-ids', help='Filter users by team IDs (comma-separated)')
    lookup_group.add_argument('--me', action='store_true', help='Get the authenticated user')
    lookup_group.add_argument('--limit', type=int, default=100,
                             help='Maximum number of users to retrieve (default: 100)')

    # Output options
    output_group = parser.add_argument_group('Output Options')
    output_group.add_argument('--output', help='Output file path for CSV export')
    output_group.add_argument('--format', choices=['table', 'json', 'csv'], default='table',
                             help='Output format (default: table)')
    output_group.add_argument('--include', help='Additional data to include (comma-separated: '
                             'contact_methods, notification_rules, teams, subdomains)')

    # Logging options
    parser.add_argument('--log-level', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
                      default='INFO', help='Set logging level (default: INFO)')

    return parser.parse_args()


def format_user_data(user: Dict) -> Dict:
    """
    Format user data for display.

    Args:
        user: User object

    Returns:
        Dictionary with formatted user data
    """
    formatted = {
        'ID': user.get('id'),
        'Name': user.get('name'),
        'Email': user.get('email'),
        'Role': user.get('role'),
        'Time Zone': user.get('time_zone'),
        'Job Title': user.get('job_title') or ''
    }

    # Add team information if available
    if 'teams' in user:
        formatted['Teams'] = ', '.join([team.get('summary') for team in user.get('teams', [])])

    # Add contact method information if available
    if 'contact_methods' in user:
        contact_methods = []
        for cm in user.get('contact_methods', []):
            cm_type = cm.get('type', '').replace('_contact_method', '')
            if cm_type == 'email':
                contact_methods.append(f"Email: {cm.get('address')}")
            elif cm_type == 'phone':
                contact_methods.append(f"Phone: {cm.get('address')}")
            elif cm_type == 'sms':
                contact_methods.append(f"SMS: {cm.get('address')}")
            else:
                contact_methods.append(f"{cm_type.capitalize()}: {cm.get('address', '')}")

        formatted['Contact Methods'] = '\n'.join(contact_methods)

    return formatted


def write_csv(data: List[Dict], file_path: str) -> None:
    """
    Write user data to CSV file.

    Args:
        data: List of user dictionaries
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
            api_token=args.api_token,
            base_url=args.base_url
        )

        # Parse includes
        include = args.include.split(',') if args.include else None

        # Get user data based on arguments
        users = []
        if args.id:
            # Get specific user by ID
            user_data = pd_client.get_user(args.id, include=include)
            if 'user' in user_data:
                users = [user_data['user']]
        elif args.me:
            # Get authenticated user
            user_data = pd_client.get_current_user(include=include)
            if 'user' in user_data:
                users = [user_data['user']]
        else:
            # List users with optional filtering
            team_ids = args.team_ids.split(',') if args.team_ids else None
            users = pd_client.get_users(
                query=args.query,
                team_ids=team_ids,
                include=include,
                limit=args.limit
            )

        if not users:
            logger.info("No users found matching the criteria")
            return 0

        logger.info(f"Found {len(users)} user(s)")

        # Format user data for display
        formatted_users = [format_user_data(user) for user in users]

        # Output results
        if args.format == 'json':
            print(json.dumps(users, indent=2))
        elif args.format == 'csv' or args.output:
            output_path = args.output or 'pagerduty_users.csv'
            write_csv(formatted_users, output_path)
            if args.format == 'csv':
                print(f"CSV data written to {output_path}")
        else:  # table format
            print(tabulate(formatted_users, headers="keys", tablefmt="grid"))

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