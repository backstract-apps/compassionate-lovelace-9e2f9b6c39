from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import os
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


async def get_users(request: Request, db: Session):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request, db: Session
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """aBiSm5ryGdKju5YxbLxhKQnR88_ERcWuE9R_RnhNyKc="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_group_members(request: Request, db: Session):

    query = db.query(models.GroupMembers)

    group_members_all = query.all()
    group_members_all = (
        [new_data.to_dict() for new_data in group_members_all]
        if group_members_all
        else group_members_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"group_members_all": group_members_all},
    }
    return res


async def get_group_members_group_id(
    request: Request, db: Session, group_id: Union[int, float]
):

    query = db.query(models.GroupMembers)
    query = query.filter(and_(models.GroupMembers.group_id == group_id))

    group_members_one = query.first()

    group_members_one = (
        (
            group_members_one.to_dict()
            if hasattr(group_members_one, "to_dict")
            else vars(group_members_one)
        )
        if group_members_one
        else group_members_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"group_members_one": group_members_one},
    }
    return res


async def post_group_members(
    request: Request,
    db: Session,
    raw_data: schemas.PostGroupMembers,
):
    group_id: Union[int, float] = raw_data.group_id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role

    record_to_be_added = {"role": role, "user_id": user_id, "group_id": group_id}
    new_group_members = models.GroupMembers(**record_to_be_added)
    db.add(new_group_members)
    db.commit()
    db.refresh(new_group_members)
    group_members_inserted_record = new_group_members.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"group_members_inserted_record": group_members_inserted_record},
    }
    return res


async def put_group_members_group_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGroupMembersGroupId,
):
    group_id: Union[int, float] = raw_data.group_id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role

    query = db.query(models.GroupMembers)
    query = query.filter(and_(models.GroupMembers.group_id == group_id))
    group_members_edited_record = query.first()

    if group_members_edited_record:
        for key, value in {
            "role": role,
            "user_id": user_id,
            "group_id": group_id,
        }.items():
            setattr(group_members_edited_record, key, value)

        db.commit()

        db.refresh(group_members_edited_record)

        group_members_edited_record = (
            group_members_edited_record.to_dict()
            if hasattr(group_members_edited_record, "to_dict")
            else vars(group_members_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"group_members_edited_record": group_members_edited_record},
    }
    return res


async def get_groups(request: Request, db: Session):

    query = db.query(models.Groups)

    groups_all = query.all()
    groups_all = (
        [new_data.to_dict() for new_data in groups_all] if groups_all else groups_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"groups_all": groups_all},
    }
    return res


async def get_groups_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Groups)
    query = query.filter(and_(models.Groups.id == id))

    groups_one = query.first()

    groups_one = (
        (groups_one.to_dict() if hasattr(groups_one, "to_dict") else vars(groups_one))
        if groups_one
        else groups_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"groups_one": groups_one},
    }
    return res


async def post_groups(
    request: Request,
    db: Session,
    raw_data: schemas.PostGroups,
):
    name: str = raw_data.name
    invite_code: str = raw_data.invite_code
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "invite_code": invite_code,
        "created_at_dt": created_at_dt,
    }
    new_groups = models.Groups(**record_to_be_added)
    db.add(new_groups)
    db.commit()
    db.refresh(new_groups)
    groups_inserted_record = new_groups.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"groups_inserted_record": groups_inserted_record},
    }
    return res


async def put_groups_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGroupsId,
):
    id: Union[int, float] = raw_data.id
    name: str = raw_data.name
    invite_code: str = raw_data.invite_code
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Groups)
    query = query.filter(and_(models.Groups.id == id))
    groups_edited_record = query.first()

    if groups_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "invite_code": invite_code,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(groups_edited_record, key, value)

        db.commit()

        db.refresh(groups_edited_record)

        groups_edited_record = (
            groups_edited_record.to_dict()
            if hasattr(groups_edited_record, "to_dict")
            else vars(groups_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"groups_edited_record": groups_edited_record},
    }
    return res


async def get_rsvps(request: Request, db: Session):

    query = db.query(models.Rsvps)

    rsvps_all = query.all()
    rsvps_all = (
        [new_data.to_dict() for new_data in rsvps_all] if rsvps_all else rsvps_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rsvps_all": rsvps_all},
    }
    return res


async def get_rsvps_event_id(
    request: Request, db: Session, event_id: Union[int, float]
):

    query = db.query(models.Rsvps)
    query = query.filter(and_(models.Rsvps.event_id == event_id))

    rsvps_one = query.first()

    rsvps_one = (
        (rsvps_one.to_dict() if hasattr(rsvps_one, "to_dict") else vars(rsvps_one))
        if rsvps_one
        else rsvps_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rsvps_one": rsvps_one},
    }
    return res


async def post_rsvps(
    request: Request,
    db: Session,
    raw_data: schemas.PostRsvps,
):
    event_id: Union[int, float] = raw_data.event_id
    user_id: Union[int, float] = raw_data.user_id
    response: str = raw_data.response
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "event_id": event_id,
        "response": response,
        "created_at_dt": created_at_dt,
    }
    new_rsvps = models.Rsvps(**record_to_be_added)
    db.add(new_rsvps)
    db.commit()
    db.refresh(new_rsvps)
    rsvps_inserted_record = new_rsvps.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rsvps_inserted_record": rsvps_inserted_record},
    }
    return res


async def put_rsvps_event_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRsvpsEventId,
):
    event_id: Union[int, float] = raw_data.event_id
    user_id: Union[int, float] = raw_data.user_id
    response: str = raw_data.response
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Rsvps)
    query = query.filter(and_(models.Rsvps.event_id == event_id))
    rsvps_edited_record = query.first()

    if rsvps_edited_record:
        for key, value in {
            "user_id": user_id,
            "event_id": event_id,
            "response": response,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(rsvps_edited_record, key, value)

        db.commit()

        db.refresh(rsvps_edited_record)

        rsvps_edited_record = (
            rsvps_edited_record.to_dict()
            if hasattr(rsvps_edited_record, "to_dict")
            else vars(rsvps_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rsvps_edited_record": rsvps_edited_record},
    }
    return res


async def delete_rsvps_event_id(
    request: Request, db: Session, event_id: Union[int, float]
):

    query = db.query(models.Rsvps)
    query = query.filter(and_(models.Rsvps.event_id == event_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        rsvps_deleted = record_to_delete.to_dict()
    else:
        rsvps_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rsvps_deleted": rsvps_deleted},
    }
    return res


async def get_events(request: Request, db: Session):

    query = db.query(models.Events)

    events_all = query.all()
    events_all = (
        [new_data.to_dict() for new_data in events_all] if events_all else events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"events_all": events_all},
    }
    return res


async def get_events_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Events)
    query = query.filter(and_(models.Events.id == id))

    events_one = query.first()

    events_one = (
        (events_one.to_dict() if hasattr(events_one, "to_dict") else vars(events_one))
        if events_one
        else events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"events_one": events_one},
    }
    return res


async def post_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostEvents,
):
    group_id: Union[int, float] = raw_data.group_id
    title: str = raw_data.title
    event_date_dt: str = convert_to_datetime(raw_data.event_date_dt)
    location: str = raw_data.location
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "group_id": group_id,
        "location": location,
        "created_at_dt": created_at_dt,
        "event_date_dt": event_date_dt,
    }
    new_events = models.Events(**record_to_be_added)
    db.add(new_events)
    db.commit()
    db.refresh(new_events)
    events_inserted_record = new_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"events_inserted_record": events_inserted_record},
    }
    return res


async def put_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEventsId,
):
    id: Union[int, float] = raw_data.id
    group_id: Union[int, float] = raw_data.group_id
    title: str = raw_data.title
    event_date_dt: str = convert_to_datetime(raw_data.event_date_dt)
    location: str = raw_data.location
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Events)
    query = query.filter(and_(models.Events.id == id))
    events_edited_record = query.first()

    if events_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "group_id": group_id,
            "location": location,
            "created_at_dt": created_at_dt,
            "event_date_dt": event_date_dt,
        }.items():
            setattr(events_edited_record, key, value)

        db.commit()

        db.refresh(events_edited_record)

        events_edited_record = (
            events_edited_record.to_dict()
            if hasattr(events_edited_record, "to_dict")
            else vars(events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"events_edited_record": events_edited_record},
    }
    return res


async def delete_events_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Events)
    query = query.filter(and_(models.Events.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        events_deleted = record_to_delete.to_dict()
    else:
        events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"events_deleted": events_deleted},
    }
    return res


async def delete_groups_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Groups)
    query = query.filter(and_(models.Groups.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        groups_deleted = record_to_delete.to_dict()
    else:
        groups_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"groups_deleted": groups_deleted},
    }
    return res


async def delete_group_members_group_id(
    request: Request, db: Session, group_id: Union[int, float]
):

    query = db.query(models.GroupMembers)
    query = query.filter(and_(models.GroupMembers.group_id == group_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        group_members_deleted = record_to_delete.to_dict()
    else:
        group_members_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"group_members_deleted": group_members_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """aBiSm5ryGdKju5YxbLxhKQnR88_ERcWuE9R_RnhNyKc="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(request: Request, db: Session):

    # get auth header

    try:
        auth_header = request.headers.get("authorization").replace("Bearer ", "")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """aBiSm5ryGdKju5YxbLxhKQnR88_ERcWuE9R_RnhNyKc=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": user_profile},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request, db: Session
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaHZhbXRlc3RpbmcwMTExMTExQHlvcG1haWwuY29tIiwgInVzZXJfaWQiOiAiNzZhMmYxOTdmNGU1NGZmNThmM2Q3ZWRiOTg4OGZhYjMiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjExMyIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiNzZhMmYxOTdmNGU1NGZmNThmM2Q3ZWRiOTg4OGZhYjMiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3NzYzMTY1MjYsICJleHBpcnlfdGltZSI6IDE3NzYzMTY1MjZ98F2Je0cUl-VvF5IbCROgNm6kHgPHwCidrYMpuj3OeNbm8z9Rtn5r38oDOptPWDqGl3ON2-Udf32Moj18bQg6Ag",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_71b9d84851d94764b211d6bfa2667399",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
