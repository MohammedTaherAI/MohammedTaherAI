# [Agent or workflow name]

## Task contract

Define the trigger, goal, required inputs, success condition and stopping rules.

## Agents and tools

| Role | Allowed tools | Read or write scope | Approval needed | Handoff |
| --- | --- | --- | --- | --- |
| [Role] | [Tools] | [Scope] | [Condition] | [Recipient] |

## Execution trace

Walk through one sanitized request from intake to verification. Include retrieval sources, tool results, state changes and the final response.

## Failure handling

Document permission checks, duplicate requests, timeouts, retry limits, partial completion, rollback and human escalation.

## Evaluation

Report task completion, unsupported answers, duplicate actions, cost and latency on a versioned scenario set. Include a failed run and the resulting fix.
