from pydantic import BaseModel, Field, ConfigDict

class AdvisorRequest(BaseModel):
    industry: str = Field(min_length=2, max_length=100)
    company_size: str = Field(min_length=1, max_length=50)
    user_count: int = Field(ge=1, le=1_000_000)
    budget: str = Field(default="Not specified", max_length=160)
    deployment: str = Field(default="No preference", max_length=100)
    requirements: list[str] = Field(default_factory=list, max_length=30)
    description: str = Field(min_length=10, max_length=4000)

class DiagnosticRequest(BaseModel):
    software_name: str = Field(min_length=2, max_length=160)
    category: str = Field(default="Other", max_length=80)
    environment: str = Field(default="Not specified", max_length=500)
    error_message: str = Field(min_length=3, max_length=1500)
    symptoms: str = Field(min_length=5, max_length=2500)
    business_impact: str = Field(min_length=5, max_length=1000)
    scope: str = Field(default="One user", max_length=100)

class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    vendor: str
    category: str
    description: str
    features: list
    deployment: list
    industries: list
    integrations: list
    pricing_model: str
    limitations: str
    source_url: str
    verified_at: str
