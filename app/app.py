import shutil
import os
import uuid
import tempfile

from fastapi import FastAPI, HTTPException, File, UploadFile, Depends, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from contextlib import asynccontextmanager

from app.schemas import UserCreate, UserRead, UserUpdate
from app.db import Post, User, create_db_and_tables, get_async_session
from app.images import imagekit
from app.users import auth_backend, current_active_user, fastapi_users


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)

# ---------------- AUTH ROUTERS ----------------

app.include_router(
    fastapi_users.get_auth_router(auth_backend),
    prefix="/auth/jwt",
    tags=["auth"],
)

app.include_router(
    fastapi_users.get_register_router(UserRead, UserCreate),
    prefix="/auth",
    tags=["auth"],
)

app.include_router(
    fastapi_users.get_reset_password_router(),
    prefix="/auth",
    tags=["auth"],
)

app.include_router(
    fastapi_users.get_verify_router(UserRead),
    prefix="/auth",
    tags=["auth"],
)

app.include_router(
    fastapi_users.get_users_router(UserRead, UserUpdate),
    prefix="/users",
    tags=["users"],
)

# ---------------- UPLOAD POST ----------------


@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    caption: str = Form(...),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_active_user),
):

    temp_file_path = None

    try:
        # create temporary file
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=os.path.splitext(file.filename)[1],
        ) as temp_file:

            temp_file_path = temp_file.name
            shutil.copyfileobj(file.file, temp_file)

        # upload to ImageKit
        with open(temp_file_path, "rb") as f:
            upload_result = imagekit.upload_file(
                file=f,
                file_name=file.filename,
            )

        if upload_result.response_metadata.http_status_code != 200:
            raise HTTPException(
                status_code=500,
                detail="Image upload to ImageKit failed",
            )

        # save post in database
        post = Post(
            caption=caption,
            url=upload_result.url,
            file_type="video"
            if file.content_type.startswith("video/")
            else "image",
            file_name=upload_result.name,
            user_id=user.id,
        )

        session.add(post)
        await session.commit()
        await session.refresh(post)

        return post

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"File upload failed: {str(e)}",
        )

    finally:
        # cleanup temp file
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)

        file.file.close()


# ---------------- FEED ----------------


@app.get("/feed")
async def get_feed(
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_active_user),
):

    result = await session.execute(
        select(Post).order_by(Post.created_at.desc()).limit(10)
    )

    posts = result.scalars().all()

    result = await session.execute(select(User))
    users = {u.id: u for u in result.scalars().all()}

    posts_data = []

    for post in posts:
        posts_data.append(
            {
                "id": str(post.id),
                "user_id": str(post.user_id),
                "caption": post.caption,
                "url": post.url,
                "file_type": post.file_type,
                "file_name": post.file_name,
                "created_at": post.created_at.isoformat(),
                "is_owner": post.user_id == user.id,
                "email": users.get(post.user_id).email
                if users.get(post.user_id)
                else "Unknown",
            }
        )

    return {"posts": posts_data}


# ---------------- DELETE POST ----------------


@app.delete("/posts/{post_id}")
async def delete_post(
    post_id: str,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_active_user),
):

    try:
        post_uuid = uuid.UUID(post_id)

        result = await session.execute(
            select(Post).where(Post.id == post_uuid)
        )

        post = result.scalars().first()

        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

        if post.user_id != user.id:
            raise HTTPException(
                status_code=403,
                detail="Not authorized to delete this post",
            )

        # delete file from ImageKit
        delete_result = imagekit.delete_file(file_name=post.file_name)

        if delete_result.response_metadata.http_status_code != 200:
            raise HTTPException(
                status_code=500,
                detail="Failed to delete file from ImageKit",
            )

        # delete from database
        await session.delete(post)
        await session.commit()

        return {"detail": "Post deleted successfully"}

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete post: {str(e)}",
        )