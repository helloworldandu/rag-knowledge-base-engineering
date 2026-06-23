from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=3, ge=1, le=10)
    max_score: float | None = Field(default=None, gt=0)


class SourceItem(BaseModel):
    source: str
    page: int | None = None
    score: float
    content: str


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceItem]


class UploadTextRequest(BaseModel):
    filename: str = Field(..., min_length=1)
    text: str = Field(..., min_length=1)
    strategy: str = Field(default="recursive")


class UploadTextResponse(BaseModel):
    message: str
    filename: str
    chunks: int
    status: str


class UploadPdfRequest(BaseModel):
    file_path: str = Field(..., min_length=1)


class UploadPdfResponse(BaseModel):
    file_path: str
    message: str
    chunks: int
    status: str

