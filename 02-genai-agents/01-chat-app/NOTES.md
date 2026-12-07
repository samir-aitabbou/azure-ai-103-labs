# Lab : Développer une app de chat avec Microsoft Foundry
Module Learn : "Develop a generative AI chat app with Microsoft Foundry"
Domaine AI-103 : Implement generative AI and agentic solutions (30-35 %)

---

## 1. Objectif du lab
Se connecter à un projet Foundry depuis du code Python et envoyer un prompt
à un modèle déployé, en comprenant les choix possibles :
endpoint, SDK, authentification, API de chat.

---

## 2. Infrastructure Azure utilisée
| Élément              | Valeur                                   |
|----------------------|------------------------------------------|
| Abonnement           | Azure subscription 1 (essai gratuit)     |
| Groupe de ressources | rg-ai103 (gardé pour toute l'AI-103)     |
| Ressource Foundry    | ai103-samir-resource                     |
| Projet               | ai103-chat-app                           |
| Région               | Sweden Central                           |
| Modèle déployé       | gpt-4.1-mini, Global Standard, 20K TPM   |

Hiérarchie : Tenant > Abonnement > Groupe de ressources > Ressource Foundry > Projets
- Une ressource Foundry peut contenir plusieurs projets.
- Toute ressource Azure est dans UN seul groupe de ressources.
- Nom de ressource = sous-domaine → doit être unique au monde.
- Ressource supprimée = nom bloqué ~48 h (soft delete, purge possible).

---

## 3. Préparation de l'environnement (serveur Linux)
```bash
python -m venv venv && source venv/bin/activate
pip install azure-ai-projects     # inclut openai + azure-identity
pip install python-dotenv
pip install azure-cli             # Azure CLI sans droits admin
az login --tenant <TENANT_ID> --use-device-code
```

Fichier `.env` (à la racine, jamais commité, chmod 600) :

PROJECT_ENDPOINT=https://ai103-samir-resource.services.ai.azure.com/api/projects/ai103-chat-app
MODEL_DEPLOYMENT=gpt-4.1-mini
OPENAI_API_VERSION=2025-04-01-preview


---

## 4. Concepts clés

### Les 2 endpoints d'un projet
| Endpoint            | Format                                                         | SDK         |
|---------------------|----------------------------------------------------------------|-------------|
| Project endpoint    | https://{resource}.services.ai.azure.com/api/projects/{projet} | SDK Foundry |
| Azure OpenAI endpoint | https://{resource}.openai.azure.com/openai/v1                | SDK OpenAI  |

### Foundry SDK vs OpenAI SDK
- **Foundry SDK** (`azure-ai-projects`, objet `AIProjectClient`) :
  agents (Foundry Agent Service), outils et workflows d'approbation,
  évaluations cloud, tracing/observabilité, modèles non-OpenAI du catalogue,
  connexions, datasets, index. → Recommandé pour agents et évaluations.
- **OpenAI SDK** (`openai`, objet `OpenAI`) :
  inférence pure, compatibilité maximale avec le code OpenAI existant,
  portabilité OpenAI ↔ Azure. → Pas d'agents ni d'évaluations Foundry.
- Les deux peuvent être combinés dans la même application.
- `AzureOpenAI` : seulement si besoin d'une version précise de l'API Azure OpenAI
  (oblige à préciser api_version).

### Authentification
| Méthode               | Usage                         | Comment                                    |
|-----------------------|-------------------------------|--------------------------------------------|
| Microsoft Entra ID    | **Production (recommandé)**   | DefaultAzureCredential / managed identity  |
| Clé API               | Tests rapides                 | Variable d'env ou Key Vault, jamais en dur |
| Variables d'env       | Pratique                      | OPENAI_BASE_URL + OPENAI_API_KEY           |

- Entra ID avec le SDK OpenAI : token provider, scope `https://ai.azure.com/.default`
- Entra ID exige un rôle RBAC sur la ressource : **Azure AI User**
  (être Owner de l'abonnement ne suffit pas pour le data plane).

### Les 2 API de chat
- **Responses** : recommandée pour les nouveaux projets (conversations, outils, agents).
- **ChatCompletions** : historique, compatible avec presque tous les modèles et plateformes.
- La Responses API demande une api_version récente (preview 2025+).

---

## 5. Code final (Foundry SDK + Entra ID + Responses)
Fichier : `chat_foundry.py`
```python
import os
from dotenv import load_dotenv, find_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv(find_dotenv())

project_client = AIProjectClient(
    credential=DefaultAzureCredential(),
    endpoint=os.environ["PROJECT_ENDPOINT"],
)
openai_client = project_client.get_openai_client(
    api_version=os.environ["OPENAI_API_VERSION"]
)
response = openai_client.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],   # nom du DÉPLOIEMENT, pas du modèle
    input="Explique en 2 phrases ce qu'est un RAG.",
)
print(response.output_text)
```

### Variante OpenAI SDK + Entra ID (pour mémoire)
```python
from openai import OpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

token_provider = get_bearer_token_provider(
    DefaultAzureCredential(), "https://ai.azure.com/.default"
)
client = OpenAI(
    base_url="https://{resource}.openai.azure.com/openai/v1/",
    api_key=token_provider,
)
```

### Variante clé API (tests uniquement)
```python
client = OpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    base_url="https://{resource}.openai.azure.com/openai/v1/",
)
```
⚠️ L'exemple AzureOpenAI du module Learn oublie une virgule après azure_endpoint.

---

## 6. Problèmes rencontrés et solutions
| Problème | Cause | Solution |
|---|---|---|
| `az: command not found` | Azure CLI non installée, pas de sudo | `pip install azure-cli` dans le venv |
| AADSTS530035 "blocked by security defaults" | Security defaults + compte Microsoft personnel + device code | Désactivé les security defaults (Entra ID > Propriétés) — à réactiver après l'AI-103 |
| AADSTS500200 sur aka.ms/mfasetup | Page réservée aux comptes pro | MFA du compte perso sur account.microsoft.com/security |
| `ValueError: Must provide api_version` | get_openai_client() exige une version | `OPENAI_API_VERSION` dans .env + passée en argument |
| CustomDomainInUse | Nom de ressource déjà pris (unique au monde) | Nom personnalisé : ai103-samir-resource |
| Quota insuffisant (gpt-5.2, gpt-5-nano) | Compte d'essai limité | Manage > Quota → modèles avec quota : gpt-4.1-mini, gpt-5-mini, o4-mini |

---

## 7. Questions d'examen probables
- Quel SDK pour créer un agent / lancer une évaluation ? → **Foundry SDK**
- Quel SDK pour réutiliser du code OpenAI existant ? → **OpenAI SDK**
- Quelle authentification en production ? → **Entra ID (managed identity)**
- Où stocker une clé API ? → **Azure Key Vault**
- Quelle API pour un nouveau projet de chat ? → **Responses**
- Le paramètre `model=` attend quoi ? → **le nom du déploiement**
- Erreur 401 avec Entra ID alors que je suis Owner ? → manque le rôle **Azure AI User**

---

## 8. Résultat
- [x] Script exécuté avec succès (réponse du modèle à coller ici)

---

## 9. Choisir entre Foundry SDK et OpenAI SDK

### Foundry SDK (`azure-ai-projects` → `AIProjectClient`)
À utiliser quand l'app a besoin de fonctionnalités propres à Foundry :
- **Agents** : Foundry Agent Service (créer et gérer des agents)
- **Outils** : appel d'outils + workflows d'approbation humaine
- **Évaluations cloud** : tester et valider la qualité des réponses
- **Tracing / observabilité** : suivre le comportement de l'app
- **Modèles Foundry directs** : modèles non-OpenAI du catalogue (Llama, Mistral…)
- **Projet** : métadonnées, connexions, gouvernance
→ Recommandé par Microsoft dès qu'il y a agents, évaluations ou fonctionnalités Foundry.

### OpenAI SDK (`openai` → `OpenAI`)
À utiliser pour de l'inférence simple avec compatibilité maximale :
- Code et outils OpenAI existants réutilisables tels quels
- Portabilité OpenAI ↔ Azure OpenAI
- APIs Chat Completions, Responses, Images
- Peu de dépendance aux concepts Foundry
→ Pas d'agents, pas d'évaluations, pas de tracing Foundry.

### Les combiner
Les deux fonctionnent avec le même projet, et on peut les mélanger dans une même app :
Foundry SDK pour les fonctionnalités du projet + OpenAI SDK pour l'inférence.

### Règle rapide pour l'examen
| Besoin dans l'énoncé | SDK |
|---|---|
| Agent, outils, approbation | Foundry SDK |
| Évaluation, tracing, monitoring | Foundry SDK |
| Modèle non-OpenAI du catalogue | Foundry SDK |
| Connexions, datasets, index du projet | Foundry SDK |
| Migrer du code OpenAI existant | OpenAI SDK |
| Inférence simple, portabilité | OpenAI SDK |

---

## 10. Les méthodes d'authentification (détail)
Il n'y a que 2 vraies méthodes ; les variables d'environnement sont juste
une façon de fournir la clé.

| | Preuve d'accès | Secret à protéger | RBAC | Usage |
|---|---|---|---|---|
| Entra ID | Identité → jeton (~1 h) | Non | Oui | **Production** |
| Clé API | La clé passée dans le code | Oui | Non | Tests |
| Variables d'env | La clé lue automatiquement | Oui | Non | Tests, code court |

- Variables lues automatiquement par `OpenAI()` : `OPENAI_API_KEY` et `OPENAI_BASE_URL`
- Clé en production → **Azure Key Vault**, jamais en dur

### Le token provider expliqué
```python
token_provider = get_bearer_token_provider(
    DefaultAzureCredential(), "https://ai.azure.com/.default"
)
```
- `DefaultAzureCredential()` : trouve une identité automatiquement
  (variables d'env → managed identity → az login → VS Code…).
  Même code en local et en prod.
- `"https://ai.azure.com/.default"` : le **scope** = service visé (Azure AI / Foundry),
  `.default` = toutes les permissions données par mes rôles RBAC.
  Ancien scope parfois vu : `https://cognitiveservices.azure.com/.default`
- `get_bearer_token_provider` : renvoie une **fonction** appelée à chaque requête,
  qui fournit un jeton (en-tête `Authorization: Bearer ...`), mis en cache et renouvelé.
- Analogie : clé API = clé physique permanente ; jeton = badge nominatif qui expire.

---

## 11. Code : OpenAI SDK + endpoint Azure OpenAI + Entra ID
Fichier : `chat_openai.py`
```python
import os
from dotenv import load_dotenv, find_dotenv
from openai import OpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

load_dotenv(find_dotenv())

token_provider = get_bearer_token_provider(
    DefaultAzureCredential(), "https://ai.azure.com/.default"
)
openai_client = OpenAI(
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"],  # .../openai/v1/
    api_key=token_provider,
)
response = openai_client.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],
    input="Explique en 2 phrases ce qu'est un RAG.",
)
print(response.output_text)
```

### Comparaison des 2 scripts
| | chat_foundry.py | chat_openai.py |
|---|---|---|
| Endpoint | Project endpoint | Azure OpenAI endpoint (/openai/v1/) |
| Client | AIProjectClient → get_openai_client() | OpenAI() directement |
| api_version | Obligatoire | Inutile (API v1) |
| Accès agents / évals | Oui | Non |
