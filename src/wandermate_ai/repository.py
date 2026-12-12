"""Data access layer for the WanderMate AI project. Provides a repository interface and two implementations: a mock repository for local testing, and an HTTP repository for live data access."""

import json
import os
from pathlib import Path
from typing import Protocol
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]


class TripRepository(Protocol):
    def get_trip(self, trip_id: str) -> dict: ...


class MockTripRepository:
    """A local fixture so we can learn/test without starting the Java app."""

    def get_trip(self, trip_id: str) -> dict:
        data = json.loads((ROOT / 'data' / 'sample_trip.json').read_text(encoding='utf-8'))
        if trip_id != data['id']:
            raise ValueError(f"Unknown mock trip ID: {trip_id}. Try demo-tokyo.")
        return data


class HttpWanderMateRepository:
    """Read-only adapter; matches Java's documented auth headers.

    The exact controller URL and response DTO must be verified against Swagger.
    This version assumes the JSON response directly represents a trip with
    destinations and activities; adapt the mapping once you've inspected the DTO.
    """

    def __init__(self):
        self.base_url = os.environ.get('WANDERMATE_BASE_URL', '').rstrip('/')
        self.path_template = os.environ.get('WANDERMATE_TRIP_PATH_TEMPLATE', '')
        self.access_token = os.environ.get('WANDERMATE_ACCESS_TOKEN', '')
        self.session_token = os.environ.get('WANDERMATE_SESSION_TOKEN', '')
        if not all((self.base_url, self.path_template, self.access_token, self.session_token)):
            raise ValueError('HTTP mode needs base URL, exact trip path, access token and session token in .env')
        if not self.path_template.startswith('/') or self.path_template.count('{trip_id}') != 1:
            raise ValueError('Trip path must begin with / and contain one {trip_id} placeholder')

    def get_trip(self, trip_id: str) -> dict:
        path = self.path_template.replace('{trip_id}', quote(trip_id, safe=''))
        req = Request(
            self.base_url + path,
            headers={
                'Authorization': 'Bearer ' + self.access_token,
                'Session-Token': self.session_token,
                'Accept': 'application/json',
            },
            method='GET',
        )
        try:
            with urlopen(req, timeout=12) as response:
                data = json.loads(response.read().decode('utf-8'))
        except HTTPError as exc:
            # Deliberately don't echo response bodies or secret headers.
            raise RuntimeError(f'WanderMate returned HTTP {exc.code}') from exc
        except URLError as exc:
            raise RuntimeError('Cannot reach WanderMate backend. Is Spring Boot running?') from exc
        if not isinstance(data, dict):
            raise ValueError('Expected JSON object. Adapt repository to your actual trip DTO.')
        return data


def make_repository() -> TripRepository:
    source = os.getenv('WANDERMATE_DATA_SOURCE', 'mock').lower().strip()
    if source == 'mock':
        return MockTripRepository()
    if source == 'http':
        return HttpWanderMateRepository()
    raise ValueError('WANDERMATE_DATA_SOURCE must be mock or http')
