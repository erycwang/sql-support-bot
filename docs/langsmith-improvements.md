# LangSmith Improvements & Feedback

**Date:** January 30, 2026
**Context:** Setting up LLM-as-judge evaluators for multi-agent SQL support bot

---

## 1. Evaluation Latency

**Issue:** Uncertainty about whether evaluators are working due to long wait times.

**What happened:**
- Set up evaluators in LangSmith UI
- Traces are flowing through correctly
- Evaluations only appeared on traces from 18+ minutes ago
- New traces not being evaluated, unclear if this is:
  - Processing delay
  - Configuration issue
  - Evaluator not triggering on new traces

**Impact:**
- Cannot validate evaluator setup quickly
- Hard to iterate on evaluator prompts when feedback loop is slow
- Unclear if lack of results means "still processing" vs "broken configuration"

**Desired improvements:**
- Real-time status indicator showing evaluator queue/progress
- Estimated processing time for evaluations
- Clear visual feedback when evaluator is actively running
- Ability to manually trigger evaluation on specific traces for testing

---

## 2. Trace Metadata Instrumentation & Cleanliness

**Issue:** Automatic tracing doesn't provide the most detailed or clean information.

**What's missing:**
- Auto-traced tool calls don't show enough context
- Intermediate steps are captured but not in an easily consumable format for evaluators
- Hard to access specific pieces of data (e.g., routing decisions, tool parameters)
- Generic span names like "ChatOpenAI" aren't descriptive of what the agent is doing

**Examples of needed detail:**
- Which agent made the routing decision
- What the Router tool call arguments were
- SQL query results formatted for evaluator consumption
- Agent-specific metadata (music agent vs customer agent)
- Session/conversation context

**Current workaround:**
- Manually parsing `{intermediate_steps}` in evaluator prompts
- Adding custom tags/metadata in code
- Using run names to carry context

**Desired improvements:**
- Richer auto-instrumentation for LangGraph agents
- Better trace hierarchy showing agent routing paths
- Structured metadata extraction for common patterns (tool calls, agent transitions)
- Pre-formatted views of tool inputs/outputs for evaluators
- Ability to customize what gets captured without manual instrumentation

---

## 3. Navigation & Primitives (Prompt Versioning, Annotation Queue, etc.)

**Issue:** Hard to understand how all the LangSmith pieces fit together.

**Confusion points:**
- Relationship between:
  - Projects
  - Datasets
  - Evaluators
  - Annotation queues
  - Prompt versioning/hub
  - Run rules
  - Experiments

**Specific navigation challenges:**
- Where to configure evaluators vs where they run
- How prompt versioning connects to evaluator prompts
- When to use datasets vs just running evals on production traces
- How annotation queue feeds back into evaluators
- Finding where evaluation results are stored after they run

**Mental model gaps:**
- Is the workflow: Traces → Rules → Evaluators → Annotation Queue?
- How do I iterate on evaluator prompts and version them?
- Where do I see aggregate metrics across evaluations?

**Desired improvements:**
- Clearer information architecture/site map
- Workflow diagrams showing how primitives connect
- Guided setup flow for common patterns (e.g., "Set up LLM-as-judge")
- Breadcrumb navigation showing where you are in the hierarchy
- Better onboarding documentation with concrete examples

---

## 4. System Prompt Configuration

**Issue:** Wasn't clear that the system prompt needed to be edited in the LLM eval setup.

**What happened:**
- Created evaluator rule in UI
- Selected "LLM as judge" evaluator type
- Initially unclear that the default prompt template needed customization
- Not obvious where/how to edit the evaluator's prompt
- Missing guidance on what makes a good evaluator prompt

**What would have helped:**
- Clearer indication that prompt is editable/customizable
- Template library with common evaluator prompt patterns
- Inline examples showing how to reference trace variables
- Validation/preview of prompt before running
- Better documentation on prompt engineering for evaluators

**Specific gaps:**
- How to structure binary vs. graded evaluators
- How to add few-shot examples
- Best practices for chain-of-thought reasoning in judge prompts
- Variable interpolation syntax (`{input}`, `{output}`, `{intermediate_steps}`)

**Desired improvements:**
- Prompt editor with syntax highlighting
- Variable autocomplete showing available trace fields
- Preview/dry-run showing how prompt renders with real trace data
- Prompt templates for common eval types (routing, hallucination, helpfulness)
- Integrated best practices guide in the UI

---

## Summary: Key Pain Points

1. **Feedback loop speed** - Can't tell if evaluators are working
2. **Data access** - Hard to get the right trace data into evaluator prompts
3. **Conceptual model** - Pieces of LangSmith don't fit together clearly
4. **Configuration clarity** - Non-obvious where/how to customize evaluator behavior

---

## Potential Workarounds (For Now)

### Evaluation Latency
- Manually trigger evaluation on a small test set first
- Use offline evaluation on a dataset before setting up online rules
- Check LangSmith status page for processing delays

### Trace Metadata
- Add custom tags in code: `run_tree.metadata["agent_type"] = "music"`
- Use descriptive run names: `f"music_agent_{tool_name}"`
- Format tool outputs as structured JSON for easier parsing

### Navigation
- Bookmark key pages (Project dashboard, Rules config, Annotation queue)
- Create a personal workflow doc mapping out the process
- Use search to find evaluation results

### System Prompt
- Reference LangSmith cookbook examples for evaluator prompts
- Test prompts in Playground before deploying as rules
- Version control evaluator prompts in codebase as backup

---

## Next Steps

- [ ] Investigate why evaluations aren't running on new traces
- [ ] Review evaluator prompt configuration
- [ ] Add custom metadata to traces for better evaluator context
- [ ] Document our evaluator setup workflow for future reference
- [ ] Consider filing feedback with LangSmith team
