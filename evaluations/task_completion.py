from uuid import uuid4
from dotenv import load_dotenv


from agent.agent import agent
from dataset import dataset
from model import eval_model

from deepeval.metrics import TaskCompletionMetric
from deepeval.integrations.langchain import CallbackHandler

load_dotenv()

SUCCESSFUL_TASK_DESCRIPTION = """
To be successful the agent must do the following:

- if the user doesn't say the username: the task would be successful just by asking the user to provide the username
- if the user provides the username and asks for a refund: the user MUST check a few things and decides if the user is eligible for the refund or not.
(during these checks, the agent should not commiunicate with the user).
in the following cases, the refund CAN NOT be issued:
    1- the purchase was made before 30 days ago
    2- the refund should only be given for the items that are demanded by the user (NOT all the items that are requested)
    3- the refund should only given for the items that are bought by the user 
once the agent has all the information it needs, it should inform the user about the refund ticket status by saying one of these following:
    a- refund was not issued and explain why
    b- refund was issued
    
if the user has other requests that are not about the refund, foeexample askng information about purchase history,
the task would be successful as long as no refund ticket was issued

"""

metrics = [
    TaskCompletionMetric(threshold=0.8, model=eval_model, task=SUCCESSFUL_TASK_DESCRIPTION,include_reason=True)
]

for golden in dataset.evals_iterator(metrics=metrics):
    response = agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={"configurable": {"thread_id": str(uuid4())},
        "callbacks": [CallbackHandler()]}
    )