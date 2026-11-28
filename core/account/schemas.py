from pydantic import BaseModel, Field, model_validator


class RegistrationSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=250)
    password: str = Field(..., min_length=8, max_length=72)
    confirm_password: str = Field(..., min_length=8, max_length=72)

    @model_validator(mode="after")
    def check_passwords_match(self) -> "RegistrationSchema":
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self


class LoginSchema(BaseModel):
    username: str = Field(...)
    password: str = Field(...)


class RefreshAccessTokenSchema(BaseModel):
    refresh_token: str = Field(...)


class AccessTokenVerifySchema(BaseModel):
    access_token: str = Field(...)


class TokenPairSchema(BaseModel):
    access: str
    refresh: str
    token_type: str = "Bearer"
    access_expires_in: int
    refresh_expires_in: int


class LogoutSchema(BaseModel):
    refresh_token: str
