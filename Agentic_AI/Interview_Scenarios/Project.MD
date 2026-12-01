======================================================================================================
## Tell me about Kube Pilet AI Project.

I am working on a Kubernetes Agentic AI platform called **KubePilot AI**.

At IBM, multiple application teams deploy their production workloads on a shared Kubernetes platform. Platform Engineering and Site Reliability teams monitor these workloads continuously. When an application fails, engineers inspect Kubernetes resources, logs, and events, then refer to runbooks and application documents to identify the root cause. This process is slow, requires Kubernetes expertise, and depends heavily on experienced engineers.

To improve this process, I designed an Agentic AI platform that accepts requests from chat or Slack and combines LLM reasoning, Kubernetes tools, RAG, LangChain, LangGraph, and MCP.

## Request Flow

### 1. Request intake

The user submits a request such as:

```text
Why is the fast-api-demo Deployment failing in the dev namespace?
```

The request enters the FastAPI application. A correlation ID traces the request across the Supervisor, agents, RAG service, MCP server, and Kubernetes cluster.

### 2. Security guardrails

Application-level guardrails run before the LLM. They check for empty or oversized requests, secret access, destructive commands, shell injection, unsupported operations, and unsafe cluster-wide changes. Unsafe requests are blocked before any agent, RAG service, or Kubernetes tool is called.

### 3. Conversation context

For follow-up questions, the application loads chat history from PostgreSQL. It redacts sensitive values, limits messages, trims large content, and summarizes older messages when necessary. The original history remains stored in PostgreSQL.

### 4. Supervisor intent classification

The Supervisor Agent classifies the intent, namespace, resource, action, RAG requirement, HITL requirement, clarification requirement, and confidence.

Example:

```text
Intent: diagnosis
Namespace: dev
Resource: Deployment/fast-api-demo
Needs RAG: true
Needs HITL: false
```

The Supervisor coordinates the workflow but does not directly modify Kubernetes resources.

### 5. Agent selection

```text
Normal read request → Insight Agent
Diagnosis or remediation → Troubleshooting Agent
```

## Insight Agent

The Insight Agent handles read-only questions such as listing pods, showing Deployments, or retrieving logs. It dynamically discovers tools from `/mcp/kubernetes/read` and uses Developer Kubernetes permissions. It cannot modify the cluster.

## Troubleshooting Agent

The Troubleshooting Agent investigates failures by inspecting Deployments, related pods, status, events, and logs. It compares live evidence with RAG guidance, identifies the likely root cause, and proposes remediation. Write tools are available only when the user requests a change and human approval is granted.

## RAG Retrieval

When documented knowledge is needed, the selected agent sends the question to the independent RAG service. The service creates an embedding, searches Qdrant, applies filters, retrieves and reranks relevant chunks, fits them within the token budget, and returns them to the agent.

For ImagePullBackOff, RAG may return:

```text
The image tag does not exist.
Check the Deployment image.
Update the Deployment to an available image.
Verify the rollout.
```

RAG provides documented knowledge; it does not inspect or modify the live cluster.

## MCP Tool Discovery and Execution

Agents discover typed tool names, descriptions, and schemas from:

```text
/mcp/kubernetes/read
/mcp/kubernetes/write
```

MCP exposes controlled Kubernetes SDK operations instead of unrestricted shell commands. It validates inputs, normalizes Kubernetes errors, and records audit information.

Typical tools include:

```text
diagnose_deployment
get_pod_logs
get_pod_events
list_pods
```

## Context Construction and Reasoning

The selected agent constructs the model context from:

```text
System instructions
+ User question
+ Sanitized conversation history
+ Live Kubernetes evidence
+ Relevant RAG chunks
+ Tool results
```

The LLM then produces the observed evidence, likely cause, remediation, and verification steps.

## Human-in-the-Loop Approval

For a cluster change, the system prepares an approval request containing the namespace, resource, container, current value, and proposed value. LangGraph pauses the workflow and the UI shows Approve and Deny actions.

