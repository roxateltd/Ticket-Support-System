"""
Ticket Support System API Client

Handles all communication with the Ticket Support System API, including
authentication, request/response handling, error management, and retry logic.
"""

import time
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config.settings import Settings, get_settings
from agent.models import (
    Company, Department, TicketData, TicketResponse, CustomerInfo,
    CompaniesResponse, DepartmentsResponse, APIErrorResponse
)
from agent.utils import (
    APIConnectionError, APIAuthenticationError, APIRequestError,
    APIResponseError, APIRateLimitError
)


logger = logging.getLogger(__name__)


class TicketAPIClient:
    """
    Client for communicating with Ticket Support System API.
    
    Handles:
    - Authentication (API Key or JWT)
    - Request/response formatting
    - Error handling and retries
    - Rate limiting
    - Request logging
    
    Attributes:
        settings: Application settings
        base_url: API base URL
        session: Requests session with retry strategy
    """
    
    # API endpoints
    ENDPOINTS = {
        'companies': '/api/companies',
        'departments': '/api/companies/{company_id}/departments',
        'tickets': '/tickets/',  # Updated to match actual backend endpoint
        'auth': '/auth/login',  # Updated to match actual backend endpoint
    }
    
    def __init__(self, settings: Optional[Settings] = None):
        """
        Initialize the API client.
        
        Args:
            settings: Settings object. If None, uses get_settings()
            
        Raises:
            APIConnectionError: If API URL is not configured
        """
        self.settings = settings or get_settings()
        self.base_url = self.settings.api.base_url.rstrip('/')
        
        # Validate required configuration
        if not self.base_url:
            raise APIConnectionError(
                "API base URL not configured. Set BASE_URL in environment."
            )
        
        # Setup requests session with retry strategy
        self.session = self._create_session()
        
        logger.debug(f"TicketAPIClient initialized with base URL: {self.base_url}")
        logger.debug(f"No authentication required - direct API calls")
    
    def _create_session(self) -> requests.Session:
        """
        Create a requests session with retry strategy.
        
        Returns:
            Configured requests session
        """
        session = requests.Session()
        
        # Retry strategy
        retry_strategy = Retry(
            total=self.settings.api.max_retries,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def _get_headers(self) -> Dict[str, str]:
        """
        Get request headers.
        
        Returns:
            Dictionary of request headers
        """
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'TicketAgent/1.0'
        }
        # Add API key if configured
        if self.settings.api.api_key:
            headers['X-API-Key'] = self.settings.api.api_key
            logger.debug("API Key authentication enabled")
        return headers
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Make an HTTP request to the API.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            endpoint: API endpoint path
            data: Request body data
            params: Query parameters
            **kwargs: Additional arguments for requests
            
        Returns:
            Response JSON as dictionary
            
        Raises:
            APIConnectionError: Connection failed
            APIAuthenticationError: Authentication failed
            APIRequestError: Invalid request
            APIResponseError: Invalid response
            APIRateLimitError: Rate limit exceeded
        """
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers()
        
        try:
            logger.debug(f"Making {method} request to {endpoint}")
            
            response = self.session.request(
                method=method,
                url=url,
                json=data,
                params=params,
                headers=headers,
                timeout=self.settings.api.timeout,
                **kwargs
            )
            
            # Handle HTTP errors
            self._handle_response_status(response)
            
            # Parse response
            try:
                response_data = response.json()
            except ValueError as e:
                raise APIResponseError(
                    f"Invalid JSON response: {str(e)}",
                    details={'url': url, 'status': response.status_code}
                )
            
            logger.debug(f"Response status: {response.status_code}")
            return response_data
            
        except requests.exceptions.ConnectionError as e:
            raise APIConnectionError(
                f"Failed to connect to API at {self.base_url}: {str(e)}",
                details={'url': url}
            )
        except requests.exceptions.Timeout as e:
            raise APIConnectionError(
                f"API request timeout after {self.settings.api.timeout}s: {str(e)}",
                details={'url': url, 'timeout': self.settings.api.timeout}
            )
        except requests.exceptions.RequestException as e:
            raise APIRequestError(
                f"API request failed: {str(e)}",
                details={'url': url}
            )
    
    def _handle_response_status(self, response: requests.Response) -> None:
        """
        Handle HTTP response status codes.
        
        Args:
            response: Response object
            
        Raises:
            Appropriate API error based on status code
        """
        if 200 <= response.status_code < 300:
            return  # Success
        
        status = response.status_code
        error_detail = ""
        
        # Try to extract error detail from response body
        try:
            response_body = response.json()
            if isinstance(response_body, dict):
                error_detail = response_body.get('detail', str(response_body))
            else:
                error_detail = str(response_body)
        except:
            error_detail = response.text[:200]  # Fallback to text
        
        if status == 400:
            raise APIRequestError(
                f"Invalid API request: {error_detail}",
                details={'status': status, 'response': error_detail}
            )
        elif status == 401:
            raise APIAuthenticationError(
                "API authentication failed. Check API key.",
                details={'status': status, 'response': error_detail}
            )
        elif status == 403:
            raise APIAuthenticationError(
                "API access forbidden. Check permissions.",
                details={'status': status, 'response': error_detail}
            )
        elif status == 404:
            raise APIRequestError(
                f"Resource not found: {error_detail}",
                details={'status': status, 'response': error_detail}
            )
        elif status == 422:
            raise APIRequestError(
                f"Validation error: {error_detail}",
                details={'status': status, 'response': error_detail}
            )
        elif status == 429:
            retry_after = response.headers.get('Retry-After')
            raise APIRateLimitError(
                "API rate limit exceeded",
                retry_after=int(retry_after) if retry_after else None,
                details={'status': status, 'response': error_detail}
            )
        elif status >= 500:
            raise APIResponseError(
                f"API server error: {error_detail}",
                details={'status': status, 'response': error_detail}
            )
        else:
            raise APIResponseError(
                f"Unexpected API response {status}: {error_detail}",
                details={'status': status, 'response': error_detail}
            )
    
    # ========================================================================
    # Public API Methods
    # ========================================================================
    
    def get_companies(self) -> List[Company]:
        """
        Fetch list of available companies.
        
        Returns:
            List of Company objects
            
        Raises:
            APIConnectionError: Connection failed
            APIAuthenticationError: Authentication failed
            APIResponseError: Invalid response
        """
        try:
            response = self._make_request('GET', self.ENDPOINTS['companies'])
            
            # Parse response
            if isinstance(response, dict):
                if 'data' in response:
                    companies_data = response['data']
                else:
                    companies_data = response
            else:
                companies_data = response
            
            # Convert to Company objects
            companies = [Company(**c) if isinstance(c, dict) else c for c in companies_data]
            logger.info(f"Retrieved {len(companies)} companies")
            return companies
            
        except (APIConnectionError, APIAuthenticationError, APIResponseError):
            raise
        except Exception as e:
            logger.error(f"Failed to get companies: {str(e)}")
            raise APIResponseError(
                f"Failed to parse companies response: {str(e)}"
            )
    
    def get_departments(self, company_id: str) -> List[Department]:
        """
        Fetch departments for a specific company.
        
        Args:
            company_id: Company ID
            
        Returns:
            List of Department objects
            
        Raises:
            APIConnectionError: Connection failed
            APIAuthenticationError: Authentication failed
            APIResponseError: Invalid response
        """
        try:
            endpoint = self.ENDPOINTS['departments'].format(company_id=company_id)
            response = self._make_request('GET', endpoint)
            
            # Parse response
            if isinstance(response, dict):
                if 'data' in response:
                    depts_data = response['data']
                else:
                    depts_data = response
            else:
                depts_data = response
            
            # Convert to Department objects
            departments = [Department(**d) if isinstance(d, dict) else d for d in depts_data]
            logger.info(f"Retrieved {len(departments)} departments for company {company_id}")
            return departments
            
        except (APIConnectionError, APIAuthenticationError, APIResponseError):
            raise
        except Exception as e:
            logger.error(f"Failed to get departments: {str(e)}")
            raise APIResponseError(
                f"Failed to parse departments response: {str(e)}"
            )
    
    def create_ticket(self, ticket: TicketData) -> TicketResponse:
        """
        Create a new support ticket.
        
        Args:
            ticket: TicketData object with all required information
            
        Returns:
            TicketResponse with ticket details and reference number
            
        Raises:
            APIConnectionError: Connection failed
            APIAuthenticationError: Authentication failed
            APIRequestError: Invalid request data
            APIResponseError: Invalid response
        """
        try:
            # Validate ticket data
            if not ticket.customer_name or not ticket.title or not ticket.description:
                raise APIRequestError("Missing required ticket fields")
            
            # Extract job_number from tags (it's stored as "employee:XXXXX" or "job_number:XXXXX")
            job_number = "unknown"
            for tag in ticket.tags:
                if "employee" in tag and len(tag) > len("employee"):
                    # Extract the actual job number
                    job_number = tag.replace("employee", "").strip()
                    break
            
            # Prepare request data for HR Support System API
            # API expects: title, description, priority, job_number, name, department
            payload = {
                "title": ticket.title,
                "description": ticket.description,
                "priority": ticket.priority,
                "job_number": job_number,  # Use extracted job number
                "name": ticket.customer_name,
                "department": ticket.department_id,
            }
            
            logger.debug(f"Creating ticket with job_number={job_number}: {ticket.title}")
            response = self._make_request('POST', self.ENDPOINTS['tickets'], data=payload)
            
            # Parse response - API returns the ticket directly
            response_data = response if isinstance(response, dict) else response.json()
            
            # Ensure datetime is present
            if 'created_at' not in response_data:
                response_data['created_at'] = datetime.now()
            elif isinstance(response_data['created_at'], str):
                try:
                    response_data['created_at'] = datetime.fromisoformat(response_data['created_at'].replace('Z', '+00:00'))
                except (ValueError, AttributeError):
                    response_data['created_at'] = datetime.now()
            
            # Ensure ticket_id is present (could be 'id', 'ticket_id', or 'reference_number')
            if 'ticket_id' not in response_data and 'id' in response_data:
                response_data['ticket_id'] = response_data['id']
            elif 'ticket_id' not in response_data and 'reference_number' in response_data:
                response_data['ticket_id'] = response_data['reference_number']
            
            # Ensure status is present
            if 'status' not in response_data:
                response_data['status'] = 'open'
            
            # Ensure priority is present
            if 'priority' not in response_data:
                response_data['priority'] = ticket.priority
            
            ticket_response = TicketResponse(**response_data)
            logger.info(f"Ticket created: {ticket_response.reference_number}")
            return ticket_response
            
        except (APIConnectionError, APIAuthenticationError, APIResponseError, APIRequestError):
            raise
        except Exception as e:
            logger.error(f"Failed to create ticket: {str(e)}")
            raise APIResponseError(
                f"Failed to parse ticket response: {str(e)}"
            )
    
    def create_ticket_direct(self, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Create a ticket with a direct payload dictionary.
        
        Args:
            payload: Ticket payload with required fields:
                - title (required): Ticket title
                - description (required): Ticket description
                - job_number (required): Employee job number
                - name (required): Employee name
                - department (required): Department name
                - priority (required): Priority level - must be one of: low, medium, high, urgent
        
        Returns:
            Ticket response data
            
        Raises:
            APIConnectionError: Connection failed
            APIAuthenticationError: Authentication failed
            APIRequestError: Invalid request data
            APIResponseError: Invalid response
        """
        try:
            # Validate required fields
            required_fields = ['title', 'description', 'job_number', 'name', 'department']
            missing_fields = [f for f in required_fields if not payload.get(f)]
            
            if missing_fields:
                raise APIRequestError(f"Missing required ticket fields: {', '.join(missing_fields)}")
            
            # Validate priority against backend schema
            valid_priorities = ['low', 'medium', 'high', 'urgent']
            priority = payload.get('priority', 'medium').lower()
            
            if priority not in valid_priorities:
                logger.warning(f"Invalid priority '{priority}', using 'medium'")
                payload['priority'] = 'medium'
            else:
                payload['priority'] = priority
            
            logger.debug(f"Creating ticket with payload: {payload}")
            response = self._make_request('POST', self.ENDPOINTS['tickets'], data=payload)
            
            # Parse response - API returns the ticket directly
            response_data = response if isinstance(response, dict) else response.json()
            
            logger.info(f"Ticket created successfully: {response_data.get('id', 'unknown')}")
            return response_data
            
        except Exception as e:
            logger.error(f"Error creating ticket directly: {str(e)}", exc_info=True)
            raise
    
    def update_ticket(
        self,
        ticket_id: str,
        **updates
    ) -> Dict[str, Any]:
        """
        Update an existing ticket.
        
        Args:
            ticket_id: ID of ticket to update
            **updates: Fields to update
            
        Returns:
            Updated ticket data
            
        Raises:
            APIConnectionError: Connection failed
            APIAuthenticationError: Authentication failed
            APIResponseError: Invalid response
        """
        try:
            endpoint = f"{self.ENDPOINTS['tickets']}/{ticket_id}"
            response = self._make_request('PUT', endpoint, data=updates)
            
            logger.info(f"Ticket {ticket_id} updated")
            return response
            
        except (APIConnectionError, APIAuthenticationError, APIResponseError):
            raise
    
    def get_ticket(self, ticket_id: str) -> Dict[str, Any]:
        """
        Retrieve a specific ticket.
        
        Args:
            ticket_id: ID of ticket to retrieve
            
        Returns:
            Ticket data
            
        Raises:
            APIConnectionError: Connection failed
            APIAuthenticationError: Authentication failed
            APIResponseError: Invalid response
        """
        try:
            endpoint = f"{self.ENDPOINTS['tickets']}/{ticket_id}"
            response = self._make_request('GET', endpoint)
            
            if isinstance(response, dict) and 'data' in response:
                return response['data']
            return response
            
        except (APIConnectionError, APIAuthenticationError, APIResponseError):
            raise
    
    def close(self) -> None:
        """Close the session and clean up resources."""
        if self.session:
            self.session.close()
            logger.debug("API client session closed")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()


# Convenience function
def get_api_client(settings: Optional[Settings] = None) -> TicketAPIClient:
    """
    Get or create an API client instance.
    
    Args:
        settings: Optional settings object
        
    Returns:
        TicketAPIClient instance
    """
    return TicketAPIClient(settings)


# Example usage
if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.DEBUG)
    
    try:
        # Create client
        client = TicketAPIClient()
        
        # Get companies
        print("Fetching companies...")
        companies = client.get_companies()
        print(f"Found {len(companies)} companies")
        
        # Get departments for first company
        if companies:
            company_id = companies[0].id
            print(f"\nFetching departments for {companies[0].name}...")
            departments = client.get_departments(company_id)
            print(f"Found {len(departments)} departments")
        
        client.close()
        
    except Exception as e:
        logger.error(f"Error: {e}")
