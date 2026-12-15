from uuid import uuid4
from dotenv import load_dotenv

from agent.agent import agent
from model import eval_model
from dataset import dataset

from deepeval.metrics import (
    ArgumentCorrectnessMetric,
    GEval,
    PlanAdherenceMetric,
    PlanQualityMetric,
    StepEfficiencyMetric,
    TaskCompletionMetric,
    ToolCorrectnessMetric,
)
from deepeval.integrations.langchain import CallbackHandler
from deepeval.test_case import LLMTestCase, ToolCall, SingleTurnParams, ToolCallParams
from deepeval import evaluate
from deepeval.evaluate import CacheConfig, DisplayConfig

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


def build_metrics():
    
    trace_metrics = [
        TaskCompletionMetric(
            threshold=0.8,
            model=eval_model,
            task=SUCCESSFUL_TASK_DESCRIPTION,
            include_reason=True,
        ),
        StepEfficiencyMetric(
            threshold=0.8, model=eval_model, include_reason=True,
        ),
        PlanQualityMetric(
            threshold=0.8, model=eval_model, include_reason=True,
        ),
        PlanAdherenceMetric(
            threshold=0.8, model=eval_model, include_reason=True,
        ),
    ]
    
    single_turn_metrics = [
        ArgumentCorrectnessMetric(
            threshold=None, 
            model=eval_model,
            include_reason=True,
        ),
        ToolCorrectnessMetric(
            threshold=0.9, 
            model=eval_model,
            include_reason=True,
            evaluation_params=[ToolCallParams.INPUT_PARAMETERS]
        ),
        GEval(
            name="Answer Correctness",
            evaluation_params=[
                SingleTurnParams.INPUT,
                SingleTurnParams.ACTUAL_OUTPUT,
                SingleTurnParams.EXPECTED_OUTPUT,
            ],
            evaluation_steps=[
                "Check that the actual output and expected output have the same "
                "logical conclusion about the user's request.",
            ],
            threshold=0.8,
            model=eval_model,
            verbose_mode=True,
        ),
    ]
    
    return trace_metrics, single_turn_metrics


def main():
    
    trace_metrics, single_turn_metrics = build_metrics()
    cache_config = CacheConfig(use_cache=False, write_cache=False)
    display_config = DisplayConfig(inspect_after_run=False)
    test_cases = []
    
    for golden in dataset.evals_iterator(
        metrics=trace_metrics,
        cache_config=cache_config,
        display_config=display_config
    ):
        response = agent.invoke(
            {"messages": [{"role": "user", "content": golden.input}]},
            config={
                "configurable": {"thread_id": str(uuid4())},
                "callbacks": [CallbackHandler()],
            },
        )
        
        answer = response["structured_response"].answer
        
        tools_called = []
        for message in response["messages"]:
            for tool_call in getattr(message, "tool_calls", []) or []:
                tools_called.append(
                    ToolCall(
                        name=tool_call["name"],
                        input_parameters=tool_call["args"]
                    )
                )
        
        test_cases.append(
            LLMTestCase(
                input=golden.input,
                actual_output=response["structured_response"].answer,
                expected_output=golden.expected_output,
                tools_called=tools_called,
                expected_tools=golden.expected_tools,
            )
        )
    
    evaluate(
        test_cases=test_cases,
        metrics=single_turn_metrics,
        cache_config=cache_config,
        display_config=display_config
    )
    
    print(f"Completed all 7 metrics for {len(test_cases)} test cases.")
    
    
if __name__ == "__main__":
    main()  