from typing import Annotated

from pydantic import Field

# Largest value of a PostgreSQL INTEGER: anything bigger is rejected with a 422.
DbId = Annotated[int, Field(ge=1, le=2_147_483_647)]
