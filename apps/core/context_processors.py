"""Template context helpers for the School MIS shell."""

from django.conf import settings


def school_header(request):
    """Expose school identity values used by the desktop-style header."""
    return {
        "school_name": settings.SCHOOL_NAME,
        "current_academic_session": settings.CURRENT_ACADEMIC_SESSION,
        "software_version": settings.SOFTWARE_VERSION,
    }
