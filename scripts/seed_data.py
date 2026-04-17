#!/usr/bin/env python3
"""Seed the database with test data (users and posts).

Run with:
  uv run python scripts/seed_data.py                    # 5000 users, 100000 posts
  uv run python scripts/seed_data.py 1000               # 1000 users, 100000 posts
  uv run python scripts/seed_data.py 5000 50000         # 5000 users, 50000 posts
  make seed                                             # 5000 users, 100000 posts
  make seed USER_COUNT=1000 POST_COUNT=50000            # custom counts

Ensure the database schema matches your models (run migrations or recreate tables).
"""

import asyncio
import random
import sys
from pathlib import Path

# Add project root so features is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession

from features.database import async_session_factory, engine
from features.models import Post, User

FIRST_NAMES = [
    "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda",
    "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
    "Thomas", "Sarah", "Charles", "Karen", "Christopher", "Lisa", "Daniel", "Nancy",
    "Matthew", "Betty", "Anthony", "Margaret", "Mark", "Sandra", "Donald", "Ashley",
    "Steven", "Kimberly", "Paul", "Emily", "Andrew", "Donna", "Joshua", "Michelle",
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
    "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
    "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker",
    "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill",
]

BATCH_SIZE = 5000
# Keep under ~30k params (PostgreSQL limit ~65k). 2 params/row -> 2k rows is safe.
POST_BATCH_SIZE = 10_000
DEFAULT_USER_COUNT = 50_000
DEFAULT_POST_COUNT = 10_000_000

POST_CONTENT_TEMPLATES = [
    "Just had an amazing day! %s",
    "Thinking about %s today.",
    "Can't believe it's already %s!",
    "Sharing some thoughts on %s.",
    "Update: %s",
    "Feeling grateful for %s.",
    "Working on something exciting: %s",
    "Had to share this: %s",
    "Quick update - %s",
    "Reflecting on %s this morning.",
]

POST_CONTENT_SUBJECTS = [
    "the weather", "this project", "coffee", "a good book",
    "the weekend", "life", "work", "travel plans", "dinner",
    "a walk", "music", "the news", "old friends", "new ideas",
]


def make_users(count: int) -> list[dict]:
    """Generate user dicts for bulk insert."""
    seen_emails: set[str] = set()
    users = []

    for i in range(count):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        base_email = f"{first.lower()}.{last.lower()}.{i}@test.local"
        email = base_email
        n = 0
        while email in seen_emails:
            n += 1
            email = f"{base_email.rsplit('@', 1)[0]}+{n}@test.local"
        seen_emails.add(email)

        users.append({
            "first_name": first,
            "last_name": last,
            "email": email,
            "password": "testpassword123",  # Plain placeholder for test data
        })
    return users


def make_posts(count: int, author_ids: list[int]) -> list[dict]:
    """Generate post dicts for bulk insert."""
    posts = []
    for i in range(count):
        template = random.choice(POST_CONTENT_TEMPLATES)
        subject = random.choice(POST_CONTENT_SUBJECTS)
        content = template % subject
        if random.random() < 0.3:
            content += " " + " ".join(random.choices(POST_CONTENT_SUBJECTS, k=2))
        author_id = random.choice(author_ids)
        posts.append({"author_id": author_id, "content": content})
    return posts


async def get_user_ids() -> list[int]:
    """Return all user IDs from the database."""
    async with async_session_factory() as session:
        result = await session.execute(select(User.id))
        return list(result.scalars().all())


async def seed_users(count: int = DEFAULT_USER_COUNT) -> int:
    """Insert users in batches. Returns number created."""
    async with async_session_factory() as session:
        result = await session.execute(select(User.id))
        existing = result.scalars().all()
        if existing:
            print(f"Database already has {len(existing)} users. Skipping seed.")
            return 0

    users_data = make_users(count)
    created = 0

    for i in range(0, len(users_data), BATCH_SIZE):
        batch = users_data[i : i + BATCH_SIZE]
        async with async_session_factory() as session:
            for ud in batch:
                session.add(User(**ud))
            await session.commit()
            created += len(batch)
            print(f"  Inserted {created}/{count} users...")

    return created


async def seed_posts(count: int, author_ids: list[int]) -> int:
    """Insert posts in batches. Returns number created.
    Generates one batch at a time to avoid loading all posts into memory.
    """
    if not author_ids:
        print("No users found. Seed users first.")
        return 0

    async with async_session_factory() as session:
        result = await session.execute(select(Post.id))
        existing = result.scalars().all()
        if existing:
            print(f"Database already has {len(existing)} posts. Skipping post seed.")
            return 0

    created = 0
    max_retries = 3
    for batch_start in range(0, count, POST_BATCH_SIZE):
        batch_size = min(POST_BATCH_SIZE, count - batch_start)
        batch = make_posts(batch_size, author_ids)
        for attempt in range(max_retries):
            try:
                async with async_session_factory() as session:
                    for pd in batch:
                        session.add(Post(**pd))
                    await session.commit()
                created += len(batch)
                print(f"  Inserted {created}/{count} posts...")
                break
            except DBAPIError as e:
                if "connection" in str(e.orig).lower() and attempt < max_retries - 1:
                    await asyncio.sleep(2 ** attempt)
                    continue
                raise

    return created


async def main():
    user_count = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_USER_COUNT
    post_count = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_POST_COUNT

    print(f"Seeding {user_count} users...")
    created_users = await seed_users(user_count)
    if created_users:
        print(f"Created {created_users} users.")

    user_ids = await get_user_ids()
    if not user_ids:
        print("No users in database. Exiting.")
        await engine.dispose()
        return

    print(f"Seeding {post_count} posts...")
    created_posts = await seed_posts(post_count, user_ids)
    if created_posts:
        print(f"Created {created_posts} posts.")

    print("Done.")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
