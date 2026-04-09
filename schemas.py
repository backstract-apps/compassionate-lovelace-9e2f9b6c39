from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Users(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Groups(BaseModel):
    name: Optional[str]=None
    invite_code: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadGroups(BaseModel):
    name: Optional[str]=None
    invite_code: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GroupMembers(BaseModel):
    group_id: int
    user_id: int
    role: Optional[str]=None


class ReadGroupMembers(BaseModel):
    group_id: int
    user_id: int
    role: Optional[str]=None
    class Config:
        from_attributes = True


class Events(BaseModel):
    group_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    event_date_dt: Optional[Any]=None
    location: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadEvents(BaseModel):
    group_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    event_date_dt: Optional[Any]=None
    location: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Rsvps(BaseModel):
    event_id: int
    user_id: int
    response: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadRsvps(BaseModel):
    event_id: int
    user_id: int
    response: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUsers(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: Union[int, float] = Field(...)
    email: Optional[str]=None
    password: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGroupMembers(BaseModel):
    group_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    role: Optional[str]=None

    class Config:
        from_attributes = True



class PutGroupMembersGroupId(BaseModel):
    group_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    role: Optional[str]=None

    class Config:
        from_attributes = True



class PostGroups(BaseModel):
    name: Optional[str]=None
    invite_code: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGroupsId(BaseModel):
    id: Union[int, float] = Field(...)
    name: Optional[str]=None
    invite_code: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRsvps(BaseModel):
    event_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    response: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRsvpsEventId(BaseModel):
    event_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    response: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEvents(BaseModel):
    group_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    event_date_dt: Optional[str]=None
    location: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEventsId(BaseModel):
    id: Union[int, float] = Field(...)
    group_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    event_date_dt: Optional[str]=None
    location: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGroupMembersGroupIdQueryParams(BaseModel):
    """Query parameter validation for get_group_members_group_id"""
    group_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class GetGroupsIdQueryParams(BaseModel):
    """Query parameter validation for get_groups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRsvpsEventIdQueryParams(BaseModel):
    """Query parameter validation for get_rsvps_event_id"""
    event_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class DeleteRsvpsEventIdQueryParams(BaseModel):
    """Query parameter validation for delete_rsvps_event_id"""
    event_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class GetEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGroupsIdQueryParams(BaseModel):
    """Query parameter validation for delete_groups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGroupMembersGroupIdQueryParams(BaseModel):
    """Query parameter validation for delete_group_members_group_id"""
    group_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True
