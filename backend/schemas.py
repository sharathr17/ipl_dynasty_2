from typing import List, Literal, Optional
from pydantic import BaseModel, Field

TeamCode = Literal["MI", "CSK", "RCB", "KKR", "SRH", "GT"]


class RegisterReq(BaseModel):
    username: str = Field(min_length=3, max_length=32)
    email: str = Field(min_length=5, max_length=120)
    password: str = Field(min_length=6, max_length=128)


class LoginReq(BaseModel):
    email: str = Field(min_length=3, max_length=120)
    password: str = Field(min_length=1, max_length=128)


class CreateDynastyReq(BaseModel):
    name: str = Field(default="My IPL Dynasty", min_length=2, max_length=60)
    user_team_id: TeamCode


class BidReq(BaseModel):
    jump_lakhs: int = Field(default=0, ge=0, le=500)


class AutoBidReq(BaseModel):
    active: bool


class InitTournamentReq(BaseModel):
    format: Literal["SINGLE", "DOUBLE"]


class SetXIReq(BaseModel):
    player_ids: List[int] = Field(min_length=11, max_length=11)


class TossCallReq(BaseModel):
    call: Literal["HEADS", "TAILS"]


class TossDecisionReq(BaseModel):
    decision: Literal["BAT", "BOWL"]


class PickPlayerReq(BaseModel):
    player_id: int = Field(gt=0)


class SwapOpenersReq(BaseModel):
    striker_id: int = Field(gt=0)
    non_striker_id: int = Field(gt=0)


class TacticReq(BaseModel):
    tempo: Optional[Literal["BALANCED", "BLITZ", "LOCKDOWN"]] = None
    bowl_tactic: Optional[Literal["STANDARD", "ATTACKING", "YORKER_LOCK"]] = None
    aim_zone: Optional[Literal["AUTO", "OFF", "STRAIGHT", "LEG", "YORKER", "GOOD", "SHORT"]] = None


class SimBallReq(BaseModel):
    mode: Literal["BALL", "OVER", "INNINGS", "MATCH"] = "BALL"


class ImpactSubReq(BaseModel):
    in_player_id: int = Field(gt=0)
    out_player_id: int = Field(gt=0)


class ConvertTreasuryReq(BaseModel):
    treasury_lakhs: int = Field(gt=0, le=5000)


class PlayerActionReq(BaseModel):
    player_id: int = Field(gt=0)


class TradeSwapReq(BaseModel):
    my_player_id: int = Field(gt=0)
    ai_player_id: int = Field(gt=0)
    cash_lakhs: int = Field(default=0, ge=0, le=5000)


class UpgradePlayerReq(BaseModel):
    focus: Literal["BAT", "BOWL"] = "BAT"
