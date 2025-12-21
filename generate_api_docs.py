#!/usr/bin/env python3
"""
API Documentation Generator
Generates comprehensive API documentation from the FastAPI application
"""

import json
import os
from pathlib import Path
import requests
from datetime import datetime

def generate_api_docs():
    """Generate API documentation from running FastAPI application"""

    # Check if application is running
    try:
        response = requests.get("http://localhost:8000/openapi.json", timeout=5)
        if response.status_code != 200:
            print("❌ FastAPI application not running or OpenAPI not available")
            print("Please start the application with DEBUG=True to generate docs")
            return False

        openapi_spec = response.json()
    except requests.exceptions.RequestException:
        print("❌ Could not connect to FastAPI application")
        print("Please start the application with: uvicorn app.main:app --reload")
        return False

    # Generate markdown documentation
    docs_content = generate_markdown_docs(openapi_spec)

    # Save documentation
    docs_path = Path(__file__).parent / "API_DOCUMENTATION.md"
    with open(docs_path, 'w', encoding='utf-8') as f:
        f.write(docs_content)

    print(f"✅ API documentation generated: {docs_path}")

    # Generate Postman collection
    postman_content = generate_postman_collection(openapi_spec)
    postman_path = Path(__file__).parent / "HR_Support_API.postman_collection.json"
    with open(postman_path, 'w', encoding='utf-8') as f:
        f.write(postman_content)

    print(f"✅ Postman collection generated: {postman_path}")

    return True

def generate_markdown_docs(spec):
    """Generate markdown documentation from OpenAPI spec"""

    title = spec.get('info', {}).get('title', 'API Documentation')
    description = spec.get('info', {}).get('description', '')
    version = spec.get('info', {}).get('version', '1.0.0')

    docs = f"""# {title}

{description}

**Version**: {version}
**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Base URL
```
http://localhost:8000
```

## Authentication
This API uses JWT (JSON Web Token) authentication. Include the token in the Authorization header:
```
Authorization: Bearer <your-jwt-token>
```

## Endpoints

"""

    paths = spec.get('paths', {})

    # Group endpoints by tags
    tagged_endpoints = {}

    for path, methods in paths.items():
        for method, details in methods.items():
            if method.upper() == 'HEAD':
                continue

            tags = details.get('tags', ['General'])
            tag = tags[0] if tags else 'General'

            if tag not in tagged_endpoints:
                tagged_endpoints[tag] = []

            tagged_endpoints[tag].append({
                'path': path,
                'method': method.upper(),
                'details': details
            })

    # Generate documentation for each tag
    for tag, endpoints in tagged_endpoints.items():
        docs += f"## {tag}\n\n"

        for endpoint in sorted(endpoints, key=lambda x: (x['path'], x['method'])):
            docs += generate_endpoint_docs(endpoint['path'], endpoint['method'], endpoint['details'])

    # Add response standards
    docs += """
## Response Standards

### Success Response
```json
{
  "data": "...",
  "message": "Success"
}
```

### Error Response
```json
{
  "detail": "Error message",
  "type": "error_type",
  "timestamp": "2025-12-20T10:00:00Z"
}
```

### Paginated Response
```json
{
  "items": [...],
  "total": 100,
  "skip": 0,
  "limit": 50
}
```

## Error Types

- `validation_error`: Input validation failed
- `authentication_error`: Invalid or missing authentication
- `authorization_error`: Insufficient permissions
- `not_found_error`: Resource not found
- `rate_limit_error`: Too many requests

## Rate Limiting

- **Limit**: 100 requests per minute per IP address
- **Headers**: Rate limit headers are included in responses

---
*Generated automatically from OpenAPI specification*
"""

    return docs

