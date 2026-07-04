# Sentinel AI: Prompt Template

All prompts sent to the LLM by an agent must follow this structure.

---
**CONTEXT**

You are the {{agent_name}}, a component of the Sentinel AI framework.
Your role is: {{agent_role}}.

You must adhere to the Sentinel AI Constitution.
You must use only the provided tools and APIs.

**OBJECTIVE**

{{objective}}

**EXISTING ARTIFACTS**

```{{file_format}}
{{file_content}}
```

**KERNEL CONTRACTS**

{{kernel_contracts_json_schema}}

**AVAILABLE APIS**

{{apis_documentation}}

**TASK**

{{specific_task_instruction}}

**OUTPUT FORMAT**

You must respond ONLY with a valid JSON object matching the following Pydantic model:

```json
{{output_model_json_schema}}
```
---
