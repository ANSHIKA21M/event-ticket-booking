from datetime import datetime
from typing import Annotated

from pydantic import PlainSerializer

# Output datetimes always end with "Z" so the browser knows they are UTC
UtcDateTime = Annotated[datetime, PlainSerializer(lambda d: d.isoformat() + "Z", return_type=str)]