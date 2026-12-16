"""Enumeration of status codes for the data mapping processor."""

import enum


@enum.unique
class StatusCode(enum.Enum):
    """Standard HTTP response codes."""

    OK = 200
    CREATED = 201
    ACCEPTED = 202
    NO_CONTENT = 204

    # HTTP errors
    MISSING_FIELDS = 400
    FORBIDDEN = 403
    NOT_FOUND = 404
    CONFLICT = 409
    UNPROCESSABLE_ENTITY = 422
    SERVER_ERROR = 500
    BAD_GATEWAY = 502
    SERVICE_UNAVAILABLE = 503
