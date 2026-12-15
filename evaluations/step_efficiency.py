from uuid import uuid4
from dotenv import load_dotenv


from agent.agent import agent
from dataset import dataset
from model import eval_model

from deepeval.metrics import StepEfficiencyMetric
from deepeval.integrations.langchain import CallbackHandler

load_dotenv()


metrics = [StepEfficiencyMetric(threshold=0.8, model=eval_model, include_reason=True)]

for golden in dataset.evals_iterator(metrics=metrics):
    response = agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={"configurable": {"thread_id": str(uuid4())},
        "callbacks": [CallbackHandler()]}
    )