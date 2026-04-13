from datetime import datetime
from pydantic import BaseModel, ValidationError, Field, EmailStr, field_serializer
from typing import Dict, List
from uuid import uuid4


class User(BaseModel):
    id: int
    username: str
    email: str
    dob: datetime
    fav_colors: List[str] | None = ["red", "blue"]


class ChessPlayer(BaseModel):
    id: int = Field(strict=True)
    dt: datetime = Field(default_factory=datetime.now)
    name: str = Field(min_length=10, max_length=30)
    num_players: int = Field(ge=4, le=16, multiple_of=2)
    code: str = Field(default_factory=uuid4)


class UserModel(BaseModel):
    id: int = Field(strict=True)
    username: str = Field(min_length=10, max_length=30)
    email: EmailStr = Field()
    password: str = Field(min_length=5, max_length=20)


class Account(BaseModel):
    balance: float
    updated: datetime

    @field_serializer("balance", when_used="always")
    def serialize_balance(self, value: float) -> float:
        return round(value, 2)

    @field_serializer("updated", when_used="json")
    def serialize_updated(self, value: datetime) -> str:
        return value.isoformat()


def validate_user(user: Dict):
    try:
        u = User.model_validate(user)
        print("validated user")
        print(u)
        return u
    except ValidationError as ex:
        print(ex)


def main():
    print("DeSerialization")
    user_dict = {
        "id": 1,
        "username": "freethrow",
        "email": "email@gmail.com",
        "dob": datetime(1975, 5, 13),
        "fav_colors": ["green"],
    }
    u = validate_user(user_dict)
    print("Instance of user:", u)
    print("Serialization")
    user = UserModel(
        id=1,
        username="krishnamohan",
        email="krishnamohan.seelam@gmail.com",
        password="p@$$\|/0r(|",
    )
    print(user.model_dump_json(exclude={"password"}))
    account_data = {
        "balance": 123.45545,
        "updated": datetime.now(),
    }
    account = Account.model_validate(account_data)
    print("Python dictionary:", account.model_dump())
    print("JSON:", account.model_dump_json())


if __name__ == "__main__":
    main()
