# Azure AI Engineer — AI-103 hands-on labs

![Azure](https://img.shields.io/badge/Microsoft_Azure-AI_Foundry-0078D4?logo=microsoftazure&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Exam](https://img.shields.io/badge/Exam-AI--103-5C2D91)
![Auth](https://img.shields.io/badge/Auth-Microsoft_Entra_ID-0A7E3E)
![Status](https://img.shields.io/badge/Training-completed-success)

Hands-on work done while preparing the Microsoft **AI-103 — Azure AI Apps and Agents Developer Associate** exam:
every lab of the official learning paths, completed and run on a real Azure subscription, with my notes,
the outputs I obtained, and the problems I hit along the way (and how I fixed them).

> These labs were built on top of the Microsoft Learn exercises (links below). The code here is my completed
> version, sometimes adapted to my environment (Linux VM, Entra ID instead of keys, current SDK versions).

---

## Contents

- [What this repository shows](#what-this-repository-shows)
- [Portfolio projects built from these labs](#portfolio-projects-built-from-these-labs)
- [Repository layout](#repository-layout)
- [Labs by learning path](#labs-by-learning-path)
- [Azure services covered](#azure-services-covered)
- [Running a lab](#running-a-lab)
- [Security practices](#security-practices)
- [Lessons learned](#lessons-learned)
- [Sources](#sources)

---

## What this repository shows

| Area | What I practiced |
|---|---|
| **Plan & manage** | Foundry resources and projects, model catalog and evaluation, guardrails / content filters, Responsible AI |
| **Generative AI apps** | Responses API vs Chat Completions, tools / function calling, performance optimization |
| **Agents** | Foundry Agent Service, custom tools, MCP tools, Web/Foundry IQ grounding, workflows, Microsoft Agent Framework, multi-agent and A2A |
| **Text & speech** | Azure Language, Speech (STT/TTS/SSML), Voice Live real-time agents, Translator and speech translation, MCP agents |
| **Vision & extraction** | Multimodal chat, image generation, video generation (Sora 2), Content Understanding, Document Intelligence (prebuilt + custom), knowledge mining with Azure AI Search |

All labs run with **Microsoft Entra ID** (`DefaultAzureCredential`) wherever the service supports it;
keys are only used where a lab explicitly teaches key authentication, and they are read from the CLI at runtime.

---

## Portfolio projects built from these labs

Each project lives in its own repository, with tests, a README and a demo.

| Project | Description | Azure services |
|---|---|---|
| [**Multi-Agent Customer Support**](https://github.com/samir-aitabbou/Multi-Agent-Customer-Support-on-Azure-AI-Foundry) | ContosoPay support workflow: triage and resolution agents, tools, evaluation, CI | Foundry Agent Service, workflows, App Service, evaluation |
| [**Realtime Voice Agent**](https://github.com/samir-aitabbou/realtime-voice-agent-azure) | Speech-to-speech assistant: browser audio → FastAPI bridge → Voice Live → Foundry agent, with barge-in and live event timeline | Voice Live, Foundry Agent Service, Entra ID |
| [**Multilingual Messenger**](https://github.com/samir-aitabbou/multilingual-messenger-azure) | Chat rooms where everyone writes or speaks in their own language; text and voice messages translated live | Translator, Speech translation, Neural TTS |
| [**Claims Vision**](https://github.com/samir-aitabbou/claims-vision-azure) | Motor-insurance claim pre-assessment: declaration, invoice and damage photos analyzed, cross-checked and indexed | Document Intelligence, Content Understanding, Azure OpenAI vision, AI Search |

---

## Repository layout

```
.
├── 01-plan-manage/          Plan and manage an Azure AI solution
├── 02-genai-agents/         Generative AI apps and agents
│   └── agents/              Foundry Agent Service, MCP, workflows, Agent Framework, A2A
├── 03-text-speech/          Natural language: text analysis, speech, voice live, translation
├── 04-vision/               Visual data: vision chat, image/video generation, CU, DI, AI Search
│   └── NOTES.md             My study notes for the whole path (exam traps included)
├── 05-info-extraction/      Foundry IQ knowledge retrieval
└── tools/                   .env.example generator and pre-commit secret scan
```

Each lab folder contains the completed code (`exercise/`), a `.env.example` describing the settings it needs,
and the outputs produced during my run (generated images, audio, JSON results, transcripts...).

---

## Labs by learning path

The AI-103 course (AI-103T00) is made of four learning paths; folders follow the exam domains.

| Exam domain | Weight | Folder |
|---|---|---|
| Plan and manage an Azure AI solution | 25–30 % | [`01-plan-manage`](01-plan-manage) |
| Implement generative AI and agentic solutions | 30–35 % | [`02-genai-agents`](02-genai-agents) |
| Implement text analysis and speech solutions | 10–15 % | [`03-text-speech`](03-text-speech) |
| Implement computer vision solutions | 10–15 % | [`04-vision`](04-vision) |
| Implement information extraction solutions | 10–15 % | [`05-info-extraction`](05-info-extraction), [`04-vision`](04-vision) |

### Path 1 · Develop generative AI apps in Azure

| Module | Lab folder |
|---|---|
| Explore, compare and evaluate models in the Foundry catalog | [01-plan-manage/01-catalog-evaluation](01-plan-manage/01-catalog-evaluation) |
| Foundry resources, projects and endpoints | [01-plan-manage/03-foundry-resources](01-plan-manage/03-foundry-resources) |
| Develop a generative AI chat app (Responses API vs Chat Completions) | [02-genai-agents/01-chat-app](02-genai-agents/01-chat-app) · [02-responses-api](02-genai-agents/02-responses-api) · [03-chatcompletions-api](02-genai-agents/03-chatcompletions-api) · [04-exercise-chat-app](02-genai-agents/04-exercise-chat-app) |
| Develop generative AI apps that use tools | [02-genai-agents/05-tools](02-genai-agents/05-tools) · [06-exercise-tools](02-genai-agents/06-exercise-tools) |
| Optimize model performance | [02-genai-agents/07-optimize-performance](02-genai-agents/07-optimize-performance) |
| Implement responsible generative AI (content filters, guardrails) | [01-plan-manage/04-responsible-ai](01-plan-manage/04-responsible-ai) · [02-guardrails](01-plan-manage/02-guardrails) |

### Path 2 · Develop AI agents on Azure

| Module | Lab folder |
|---|---|
| Build agents with Microsoft Foundry and VS Code | [agents/01-first-agent](02-genai-agents/agents/01-first-agent) |
| Custom tools (function calling) | [agents/02-custom-tools](02-genai-agents/agents/02-custom-tools) |
| MCP tools | [agents/03-mcp-tools](02-genai-agents/agents/03-mcp-tools) |
| Foundry IQ — knowledge retrieval with Azure AI Search | [05-info-extraction/01-foundry-iq](05-info-extraction/01-foundry-iq) |
| Web IQ grounding | [agents/05-web-iq](02-genai-agents/agents/05-web-iq) — notes only (exercise needs a paid subscription) |
| Microsoft 365 / Teams agents | [agents/06-m365](02-genai-agents/agents/06-m365) — notes only (exercise needs an M365 work tenant) |
| Workflows | [agents/07-workflows](02-genai-agents/agents/07-workflows) |
| Microsoft Agent Framework | [agents/08-agent-framework](02-genai-agents/agents/08-agent-framework) |
| Multi-agent orchestration | [agents/09-multi-agents](02-genai-agents/agents/09-multi-agents) |
| Agent-to-agent (A2A) | [agents/10-a2a](02-genai-agents/agents/10-a2a) |

### Path 3 · Develop natural language solutions in Azure — [`03-text-speech`](03-text-speech)

| Module | Lab folder |
|---|---|
| Analyze text with Azure Language (language, sentiment, key phrases, entities, PII) | [01-analyze-text](03-text-speech/01-analyze-text) |
| Agent using Azure Language through MCP | [02-language-mcp-agent](03-text-speech/02-language-mcp-agent) |
| Speech with generative models (speech generation, transcription) | [03-speech-genai](03-text-speech/03-speech-genai) |
| Azure Speech SDK: STT, TTS, SSML | [04-azure-speech](03-text-speech/04-azure-speech) |
| Agent using the Speech MCP server (audio in Blob Storage via SAS) | [05-speech-mcp-agent](03-text-speech/05-speech-mcp-agent) |
| Real-time speech-to-speech with Voice Live (semantic VAD, barge-in) | [06-voice-live](03-text-speech/06-voice-live) |
| Translator (text, transliteration) and speech translation | [07-translate](03-text-speech/07-translate) |

### Path 4 · Extract insights from visual data on Azure — [`04-vision`](04-vision) · [study notes](04-vision/NOTES.md)

| Module | Lab folder | Result |
|---|---|---|
| Multimodal prompts (URL and Base64 images), Responses API | [01-vision-chat](04-vision/01-vision-chat) | Image Q&A with gpt-4.1-mini |
| Image generation with gpt-image-1-mini | [02-image-gen](04-vision/02-image-gen) | Generated images in `exercise/images` |
| Video generation with Sora 2: async create → poll → download, reference image, remix | [03-video-gen](04-vision/03-video-gen) | Code completed; Sora 2 was retired from Azure in late 2026, so it can no longer run |
| Analyze images with Content Understanding (Studio + Python SDK) | [04-cu-images](04-vision/04-cu-images) | Description + tags analyzer on 3 images |
| Multimodal analyzers: invoice, slide, voicemail audio, meeting video (Studio) | [05-cu-multimodal](04-vision/05-cu-multimodal) | Four custom analyzers |
| Content Understanding client app: analyzer created from a JSON schema, `begin_analyze_binary` | [06-cu-client](04-vision/06-cu-client) | Business-card fields with confidence and grounding |
| Document Intelligence: Read + language detection, `prebuilt-invoice`, custom **template** model | [07-doc-intelligence](04-vision/07-doc-intelligence) | 15 fields from a custom form, most at 0.99 confidence |
| Knowledge mining with Azure AI Search: data source → skillset → index → indexer | [08-knowledge-mining](04-vision/08-knowledge-mining) | Travel brochures searchable by place, person and key phrase |

---

## Azure services covered

| Service | Used for |
|---|---|
| **Microsoft Foundry** (resource, projects, model deployments) | Hosting models, agents and tools behind one endpoint |
| **Azure OpenAI models** | gpt-4.1-mini (chat, vision), gpt-image-1-mini, Sora 2, embeddings, gpt-4o-mini-transcribe |
| **Foundry Agent Service** | Agents, tools, MCP, workflows, multi-agent, A2A |
| **Azure Language** | Text analytics, PII, entities, MCP agent |
| **Azure Speech / Voice Live** | STT, TTS, SSML, real-time voice agents |
| **Azure Translator** | Text translation, transliteration, speech translation |
| **Content Understanding** | Custom analyzers (extract / classify / generate fields) for documents, images, audio, video |
| **Document Intelligence** | Read, Layout, prebuilt invoice, custom template models |
| **Azure AI Search** | Indexers, AI enrichment skillsets, full-text search, filters and facets |
| **Azure Storage** | Blob containers for training data, documents and audio |
| **Microsoft Entra ID / RBAC** | Keyless auth (`DefaultAzureCredential`), data-plane roles, MFA claims challenges |

---

## Running a lab

```bash
# 1. Sign in (device code works well on a remote VM)
az login --use-device-code

# 2. Create a virtual environment and install the lab requirements
python -m venv .venv && source .venv/bin/activate
pip install -r <lab-folder>/requirements.txt

# 3. Configure: copy the example settings and fill in your own endpoints/deployments
cp <lab-folder>/.env.example <lab-folder>/.env

# 4. Run
python <lab-folder>/<script>.py
```

You need your own Azure subscription and Foundry resource; model and region availability changes over time.

---

## Security practices

- **No secrets in this repository**: every `.env` is git-ignored and replaced by a `.env.example`; a secret scan runs before each commit.
- **Entra ID first**: `DefaultAzureCredential` and bearer token providers instead of API keys.
- When a key is required, it is read with the Azure CLI at runtime (`az ... keys list`) and written to a `chmod 600` file, never printed.
- Storage containers are **private**; access goes through short-lived SAS tokens or RBAC, never public blobs.
- Least-privilege data-plane roles (e.g. *Cognitive Services User*, *Foundry User*) rather than broad keys.

---

## Lessons learned

A few things the labs do not tell you, found by running them for real:

- **Owner ≠ data access.** Control-plane roles (Owner/Contributor) do not allow calling a service with an Entra token; a data-plane role is required.
- **Models retire.** Sora 2 (`2025-12-08`) can no longer be deployed (`ServiceModelDeprecated`); gpt-4.1 was replaced by gpt-4.1-mini in Content Understanding's default model mappings.
- **Content Understanding defaults** map *model names* to *deployment names* (`GET /contentunderstanding/defaults`); analyzer definitions reference the model names.
- **Confidence ≠ accuracy.** A CU business-card analyzer returned correct values with 0.48–0.90 confidence, while a DI custom template model reached 0.99 on fixed-layout forms.
- **Index attributes are fixed.** Making an existing AI Search field `sortable` or `facetable` requires rebuilding the index.
- **Studios differ.** Document Intelligence Studio lists single-service (`FormRecognizer`) resources, not multi-service Foundry resources; custom models live in the classic studio.
- **MFA claims challenges** on write operations are solved with `az login --claims-challenge ... --use-device-code`.

---

## Sources

The exercises are based on the official Microsoft Learn labs:

- [microsoftlearning/mslearn-ai-language](https://github.com/MicrosoftLearning/mslearn-ai-language)
- [microsoftlearning/mslearn-ai-vision](https://github.com/MicrosoftLearning/mslearn-ai-vision)
- [microsoftlearning/mslearn-ai-information-extraction](https://github.com/MicrosoftLearning/mslearn-ai-information-extraction)
- [AI-103 course: Develop AI apps and agents on Azure](https://learn.microsoft.com/training/courses/ai-103t00/)

---

**Samir AIT-ABBOU** — Data Scientist & AI Engineer · [GitHub](https://github.com/samir-aitabbou)
