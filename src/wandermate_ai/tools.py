"""" Business functions layer for the WanderMate AI agent. These are deterministic tools that can be called by the LLM. """

from datetime import datetime
from typing import Any

from .repository import TripRepository


def get_trip(repository: TripRepository, trip_id: str) -> dict[str, Any]:
    """Retrieve a trip using the current user identity. No database direct access."""
    return repository.get_trip(trip_id)


def analyze_schedule(repository: TripRepository, trip_id: str, min_gap_minutes: int = 90) -> dict:
    """Find open time between activities, treating times as destination-local.

    This does NOT calculate driving times or assert real-world feasibility.
    Your Java backend already enforces date and overlap validations.
    """
    if not 1 <= min_gap_minutes <= 1440:
        raise ValueError('min_gap_minutes must be between 1 and 1440')
    trip = repository.get_trip(trip_id)
    activities = []
    for destination in trip.get('destinations', []):
        for activity in destination.get('activities', []):
            start = datetime.fromisoformat(activity['startAt'])
            end = datetime.fromisoformat(activity['endAt'])
            if end <= start:
                raise ValueError('Activity end must be after start')
            activities.append({'name': activity['name'], 'start': start, 'end': end})
    activities.sort(key=lambda item: item['start'])
    gaps = []
    for previous, next_activity in zip(activities, activities[1:]):
        if previous['end'].date() != next_activity['start'].date():
            continue  # Do not interpret overnight gaps as unscheduled daytime.
        minutes = int((next_activity['start'] - previous['end']).total_seconds() // 60)
        if minutes >= min_gap_minutes:
            gaps.append({
                'date': previous['end'].date().isoformat(),
                'after': previous['name'],
                'before': next_activity['name'],
                'available_minutes': minutes,
            })
    return {
        'trip_id': trip_id,
        'activity_count': len(activities),
        'gaps': gaps,
        'note': 'Gaps are based on scheduled times only; transit times and opening hours have not been verified.',
    }


TOOL_SCHEMAS = [
    {
        'type': 'function',
        'name': 'get_trip',
        'description': 'Read an existing WanderMate trip and its planned destinations and activities. Read-only.',
        'strict': True,
        'parameters': {
            'type': 'object',
            'properties': {'trip_id': {'type': 'string', 'description': 'Trip identifier'}},
            'required': ['trip_id'],
            'additionalProperties': False,
        },
    },
    {
        'type': 'function',
        'name': 'analyze_schedule',
        'description': 'Calculate gaps between scheduled activities in an existing trip. No travel-time predictions.',
        'strict': True,
        'parameters': {
            'type': 'object',
            'properties': {
                'trip_id': {'type': 'string', 'description': 'Trip identifier'},
                'min_gap_minutes': {'type': 'integer',
                                    'description': 'Only include gaps of at least this many minutes'},
            },
            'required': ['trip_id', 'min_gap_minutes'],
            'additionalProperties': False,
        },
    },
    {
        'type': 'function',
        'name': 'summarize_trip',
        'description': 'Summarize a WanderMate trip by counting its destinations and activities.',
        'strict': True,
        'parameters': {
            'type': 'object',
            'properties': {
                'trip_id': {
                    'type': 'string',
                    'description': 'Trip identifier',
                },
            },
            'required': ['trip_id'],
            'additionalProperties': False,
        },
    },

]


def summarize_trip(repository: TripRepository, trip_id: str) -> dict:
    """Return basic statistics about an existing WanderMate trip."""

    # Step 1: Retrieve the trip
    trip = repository.get_trip(trip_id)

    # Step 2: Get all destinations
    destinations = trip.get('destinations', [])

    # Step 3: Count the destinations
    destination_count = len(destinations)

    # Step 4: Count activities across ALL destinations
    activity_count = 0

    for destination in destinations:
        activities = destination.get('activities', [])
        activity_count += len(activities)

    # Step 5: Return structured data
    return {
        'trip_id': trip['id'],
        'trip_name': trip['name'],
        'destination_count': destination_count,
        'activity_count': activity_count,
    }


def execute_tool(repository: TripRepository, name: str, arguments: dict) -> dict:
    if name == 'get_trip':
        return get_trip(repository, arguments['trip_id'])
    if name == 'analyze_schedule':
        return analyze_schedule(repository, arguments['trip_id'], arguments['min_gap_minutes'])
    if name == 'summarize_trip':
        return summarize_trip(repository, arguments['trip_id'])
    raise ValueError(f'Unpermitted tool: {name}')