Example:

```text
Namespace: dev
Deployment: fast-api-demo
Container: fast-api
Current image: anandreddy571/fast-api-app:does-not-exist
New image: anandreddy571/fast-api-app:v1.0.0
```

## Controlled Remediation and Verification

After approval, the Troubleshooting Agent calls a validated write MCP tool using the admin kubeconfig. The LLM never executes `kubectl` directly. Read-only tools then verify rollout status, available replicas, pod readiness, events, restart count, and container state.

The final response explains what was observed, the root cause, the approved change, the rollout result, and any remaining issue.

## Persistence and Auditability

The system stores chat history, LangGraph checkpoints, tool calls, RAG retrieval information, approval decisions, correlation IDs, and errors. This supports troubleshooting, auditing, evaluation, and recovery after service restarts.

## Important Routing Rule

The request below should go to the Troubleshooting Agent because it includes diagnosis and remediation:

```text
Check the application status and provide remediation if there is an issue.
```

Read-only status requests go to the Insight Agent. Diagnosis and remediation requests go to the Troubleshooting Agent.

## Interview Summary

The main design principle is separation of responsibilities. The Supervisor coordinates the workflow, the Insight Agent handles safe read-only operations, the Troubleshooting Agent diagnoses and proposes remediation, RAG provides documented knowledge, MCP provides controlled Kubernetes tools, and LangGraph manages state and HITL approval. The LLM reasons over evidence, but it never receives unrestricted cluster access or directly executes shell commands.


===============================================================================================
## Build Agents and LangGraph State graph with conditional edges.

```py
# ==================================================
# STEP 1: IMPORT LIBRARIES AND INITIALIZE LLM
# ==================================================

from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini")


# ==================================================
# STEP 2: DEFINE SHARED STATE
# ==================================================

class AgentState(TypedDict, total=False):
    user_query: str
    requirements: str
    code: str
    monitoring_report: str
    approved: bool


# ==================================================
# STEP 3: DEFINE AGENTS
# ==================================================

# Agent 1: Requirement Gathering Agent
def requirement_gathering(state: AgentState):
    response = llm.invoke(
        f"Gather requirements for: {state['user_query']}"
    )
    return {"requirements": response.content}


# Agent 2: Coding Agent
def coding(state: AgentState):
    response = llm.invoke(
        f"Generate Python code for: {state['requirements']}"
    )
    return {"code": response.content}


# Agent 3: Monitoring Agent
def monitoring(state: AgentState):
    response = llm.invoke(
        f"Review this code for bugs: {state['code']}"
    )
    return {"monitoring_report": response.content}


# ==================================================
# STEP 4: IMPLEMENT HUMAN-IN-THE-LOOP (HITL)
# ==================================================

def human_approval(state: AgentState):
    print(state["requirements"])

    approval = input("Do you approve? (yes/no): ")

    return {"approved": approval.lower().strip() == "yes"}


# ==================================================
# STEP 5: DEFINE CONDITIONAL ROUTING
# ==================================================

def approval_router(state: AgentState):
    if state["approved"]:
        return "coding"
    return END


# ==================================================
# STEP 6: BUILD AND COMPILE THE WORKFLOW
# ==================================================

# 6.1 Initialize StateGraph
builder = StateGraph(AgentState)


# 6.2 Register Nodes
builder.add_node("requirement_gathering", requirement_gathering)
builder.add_node("human_approval", human_approval)
builder.add_node("coding", coding)
builder.add_node("monitoring", monitoring)


# 6.3 Define Edges
builder.add_edge(START, "requirement_gathering")
builder.add_edge("requirement_gathering", "human_approval")


# 6.4 Define Conditional Edges
builder.add_conditional_edges(
    "human_approval",
    approval_router
)

builder.add_edge("coding", "monitoring")
builder.add_edge("monitoring", END)


# 6.5 Compile the Graph
graph = builder.compile()


# ==================================================
# STEP 7: EXECUTE THE WORKFLOW
# ==================================================

result = graph.invoke({
    "user_query": "Create a Python calculator"
})


# ==================================================
# STEP 8: DISPLAY FINAL RESULTS
# ==================================================

if result["approved"]:
    print("Generated Code:", result["code"])
    print("Monitoring Report:", result["monitoring_report"])
else:
    print("Requirements rejected.")
```