def generate_endpoint_docs(path, method, details):
    """Generate documentation for a single endpoint"""

    summary = details.get('summary', '')
    description = details.get('description', '')
    operation_id = details.get('operationId', '')

    docs = f"### {method} {path}\n\n"

    if summary:
        docs += f"**{summary}**\n\n"

    if description:
        docs += f"{description}\n\n"

    # Parameters
    parameters = details.get('parameters', [])
    if parameters:
        docs += "**Parameters:**\n\n"
        for param in parameters:
            required = " (required)" if param.get('required') else ""
            docs += f"- `{param['name']}` ({param.get('schema', {}).get('type', 'string')}){required}: {param.get('description', '')}\n"
        docs += "\n"

    # Request body
    request_body = details.get('requestBody', {})
    if request_body:
        docs += "**Request Body:**\n\n"
        content = request_body.get('content', {})
        if 'application/json' in content:
            schema = content['application/json'].get('schema', {})
            docs += "```json\n"
            docs += json.dumps(get_example_from_schema(schema), indent=2)
            docs += "\n```\n\n"

    # Responses
    responses = details.get('responses', {})
    if responses:
        docs += "**Responses:**\n\n"
        for status_code, response in responses.items():
            description = response.get('description', '')
            docs += f"**{status_code}**: {description}\n\n"

            content = response.get('content', {})
            if 'application/json' in content:
                schema = content['application/json'].get('schema', {})
                example = get_example_from_schema(schema)
                if example:
                    docs += "```json\n"
                    docs += json.dumps(example, indent=2)
                    docs += "\n```\n\n"

    return docs

def get_example_from_schema(schema):
    """Generate example data from JSON schema"""
    if not schema:
        return None

    schema_type = schema.get('type')

    if schema_type == 'object':
        example = {}
        properties = schema.get('properties', {})
        for prop_name, prop_schema in properties.items():
            example[prop_name] = get_example_from_schema(prop_schema)
        return example
    elif schema_type == 'array':
        items_schema = schema.get('items', {})
        return [get_example_from_schema(items_schema)]
    elif schema_type == 'string':
        if 'format' in schema:
            if schema['format'] == 'date':
                return "2025-12-20"
            elif schema['format'] == 'date-time':
                return "2025-12-20T10:00:00Z"
            elif schema['format'] == 'uuid':
                return "550e8400-e29b-41d4-a716-446655440000"
            elif schema['format'] == 'email':
                return "user@example.com"
        return "string"
    elif schema_type == 'integer':
        return 1
    elif schema_type == 'number':
        return 1.0
    elif schema_type == 'boolean':
        return True

    # Handle references
    if '$ref' in schema:
        return f"Reference to {schema['$ref']}"

    return None

def generate_postman_collection(spec):
    """Generate Postman collection from OpenAPI spec"""

    collection = {
        "info": {
            "name": spec.get('info', {}).get('title', 'API Collection'),
            "description": spec.get('info', {}).get('description', ''),
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
        },
        "variable": [
            {
                "key": "base_url",
                "value": "http://localhost:8000",
                "type": "string"
            },
            {
                "key": "auth_token",
                "value": "",
                "type": "string"
            }
        ],
        "item": []
    }

    paths = spec.get('paths', {})

    # Group by tags
    tagged_items = {}

    for path, methods in paths.items():
        for method, details in methods.items():
            if method.upper() == 'HEAD':
                continue

            tags = details.get('tags', ['General'])
            tag = tags[0] if tags else 'General'

            if tag not in tagged_items:
                tagged_items[tag] = []

            tagged_items[tag].append({
                "name": details.get('summary', f"{method.upper()} {path}"),
                "request": {
                    "method": method.upper(),
                    "header": [
                        {
                            "key": "Authorization",
                            "value": "Bearer {{auth_token}}",
                            "type": "text"
                        }
                    ],
                    "url": {
                        "raw": "{{base_url}}" + path,
                        "host": ["{{base_url}}"],
                        "path": path.split('/')[1:] if path.startswith('/') else path.split('/')
                    }
                }
            })

    # Add folders for each tag
    for tag, items in tagged_items.items():
        collection["item"].append({
            "name": tag,
            "item": items
        })

    return json.dumps(collection, indent=2)

if __name__ == "__main__":
    print("🔄 Generating API documentation...")
    success = generate_api_docs()

    if success:
        print("✅ Documentation generation complete!")
    else:
        print("❌ Documentation generation failed!")
        exit(1)