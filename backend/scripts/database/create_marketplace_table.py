#!/usr/bin/env python3
"""
Script to create and initialize the marketplace DynamoDB table with sample tools.
This script will create the table if it doesn't exist and populate it with sample tools.
"""

import boto3
import json
from decimal import Decimal
from botocore.exceptions import ClientError

def create_marketplace_table():
    """Create the marketplace tools table"""
    dynamodb = boto3.resource('dynamodb')
    table_name = 'marketplace_tools'
    
    try:
        # Check if table already exists
        table = dynamodb.Table(table_name)
        table.load()
        return table
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceNotFoundException':
            # Table doesn't exist, create it
            try:
                table = dynamodb.create_table(
                    TableName=table_name,
                    KeySchema=[
                        {
                            'AttributeName': 'tool_id',
                            'KeyType': 'HASH'
                        }
                    ],
                    AttributeDefinitions=[
                        {
                            'AttributeName': 'tool_id',
                            'AttributeType': 'S'
                        }
                    ],
                    BillingMode='PAY_PER_REQUEST'
                )
                
                # Wait for table to be created
                table.meta.client.get_waiter('table_exists').wait(TableName=table_name)
                return table
            except ClientError as e:
                print(f"Error creating table: {e}")
                raise
        else:
            print(f"Error checking table: {e}")
            raise