=======================================================================================================
##  KubePilot AI - RAG Data Ingestion

```py
EMBEDDING_MODEL = "text-embedding-3-small"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

def ingest_documents(documents):

    for document in documents:

        # 1. Load document
        text = load_document(document)

        # 2. Clean and preprocess
        cleaned_text = preprocess(text)

        # 3. Token-aware, section-based chunking
        chunks = split_into_chunks(
            cleaned_text,
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )

        # 4. Generate embeddings
        for chunk in chunks:

            vector = generate_embedding(
                model=EMBEDDING_MODEL,
                text=chunk.text
            )

            # 5. Store vector and metadata in Qdrant
            qdrant.upsert(
                collection="kubernetes_runbooks",
                id=chunk.id,
                vector=vector,
                payload={
                    "text": chunk.text,
                    "source": document.source,
                    "document_type": document.type,
                    "k8s_version": document.k8s_version
                }
            )

    return "Ingestion completed"
```

##  KubePilot AI - RAG Data Retrival

```py
EMBEDDING_MODEL = "text-embedding-3-small"
RERANKER_MODEL = "BAAI/bge-reranker-v2-m3"
LLM_MODEL = "gpt-5.5"

TOP_K = 20
FINAL_TOP_K = 5
MAX_CONTEXT_TOKENS = 3000

def retrieve_documents(user_query, filters):

    # 1. Convert user query to embedding
    query_vector = generate_embedding(
        model=EMBEDDING_MODEL,
        text=user_query
    )

    # 2. Similarity search in Qdrant
    candidates = qdrant.search(
        collection="kubernetes_runbooks",
        vector=query_vector,
        top_k=TOP_K,
        metadata_filter=filters
    )

    # 3. Rerank retrieved documents
    reranked_chunks = rerank(
        model=RERANKER_MODEL,
        query=user_query,
        documents=candidates
    )

    # 4. Select top 5 chunks
    top_chunks = reranked_chunks[:FINAL_TOP_K]

    # 5. Build context within token budget
    context = build_context(
        chunks=top_chunks,
        max_tokens=MAX_CONTEXT_TOKENS
    )

    return {
        "context": context,
        "sources": extract_sources(top_chunks)
    }


def rag_pipeline(user_query, filters):

    # 6. Retrieve relevant documents
    rag_result = retrieve_documents(
        user_query=user_query,
        filters=filters
    )

    # 7. Construct prompt with retrieved context
    prompt = f"""
    You are a Kubernetes troubleshooting assistant.

    Use the retrieved Kubernetes runbooks and
    troubleshooting documentation to answer
    the user's question.

    Retrieved Context:
    {rag_result["context"]}

    User Question:
    {user_query}

    Instructions:
    1. Answer based on retrieved context.
    2. Identify possible root causes.
    3. Provide troubleshooting steps.
    4. Cite relevant runbook sources.
    5. If information is insufficient, say so.
    6. Do not execute remediation actions.
    """

    # 8. Call GPT-5.5 with retrieved context
    response = llm.invoke(
        model=LLM_MODEL,
        prompt=prompt
    )

    # 9. Return generated answer with sources
    return {
        "answer": response,
        "sources": rag_result["sources"]
    }


# 10. Example execution
result = rag_pipeline(
    user_query="Why is my Kubernetes pod getting OOMKilled?",
    filters={"document_type": "runbook"}
)

print(result["answer"])
print(result["sources"])
```
############################################################################################################