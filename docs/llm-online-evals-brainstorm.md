# LLM Online Evals - Brainstorming Summary

**Date:** January 27, 2026
**Status:** Brainstorming complete, implementation deferred

## Context

Multi-agent customer support chatbot with three-tier architecture:
- **General Agent (Router)** → routes to specialized agents
- **Music Agent** → handles song/album/artist queries
- **Customer Agent** → handles account information

Already using LangSmith for tracing.

## Decisions Made

| Decision | Choice |
|----------|--------|
| **Primary Goal** | Comprehensive (catch regressions, monitor quality, improve routing) |
| **Eval Methods** | LLM-as-judge + User feedback |
| **Sampling** | Every request (100%) |
| **Judge Criteria** | 3 separate evals (routing, helpfulness, groundedness) |
| **Feedback UI** | Harmony (Next.js) frontend only |
| **Feedback Type** | Thumbs up/down (no text comments) |
| **Alerting** | LangSmith logging only (no active alerts for now) |
| **Eval Location** | LangSmith Rule Automations |
| **Judge Model** | GPT-4o |

## Proposed Eval Structure

### 1. Routing Correctness Eval
- **Runs on:** Router/general agent traces
- **Question:** Was the query sent to the appropriate specialized agent?
- **Scale:** Binary (Pass/Fail)
- **Criteria:**
  - Pass = Query routed to the correct specialized agent
  - Fail = Query routed to the wrong agent

### 2. Response Helpfulness Eval
- **Runs on:** Final agent responses
- **Question:** Did the response actually help the user accomplish their goal?
- **Scale:** Binary (Pass/Fail)
- **Criteria:**
  - Pass = Response addressed the user's question/need
  - Fail = Response did not help or was off-topic

### 3. Response Groundedness Eval
- **Runs on:** Tool-using agent responses
- **Question:** Is the response faithful to the retrieved data (no hallucination)?
- **Scale:** Binary (Pass/Fail)
- **Criteria:**
  - Pass = Response is fully supported by retrieved data
  - Fail = Response contains unsupported or fabricated information

### 4. User Feedback Collection
- **Location:** Harmony (Next.js) frontend
- **Type:** Thumbs up/down buttons on each message
- **Purpose:** Human labels to validate/calibrate LLM judges

## Implementation Scope (When Ready)

### LangSmith Dashboard
- Create 3 Rule Automations with custom evaluator prompts
- Configure to run on all traces from project

## Key Design Considerations

### Scoring Scale
Binary scales (pass/fail) provide clearer signals and are easier for LLM judges to apply consistently.

### Chain-of-Thought
The judge should explain reasoning before scoring - this improves accuracy and gives debugging insight.

### Few-Shot Examples
Including 2-3 labeled examples in the prompt significantly improves judge consistency.

### Potential Biases to Watch
- **Self-enhancement bias:** GPT-4o judging GPT-4o outputs may be biased
- **Verbosity bias:** Judges may favor longer responses
- **Position bias:** Judges may favor outputs based on position in prompt

## Research Sources
- [LangSmith Evaluation Docs](https://docs.langchain.com/langsmith/evaluation)
- [LLM-as-Judge Best Practices](https://www.confident-ai.com/blog/why-llm-as-a-judge-is-the-best-llm-evaluation-method)
- [Hamel Husain's LLM Judge Guide](https://hamel.dev/blog/posts/llm-judge/)
- [Multi-Agent Evaluation Guide](https://orq.ai/blog/multi-agent-llm-eval-system)
- [LangSmith Online Evaluators Blog](https://www.blog.langchain.com/insights-agent-multiturn-evals-langsmith/)
- [Datadog LLM Evaluation Framework](https://www.datadoghq.com/blog/llm-evaluation-framework-best-practices/)
- [Evidently AI LLM-as-Judge Guide](https://www.evidentlyai.com/llm-guide/llm-as-a-judge)
