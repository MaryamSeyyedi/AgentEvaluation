from pydantic import BaseModel, Field

class Answer(BaseModel):
    
    answer: str  = Field(description="the answer which is needed for user's question")
    conversation: bool = Field(default=True,description="an indicator which shows that whether the conversation should continue or not. if the agent has made the decision about the refund it should be False, and if it needs more talk, then it should be True")
    
    
class PurchaseItem(BaseModel):
    
    name: str = Field(description="the name of the purchased item")