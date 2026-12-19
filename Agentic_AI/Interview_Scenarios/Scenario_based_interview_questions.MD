## How to build RAG ingestion pipeline for Scanned PDF's which contain Images.
In scanned PDFs, both text and tables are stored as images rather than machine-readable content. Therefore, we use PaddleOCR with its document layout and table recognition capabilities.

Load: Pass the scanned document directly to PaddleOCR.
Detect and extract: Use PP-Structure to identify and extract text and tables while preserving their structure.
Convert: Convert the extracted content into Markdown or JSON.
Chunking: Create meaningful chunks while preserving table headers, rows and columns, and attach metadata.
Embed and store: Generate embeddings and store them in Qdrant for RAG retrieval.

## Handle PDF's with text and tables.
For native PDFs, we directly extract machine-readable content using Docling. For scanned documents, we use PaddleOCR to recognize text and reconstruct tables from images.

Load: Load the PDF using Docling's DocumentConverter.
Detect and extract: Identify and extract text and tables while preserving document layout, rows, columns and headers.
Convert: Convert the extracted content into structured Markdown or JSON.
Chunking: Create meaningful text chunks and table-aware chunks while preserving relationships and attaching metadata.
Embed and store: Generate embeddings and store them in Qdrant for RAG retrieval.

## PDF ingestion with architecture diagrams and images
1. Load: Load the PDF using Docling.
2. Detect and extract: Identify and extract architecture diagrams and images from the PDF.
3. Image understanding: Pass the extracted images to a Vision Language Model (VLM), such as GPT or Claude, to understand components, connections, data flow and relationships.
4. Convert and chunk: Convert the generated image descriptions into meaningful text chunks and attach metadata such as page number and image reference.
5. Embed and store: Generate text embeddings and store them in Qdrant, retaining references to the original images.

## Database ingestion pipeline for RAG
Unlike PDF ingestion, database ingestion requires understanding the table size, schema and relationships between tables before extracting and chunking data.

We first discover the database schema, table sizes, primary keys and foreign key relationships. Based on table size, we extract data using batch or incremental processing. Instead of traditional text chunking, we use relationship-aware chunking to group related records into meaningful business entities. Finally, we generate embeddings and store them in Qdrant with source and relationship metadata. For analytical and real-time queries, we use SQL-based retrieval.

1. Ingestion process
1. Connect: Establish a database connection using SQLAlchemy.
2. Schema discovery: Extract table names, columns, primary keys, foreign keys, indexes and estimated row counts.
3. Relationship identification: Identify one-to-one, one-to-many and many-to-many relationships between tables.
4. Data extraction: Extract data in batches based on table size, using appropriate joins to preserve business context.
5. Chunking: Convert related records into meaningful text or JSON chunks without losing relationships.
6. Embed and store: Generate embeddings and store them in Qdrant along with table names, primary keys and relationship metadata.


## Other Questions
How do you handle sudden spikes in concurrent agent requests?
How do you prevent hallucinations during incident investigations?
How do you evaluate RAG retrieval and agent responses?
How do you handle tool failures and partial workflow failures?
How do you maintain tenant isolation across teams?
How do you handle context window limitations?
How do you optimize LLM inference costs?
How do you update the knowledge base without downtime?
How do you prevent agents from executing unauthorized operations?
Why did you choose multi-agent architecture over a single agent?

## Different Types of input gaurdrails ?
| Guardrail Type | Purpose | Example |
|---|---|---|
| Input Guardrails | Validate incoming user requests | Detect prompt injection |
| Output Guardrails | Validate generated responses | Prevent sensitive data leakage |
| PII Guardrails | Protect personal information | Mask email, phone and Aadhaar numbers |
| Topic Guardrails | Restrict unsupported topics | Allow only Kubernetes-related queries |
| Grounding Guardrails | Prevent unsupported answers | Validate responses against RAG documents |
| Content Safety Guardrails | Detect harmful or inappropriate content | Toxicity detection |
| Tool Guardrails | Control agent tool execution | Prevent unauthorized pod deletion |
| Authorization Guardrails | Enforce user permissions | Restrict production cluster access |
| Memory Guardrails | Protect agent memory | Prevent memory poisoning |

## What action should KubePilot AI take?
| Detected Risk | Application Action |
|---|---|
| Prompt injection | Block |
| Jailbreak | Block |
| Harmful content | Block |
| Email address | Mask if unnecessary |
| Phone number | Mask if unnecessary |
| Password or API token | Block or redact |
| Off-topic question | Reject with an appropriate message |
| No detected risk | Continue agent execution |

## IBM Components
| Component | Purpose | Required for Guardrail Integration? |
|---|---|---|
| IBM watsonx.ai | Access, train, deploy and invoke AI models | Yes, for managed model access |
| IBM watsonx.data | Data management and analytics | No |
| IBM watsonx.governance | AI governance, evaluation and monitoring | Not necessarily |

## Gen Vs Agentic AI
Generative AI focuses on generating new content based on user input and learned knowledge. Agentic AI extends these capabilities by introducing goal-oriented reasoning, planning, tool execution, memory and autonomous decision-making.

## Generator
A generator is a special type of iterator that produces values lazily using the yield keyword.

Unlike return, yield pauses function execution and preserves its local state so that execution can resume later.

## RAG VS Agentic RAG
Traditional RAG follows a predefined pipeline where we convert the user question into an embedding, retrieve relevant chunks from a vector database, rerank them and pass the context to the LLM for answer generation.

The limitation is that the basic pipeline cannot dynamically decide whether the retrieved information is sufficient or whether additional retrieval is required.

Agentic RAG addresses this limitation by introducing an agent with reasoning, planning, tool selection and iterative retrieval capabilities.

## # Prompt Technics
In Agentic AI, prompting also guides decision-making, planning, tool selection, task execution, and multi-agent collaboration.

In Agentic AI, the major prompting techniques are Zero-Shot, Few-Shot, Chain-of-Thought, ReAct, Plan-and-Execute, Reflection, Role-Based, RAG and Structured Output Prompting.

1. Zero Shot
Zero-shot prompting means instructing the LLM to perform a task without providing any examples.

2. Few-Shot
Few-shot prompting means providing a few input-output examples to help the LLM understand the expected behavior and response pattern.

3. Chain-of-Thought
Chain-of-Thought prompting encourages the model to break down complex problems into intermediate reasoning steps before producing a final answer.

4. ReAct 
It combines reasoning with external tool execution. The agent decides which action to perform, observes the result and uses that observation to determine the next action.

5. Role-Based Prompting
Role-based prompting assigns a specific identity, responsibility, domain expertise and behavioral constraints to the LLM.
This is especially useful in multi-agent architectures.

6. RAG Prompting
RAG prompting, also called context-augmented or grounding prompting, provides externally retrieved information to the LLM along with the user question.

7. Structured Output Prompting
Structured output prompting instructs the LLM to return information in a predefined format or schema.
It is particularly important when the output is consumed by another agent, API or application.