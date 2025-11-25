import random
from sqlalchemy.orm import Session
from . import models


def assign_reviewers(db: Session, pr: models.PullRequest):
    author = pr.author_rel
    if not author:
        return

    candidates = [
        user for user in author.team.members
        if user.is_active and user.user_id != pr.author_id
    ]

    if len(candidates) >= 2:
        selected = random.sample(candidates, 2)
    else:
        selected = candidates

    for user in selected:
        reviewer = models.PullRequestReviewer(pr_id=pr.id, user_id=user.user_id)
        db.add(reviewer)

    db.commit()


def reassign_reviewer(db: Session, pr: models.PullRequest, old_user_id: str):
    assignment = next(
        (r for r in pr.reviewers if r.user_id == old_user_id),
        None
    )
    if not assignment:
        return None

    db.delete(assignment)

    author = pr.author_rel
    if not author:
        db.commit()
        return None

    current_reviewers = {r.user_id for r in pr.reviewers}

    candidates = [
        user for user in author.team.members
        if user.is_active
        and user.user_id != pr.author_id
        and user.user_id not in current_reviewers
    ]

    if not candidates:
        db.commit()
        return None

    new_reviewer = random.choice(candidates)
    new_assignment = models.PullRequestReviewer(pr_id=pr.id, user_id=new_reviewer.user_id)
    db.add(new_assignment)
    db.commit()

    return new_reviewer.user_id