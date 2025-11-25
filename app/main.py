from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy.orm import Session
from . import models, schemas, services, dependencies
from datetime import datetime, timezone

app = FastAPI(
    title="PR Reviewer Assignment Service",
)

@app.get("/health")
def health_check(db: Session = Depends(dependencies.get_db)):
    try:
        db.execute("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except Exception:
        return {"status": "unhealthy", "database": "disconnected"}, 503

@app.post("/team/add", status_code=201)
def create_team(team: schemas.TeamCreate, db: Session = Depends(dependencies.get_db)):
    if db.query(models.Team).filter(models.Team.name == team.team_name).first():
        raise HTTPException(400, detail={"error": {"code": "TEAM_EXISTS", "message": "team_name already exists"}})

    db_team = models.Team(name=team.team_name)
    db.add(db_team)

    for member in team.members:
        db_user = models.User(
            user_id=member.user_id,
            username=member.username,
            team_name=team.team_name,
            is_active=member.is_active
        )
        db.add(db_user)

    db.commit()
    db.refresh(db_team)
    return {"team": schemas.TeamResponse(team_name=db_team.name, members=team.members)}

@app.get("/team/get")
def get_team(team_name: str, db: Session = Depends(dependencies.get_db)):
    team = db.query(models.Team).filter(models.Team.name == team_name).first()
    if not team:
        raise HTTPException(404, detail={"error": {"code": "NOT_FOUND", "message": "resource not found"}})
    members = [
        schemas.TeamMember(user_id=u.user_id, username=u.username, is_active=u.is_active)
        for u in team.members
    ]
    return schemas.TeamResponse(team_name=team_name, members=members)

@app.post("/users/setIsActive")
def set_user_active(data: schemas.SetUserActive, db: Session = Depends(dependencies.get_db)):
    user_id = data.user_id
    is_active = data.is_active
    user = db.query(models.User).filter(models.User.user_id == user_id).first()
    if not user:
        raise HTTPException(404, detail={"error": {"code": "NOT_FOUND", "message": "resource not found"}})
    user.is_active = is_active
    db.commit()
    db.refresh(user)
    return {"user": schemas.UserResponse(
        user_id=user.user_id,
        username=user.username,
        team_name=user.team_name,
        is_active=user.is_active
    )}

@app.post("/pullRequest/create", status_code=201)
def create_pr(data: dict, db: Session = Depends(dependencies.get_db)):
    pr_id = data["pull_request_id"]
    if db.query(models.PullRequest).filter(models.PullRequest.id == pr_id).first():
        raise HTTPException(409, detail={"error": {"code": "PR_EXISTS", "message": "PR id already exists"}})

    author = db.query(models.User).filter(models.User.user_id == data["author_id"]).first()
    if not author:
        raise HTTPException(404, detail={"error": {"code": "NOT_FOUND", "message": "resource not found"}})

    pr = models.PullRequest(
        id=pr_id,
        name=data["pull_request_name"],
        author_id=data["author_id"],
        status="OPEN"
    )
    db.add(pr)
    db.commit()

    services.assign_reviewers(db, pr)
    db.refresh(pr)

    reviewers = [r.user_id for r in pr.reviewers]
    return {"pr": schemas.PullRequestResponse(
        pull_request_id=pr.id,
        pull_request_name=pr.name,
        author_id=pr.author_id,
        status=pr.status,
        assigned_reviewers=reviewers,
        createdAt=pr.created_at
    )}

@app.post("/pullRequest/merge")
def merge_pr(data: dict, db: Session = Depends(dependencies.get_db)):
    pr_id = data["pull_request_id"]
    pr = db.query(models.PullRequest).filter(models.PullRequest.id == pr_id).first()
    if not pr:
        raise HTTPException(404, detail={"error": {"code": "NOT_FOUND", "message": "resource not found"}})

    if pr.status != "MERGED":
        pr.status = "MERGED"
        pr.merged_at = datetime.now(timezone.utc)
        db.commit()

    db.refresh(pr)
    reviewers = [r.user_id for r in pr.reviewers]
    return {"pr": schemas.PullRequestResponse(
        pull_request_id=pr.id,
        pull_request_name=pr.name,
        author_id=pr.author_id,
        status=pr.status,
        assigned_reviewers=reviewers,
        createdAt=pr.created_at,
        mergedAt=pr.merged_at
    )}

@app.post("/pullRequest/reassign")
def reassign(data: dict, db: Session = Depends(dependencies.get_db)):
    pr_id = data["pull_request_id"]
    old_id = data["old_user_id"]

    pr = db.query(models.PullRequest).filter(models.PullRequest.id == pr_id).first()
    if not pr:
        raise HTTPException(404, detail={"error": {"code": "NOT_FOUND", "message": "resource not found"}})

    if pr.status == "MERGED":
        raise HTTPException(409, detail={"error": {"code": "PR_MERGED", "message": "cannot reassign on merged PR"}})

    new_id = services.reassign_reviewer(db, pr, old_id)
    if new_id is None:
        current = {r.user_id for r in pr.reviewers}
        if old_id not in current:
            raise HTTPException(409, detail={"error": {"code": "NOT_ASSIGNED", "message": "reviewer is not assigned to this PR"}})
        raise HTTPException(409, detail={"error": {"code": "NO_CANDIDATE", "message": "no active replacement candidate in team"}})

    db.refresh(pr)
    reviewers = [r.user_id for r in pr.reviewers]
    return {
        "pr": schemas.PullRequestResponse(
            pull_request_id=pr.id,
            pull_request_name=pr.name,
            author_id=pr.author_id,
            status=pr.status,
            assigned_reviewers=reviewers,
            createdAt=pr.created_at,
            mergedAt=pr.merged_at
        ),
        "replaced_by": new_id
    }

@app.get("/users/getReview")
def get_user_reviews(user_id: str, db: Session = Depends(dependencies.get_db)):
    user = db.query(models.User).filter(models.User.user_id == user_id).first()
    if not user:
        raise HTTPException(404, detail={"error": {"code": "NOT_FOUND", "message": "resource not found"}})

    prs = db.query(models.PullRequest).join(models.PullRequestReviewer).filter(
        models.PullRequestReviewer.user_id == user_id
    ).all()

    result = [
        schemas.PullRequestShort(
            pull_request_id=pr.id,
            pull_request_name=pr.name,
            author_id=pr.author_id,
            status=pr.status
        ) for pr in prs
    ]
    return {"user_id": user_id, "pull_requests": result}


@app.get("/stats/assignments")
def stats_assignments(db: Session = Depends(dependencies.get_db)):
    from sqlalchemy import func
    stats = db.query(
        models.PullRequestReviewer.user_id,
        models.User.username,
        func.count().label('count')
    ).join(models.User).group_by(models.PullRequestReviewer.user_id, models.User.username).all()

    return {
        "assignments_per_user": [
            {"user_id": s.user_id, "username": s.username, "assignments": s.count}
            for s in stats
        ]
    }