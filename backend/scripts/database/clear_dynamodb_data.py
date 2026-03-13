import os
import sys
import boto3
from botocore.exceptions import ClientError


def get_region() -> str:
    return os.getenv('AWS_REGION') or os.getenv('AWS_DEFAULT_REGION') or 'us-east-1'


def get_table_names():
    workflows_table = os.getenv('WORKFLOWS_TABLE', 'dev-agentic-workflows')
    stats_table = os.getenv('USER_STATS_TABLE', 'user-dashboard-stats')
    agents_table = os.getenv('AGENTS_TABLE', 'agents')
    marketplace_tools_table = os.getenv('MARKETPLACE_TOOLS_TABLE', 'marketplace_tools')
    marketplace_items_table = os.getenv('MARKETPLACE_ITEMS_TABLE', 'marketplace_items')
    return workflows_table, stats_table, agents_table, marketplace_tools_table, marketplace_items_table


def describe_key_schema(dynamodb_client, table_name: str):
    resp = dynamodb_client.describe_table(TableName=table_name)
    key_schema = resp['Table']['KeySchema']
    # Preserve order: HASH then RANGE if present
    return [entry['AttributeName'] for entry in key_schema]


def clear_table(dynamodb, dynamodb_client, table_name: str) -> int:
    try:
        table = dynamodb.Table(table_name)
        # Ensure table exists
        table.load()
    except ClientError as e:
        code = e.response.get('Error', {}).get('Code')
        if code == 'ResourceNotFoundException':
            return 0
        raise

    key_attrs = describe_key_schema(dynamodb_client, table_name)
    total_deleted = 0

    scan_kwargs = {}
    while True:
        resp = table.scan(**scan_kwargs)
        items = resp.get('Items', [])
        if not items:
            break

        with table.batch_writer() as batch:
            for item in items:
                key = {attr: item[attr] for attr in key_attrs if attr in item}
                if len(key) != len(key_attrs):
                    # If key attributes missing, attempt best-effort skip
                    # This should not happen if schema is consistent
                    continue
                batch.delete_item(Key=key)
                total_deleted += 1

        last_key = resp.get('LastEvaluatedKey')
        if last_key:
            scan_kwargs['ExclusiveStartKey'] = last_key
        else:
            break

    return total_deleted


def main():
    region = get_region()
    workflows_table, stats_table, agents_table, marketplace_tools_table, marketplace_items_table = get_table_names()

    dynamodb = boto3.resource('dynamodb', region_name=region)
    dynamodb_client = boto3.client('dynamodb', region_name=region)

    print(f"Region: {region}")
    print("Clearing DynamoDB tables (without deleting tables):")
    print(f" - Workflows: {workflows_table}")
    print(f" - Agents:    {agents_table}")
    print(f" - Stats:     {stats_table}")
    print(f" - Marketplace Tools: {marketplace_tools_table}")
    print(f" - Marketplace Items: {marketplace_items_table}")

    try:
        deleted_workflows = clear_table(dynamodb, dynamodb_client, workflows_table)
        print(f"Deleted {deleted_workflows} items from {workflows_table}")

        deleted_agents = clear_table(dynamodb, dynamodb_client, agents_table)
        print(f"Deleted {deleted_agents} items from {agents_table}")

        deleted_stats = clear_table(dynamodb, dynamodb_client, stats_table)
        print(f"Deleted {deleted_stats} items from {stats_table}")

        deleted_mkt_tools = clear_table(dynamodb, dynamodb_client, marketplace_tools_table)
        print(f"Deleted {deleted_mkt_tools} items from {marketplace_tools_table}")

        deleted_mkt_items = clear_table(dynamodb, dynamodb_client, marketplace_items_table)
        print(f"Deleted {deleted_mkt_items} items from {marketplace_items_table}")

        print("Done.")
        return 0
    except Exception as e:
        print(f"Error clearing tables: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())


