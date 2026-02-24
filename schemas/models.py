from pydantic import BaseModel, Field, validator
from typing import Optional, Literal

class RFIData(BaseModel):
    # Placeholder for RFI data structure, to be filled according to Procore's RFI fields
    subject: Optional[str]
    question: Optional[str]
    due_date: Optional[str]

class ProcoreAPIInput(BaseModel):
    operation: Literal['retrieve', 'create', 'update'] = Field(..., description="The type of operation to perform (e.g., 'retrieve', 'create', 'update') on RFIs.")
    rfiData: Optional[RFIData] = Field(None, description="The data object containing necessary fields for RFI creation or update. Required for 'create' or 'update' operations.")
    client_id: str = Field(..., description="The client ID for authentication.")
    client_secret: str = Field(..., description="The client secret for authentication.")
    company_id: str = Field(..., description="The Procore company ID.")

    @validator('rfiData', always=True)
    def check_rfi_data(cls, value, values):
        if values['operation'] in ['create', 'update'] and value is None:
            raise ValueError("rfiData is required for 'create' or 'update' operations.")
        return value