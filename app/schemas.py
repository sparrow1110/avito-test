from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class TeamMember(BaseModel):
    user_id: str
    username: str
    is_active: bool = True

class TeamCreate(BaseModel):
    team_name: str
    members: List[TeamMember]

class TeamResponse(BaseModel):
    team_name: str
    members: List[TeamMember]

class UserResponse(BaseModel):
    user_id: str
    username: str
    team_name: str
    is_active: bool

class PullRequestShort(BaseModel):
    pull_request_id: str
    pull_request_name: str
    author_id: str
    status: str

class PullRequestResponse(BaseModel):
    pull_request_id: str
    pull_request_name: str
    author_id: str
    status: str
    assigned_reviewers: List[str] = []
    createdAt: Optional[datetime] = None
    mergedAt: Optional[datetime] = None

class UserPRsResponse(BaseModel):
    user_id: str
    pull_requests: List[PullRequestShort] = []

class SetUserActive(BaseModel):
    user_id: str
    is_active: bool