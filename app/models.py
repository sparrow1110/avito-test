from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, PrimaryKeyConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

class Team(Base):
    __tablename__ = "teams"

    name = Column(String, primary_key=True)
    members = relationship("User", back_populates="team", cascade="all, delete-orphan")

class User(Base):
    __tablename__ = "users"

    user_id = Column(String, primary_key=True)
    username = Column(String, nullable=False)
    team_name = Column(String, ForeignKey("teams.name"), nullable=False)
    is_active = Column(Boolean, default=True)

    team = relationship("Team", back_populates="members")
    authored_prs = relationship("PullRequest", back_populates="author_rel")
    reviews = relationship("PullRequestReviewer", back_populates="reviewer_rel")

class PullRequest(Base):
    __tablename__ = "pull_requests"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    author_id = Column(String, ForeignKey("users.user_id"), nullable=False)
    status = Column(String, default="OPEN")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    merged_at = Column(DateTime(timezone=True), nullable=True)

    author_rel = relationship("User", back_populates="authored_prs")
    reviewers = relationship("PullRequestReviewer", back_populates="pr_rel", cascade="all, delete-orphan")

class PullRequestReviewer(Base):
    __tablename__ = "pull_request_reviewers"
    __table_args__ = (PrimaryKeyConstraint('pr_id', 'user_id'),)

    pr_id = Column(String, ForeignKey("pull_requests.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.user_id"), nullable=False)

    pr_rel = relationship("PullRequest", back_populates="reviewers")
    reviewer_rel = relationship("User", back_populates="reviews")