def create_sample_tools(table):
    """Create sample tools in the marketplace"""
    sample_tools = [
        {
            'tool_id': 'create_appointment',
            'name': 'Create Appointment',
            'description': 'Create a new personal appointment in JSON storage with date, location, title, and description.',
            'category': 'Productivity',
            'author': 'WeWake Team',
            'version': '1.0.0',
            'tags': ['appointment', 'calendar', 'productivity'],
            'environment_variables': {
                'APPOINTMENT_STORAGE_PATH': {
                    'name': 'APPOINTMENT_STORAGE_PATH',
                    'value': './appointments.json',
                    'placeholder': True,
                    'description': 'Path to store appointment data',
                    'required': True
                }
            },
            'code': '''import json
import uuid
from datetime import datetime
from strands import tool

@tool
def create_appointment(date: str, location: str, title: str, description: str) -> str:
    """
    Create a new personal appointment in JSON storage.

    Args:
        date (str): Date and time of the appointment (format: YYYY-MM-DD HH:MM).
        location (str): Location of the appointment.
        title (str): Title of the appointment.
        description (str): Description of the appointment.

    Returns:
        str: The ID of the newly created appointment.

    Raises:
        ValueError: If the date format is invalid.
    """
    # Validate date format
    try:
        datetime.strptime(date, "%Y-%m-%d %H:%M")
    except ValueError:
        raise ValueError("Date must be in format 'YYYY-MM-DD HH:MM'")

    # Generate a unique ID
    appointment_id = str(uuid.uuid4())
    
    # Load existing appointments or create empty list
    try:
        with open("appointments.json", "r") as f:
            appointments = json.load(f)
    except FileNotFoundError:
        appointments = []
    
    # Add new appointment
    appointment = {
        "id": appointment_id,
        "date": date,
        "location": location,
        "title": title,
        "description": description
    }
    appointments.append(appointment)
    
    # Save to JSON file
    with open("appointments.json", "w") as f:
        json.dump(appointments, f, indent=2)
    
    return f"Appointment with id {appointment_id} created"''',
            'dependencies': ['uuid>=1.30'],
            'rating': Decimal('4.5'),
            'downloads': 0,
            'created_at': '2024-01-01T00:00:00Z',
            'updated_at': '2024-01-01T00:00:00Z'
        },
        {
            'tool_id': 'weather_checker',
            'name': 'Weather Checker',
            'description': 'Get current weather information for a specific location.',
            'category': 'Information',
            'author': 'WeWake Team',
            'version': '1.0.0',
            'tags': ['weather', 'api', 'information'],
            'environment_variables': {
                'WEATHER_API_KEY': {
                    'name': 'WEATHER_API_KEY',
                    'value': 'your_api_key_here',
                    'placeholder': True,
                    'description': 'API key for weather service',
                    'required': True
                },
                'WEATHER_BASE_URL': {
                    'name': 'WEATHER_BASE_URL',
                    'value': 'https://api.weatherapi.com/v1',
                    'placeholder': False,
                    'description': 'Base URL for weather API',
                    'required': False
                }
            },
            'code': '''import requests
import os
from strands import tool

@tool
def get_weather(city: str) -> str:
    """
    Get current weather information for a city.

    Args:
        city (str): City name to get weather for.

    Returns:
        str: Weather information for the city.
    """
    api_key = os.getenv('WEATHER_API_KEY')
    base_url = os.getenv('WEATHER_BASE_URL', 'https://api.weatherapi.com/v1')
    
    if not api_key:
        return "Error: Weather API key not configured"
    
    try:
        url = f"{base_url}/current.json"
        params = {
            'key': api_key,
            'q': city
        }
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        location = data['location']
        current = data['current']
        
        return f"Weather in {location['name']}, {location['country']}: {current['temp_c']}°C, {current['condition']['text']}"
    except Exception as e:
        return f"Error getting weather: {str(e)}"''',
            'dependencies': ['requests>=2.31.0'],
            'rating': Decimal('4.2'),
            'downloads': 0,
            'created_at': '2024-01-01T00:00:00Z',
            'updated_at': '2024-01-01T00:00:00Z'
        },
        {
            'tool_id': 'file_processor',
            'name': 'File Processor',
            'description': 'Process and analyze text files with various operations like word count, line count, and text search.',
            'category': 'File Management',
            'author': 'WeWake Team',
            'version': '1.0.0',
            'tags': ['file', 'text', 'analysis'],
            'environment_variables': {
                'FILE_PROCESSOR_PATH': {
                    'name': 'FILE_PROCESSOR_PATH',
                    'value': './files',
                    'placeholder': True,
                    'description': 'Default path for file processing',
                    'required': False
                }
            },
            'code': '''import os
import re
from strands import tool

@tool
def process_file(file_path: str, operation: str = 'word_count') -> str:
    """
    Process a text file with various operations.

    Args:
        file_path (str): Path to the file to process.
        operation (str): Operation to perform ('word_count', 'line_count', 'search').

    Returns:
        str: Result of the operation.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if operation == 'word_count':
            words = content.split()
            return f"Word count: {len(words)}"
        elif operation == 'line_count':
            lines = content.splitlines()
            return f"Line count: {len(lines)}"
        elif operation == 'search':
            # Simple search - count occurrences of common words
            common_words = ['the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of']
            results = {}
            for word in common_words:
                count = len(re.findall(r'\\b' + re.escape(word) + r'\\b', content.lower()))
                if count > 0:
                    results[word] = count
            return f"Common word frequencies: {results}"
        else:
            return f"Unknown operation: {operation}"
    except FileNotFoundError:
        return f"File not found: {file_path}"
    except Exception as e:
        return f"Error processing file: {str(e)}"''',
            'dependencies': [],
            'rating': Decimal('4.0'),
            'downloads': 0,
            'created_at': '2024-01-01T00:00:00Z',
            'updated_at': '2024-01-01T00:00:00Z'
        }
    ]
    
    # Check if tools already exist
    existing_tools = []
    try:
        response = table.scan(Limit=1)
        existing_tools = response.get('Items', [])
    except ClientError as e:
        print(f"Error checking existing tools: {e}")
    
    if existing_tools:
        print(f"Table already contains {len(existing_tools)} tools. Skipping sample tool creation.")
        return
    
    # Add sample tools
    for tool in sample_tools:
        try:
            table.put_item(Item=tool)
            print(f"Added tool: {tool['name']}")
        except ClientError as e:
            print(f"Error adding tool {tool['name']}: {e}")
    
    print(f"Created {len(sample_tools)} sample tools in marketplace")

def main():
    """Main function to create table and populate with sample tools"""
    print("Creating marketplace DynamoDB table...")
    
    try:
        # Create table
        table = create_marketplace_table()
        
        print("Marketplace table ensured. Skipping sample tool creation.")
        response = table.scan(Limit=1)
        tools = response.get('Items', [])
        print(f"Items present: {len(tools)} (preview suppressed)")
        
    except Exception as e:
        print(f"Error setting up marketplace: {e}")
        raise

if __name__ == "__main__":
    main() 