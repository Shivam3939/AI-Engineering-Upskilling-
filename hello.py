from pydantic import BaseModel, Field, field_validator, ValidationError

class User(BaseModel):
    id: int
    name: str = Field(min_length=2)
    email: str
    age: int | None = None

    @field_validator("email")
    @classmethod
    def must_have_at(cls, v: str) -> str:
        if "@" not in v:
            raise ValueError("invalid email")
        return v.lower()

u = User.model_validate({"id": "7", "name": "Asha", "email": "A@x.com"})
print(u.id)            # 7 (the string "7" was coerced to int)
print(u.model_dump())  # back to a dict

try:
    User(id="abc", name="A", email="nope")
except ValidationError as e:
    print(e.errors())  # a list of structured errors