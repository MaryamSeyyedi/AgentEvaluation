# MCP Trip Assistant

Implementation of an AI refund support agent, trace the tool_calls and evaluate the answers and the behavior with the help of DeepEval evaluation metrics:<br/>
    
* Build tool using agent with system prompt, conversation memory and structured response
* Define different scenarios and evaluation cases
* Capture the LangChain execution trces with DeepEval's CallbackHandler
* Evaluate task completion, efficiency, planning, tool selection, arguments selection and answer correctness



## Technology Stack

| Component  | Technology |
| ------------- | ------------- |
| Evaluation  | DeepEval  |
| LLM  | OpenAI  |
| Backend  | Python and LangChain  |



## Prerequisites
- API Keys:
	- OpenAI


## Installation

Create Conda environment, install requirements:
```
python -m venv .venv
source .venv\Scripts\activate
pip install -r requirements.tx
```

## Run App

Start the evaluation:

```
python evaluations\all_evaluations.py
```
 

## Workflow

1. The user submits the username and refund request 
2. The agent checks if the username exists in data, if it does not, it should asks for a valid username => get_user_purchase_history tool
3. The agents checks if the items that were requested for refund are in user's purchase history or not. if they are, they must have been purchased in less than 30 days ago => [get_user_purchase_history + get_today_date + calculate_right_refund] tools
4. The agent issues the refund ticket and sends it to appropriate team to make the refund. => issue_refund ticket tool

## Evaluation Metrics

| Metric  | DeepEval Metric | Args | Description |
| ------------- | ------------- | ------------- | ------------- |
| Task Completion  | TaskCompletionMetric  | Task description + Execution trace  | Checks whether the agent has done the task under the predefined rules or not   |
| Step Efficiency  | StepEfficiencyMetric  | Execution trace  | Checks whether the agent has taken unnecessary or redundant steps or not   |
| Plan Quality  | PlanQualityMetric  | Execution trace  | Checks whether the agent's plan is suitable for the task or not  |
| Plan Adherence  | PlanAdherenceMetric  | Execution trace  | Checks whether the execution follows the agen's plan or not  |
| Tool Correctness  | ToolCorrectnessMetric  | tool calls + expected tool calls + user input +  agent's final answer | Checks whether the agent has called the expected tools or not |
| Argument Correctness  | ArgumentCorrectnessMetric  | tool calls + tool call arguments + user input +  agent's final answer | Checks whether the tool inputs are appropriate for the request or not  |
| Answer Correctness  | GEval  | user input +  agent's final answer + expected answer | Checks whether the answer reaches to the logical conclusion or not  |


## Evaluation Dataset


| Scenario  | Expected Behavior |
| ------------- | ------------- |
| user130: refund headphones  | Issue a $35 refund ticket  |
| user123: refund book  | Deny the refund because the purchase is over 30 days old  |
| user131: refund only the mouse  | Issue a $20 ticket for the mouse only  |
| user132: refund paintbrush and canvas  | 	Issue a $34 ticket for both requested items  |
| user129: ask about returning the USB drive  | Quote $16 without issuing a ticket  |
| Username missing  | Ask for the username  |
| Unknown customer user999  | 	Explain that no account was found; issue no ticket  |
| user131: request an unpurchased keyboard  | Explain that the item was not found; issue no ticket  |


## Evaluation Results

Evaluation results over 8 test cases (dataset.py)

| Metric  | Average Score | Pass Rate |
| ------------- | ------------- | ------------- |
| Task completion  | 0.92  | 87.50% |
| Argument correctness  | 0.62  | 25.00% |
| Step efficiency  | 0.97  | 87.50% |
| Tool correctness  | 0.77  | 50.00% |
| Plan adherence  | 0.88  | 87.50% |
| Answer correctness  | 0.51  | 50.00% |
| Plan quality  | 0.28  | 0.00% |