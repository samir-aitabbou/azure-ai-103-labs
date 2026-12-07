# Parcours 2 · Module 6 — Intégrer un agent à Microsoft 365 (théorie)

**Objectifs :** options de publication des agents Foundry dans Microsoft 365 · publier depuis le portail Foundry vers **Teams** et **Microsoft 365 Copilot** · utiliser **Work IQ** pour accéder aux données M365 · tester et dépanner les agents intégrés.
**Unités :** présentation · options de publication · publier depuis le portail vers Teams · avancé : **Microsoft 365 Agents Toolkit** · Work IQ · tester et itérer · exercice (publier vers Teams).

⚠️ Prérequis de l'exercice : **abonnement Microsoft 365 avec Teams** (non disponible sur mon compte personnel) → module fait en théorie.

## 1. Présentation
- Problème : l'agent fonctionne dans le playground Foundry, mais les utilisateurs travaillent dans **Teams** → ils veulent l'utiliser **là où ils travaillent**, sans changer d'application.
- Foundry permet de **publier directement** un agent vers **Microsoft Teams** et **Microsoft 365 Copilot**.
- Cas d'usage : support IT, assistant d'onboarding, conseiller métier spécialisé.
- Le module couvre : workflow de publication **depuis le portail Foundry** · options d'intégration **avancées** (Microsoft 365 Agents Toolkit) · **Work IQ** pour accéder aux données M365 (**e-mails, réunions, documents**) · tests et dépannage.

## 2. Options de publication des agents Foundry
**Publier** = promouvoir l'agent d'une ressource de dev vers une **application d'agent** (agent application) gérée :
- **URL d'appel dédiée et stable** (inchangée entre versions : l'application **route** automatiquement vers la nouvelle version)
- **Identité d'agent** Microsoft Entra **distincte** du projet de dev
- **Isolation des données utilisateur** (les échanges d'un utilisateur ne sont pas visibles par les autres)
(cf. module 1 : stable endpoint `…/agents/<nom>/endpoint/protocols/openai/responses`, stateless, Entra uniquement)

**Publication Microsoft 365 crée :**
1. une ressource **Azure Bot Service** (route les messages M365 ↔ agent)
2. une **inscription d'application Microsoft Entra ID** (authentification)
3. un **package de publication M365** (distribution)
4. → agent visible dans le **store d'agents Teams**

**Portail Foundry vs Microsoft 365 Agents Toolkit :**
| Portail (assistant de publication) | M365 Agents Toolkit |
|---|---|
| rapide, logique entièrement dans Foundry | crée une **application proxy** vers l'agent Foundry |
| cas simples | **SSO personnalisé**, **middleware** avancé, **pipelines multi-environnements** |

**Portées de publication :**
| Portée | Approbation admin | Emplacement dans Teams | Pour |
|---|---|---|---|
| **Shared** | **non** (immédiat) | « **Your agents** » | tests perso, pilote en petite équipe |
| **Organization** | **oui** | « **Built by your org** » (tout le tenant) | **production** |

**Autres canaux :** **aperçu web** (démos) · **endpoint API stable** (REST pour applications perso) · **canaux Azure Bot Service** (Slack, Telegram, Twilio SMS, Facebook…).

⚠️ **Identité de l'agent publié :** il s'authentifie avec **sa propre identité** ; les permissions du projet de dev **ne sont pas transférées** → **reconfigurer les droits** des outils (ex. donner à l'identité de l'agent publié un rôle sur Azure AI Search).

**Prérequis :** rôle **Azure AI Project Manager** (projet) · rôle **Azure AI User** (application d'agent) · droit de créer **Azure Bot Service** · droit d'**inscrire des applications Entra ID** · tenant **M365 qui autorise les applications et bots personnalisés**.

Questions types : « Pilote rapide sans admin » → **Shared** · « Tout le tenant » → **Organization** (approbation admin) · « Agent publié n'accède plus à AI Search » → **droits à l'identité de l'agent publié** · « SSO personnalisé / middleware » → **M365 Agents Toolkit** · « Publier sur Slack » → **canaux Azure Bot Service**.

## 3. Publier depuis le portail Foundry vers Teams
**Avant de publier :**
- **Tester** à fond dans le playground (entrées variées, outils, pertinence) — plus simple à corriger avant qu'après.
- **Rôles :** **Azure AI Project Manager** (sur le projet → **publier**) · **Azure AI User** (→ **appeler / discuter** avec l'agent publié) · création de ressources dans l'abonnement · **inscription d'applications** dans Entra ID.
- ⭐ **Fournisseur de ressources `Microsoft.BotService` enregistré** dans l'abonnement (portail Azure → abonnement → *Resource providers*).
- **Métadonnées :** nom affiché (store Teams), description, **icônes PNG 32×32 et 192×192**, éditeur (nom + contact), URL **politique de confidentialité** + **conditions d'utilisation**. ⚠️ **Aucun secret / clé API** dans ces champs (visibles par les utilisateurs).

**6 étapes :**
1. Projet → choisir l'agent → vérifier sa configuration
2. **Publish → Publish to Teams and Microsoft 365 Copilot**
3. **Application ID + Tenant ID** générés automatiquement (à noter pour le dépannage) → **Create an Azure Bot Service**
4. Métadonnées : nom, description, icônes, éditeur, confidentialité, conditions
5. **Portée** : **Shared** (« Your agents », immédiat) / **Organization** (« Built by your org », **approbation admin**)
6. **Prepare agent** (1–2 min) → **télécharger le package .zip** (test local) ou poursuivre la publication dans le produit

**Tester le package :** Teams → **Apps → Manage your apps → Upload an app → Upload a custom app** (.zip) → message de test. Vérifier : l'agent répond · contenu juste · temps de réponse correct · tous les outils fonctionnent.

**Portée Organization :** l'admin M365 → **Microsoft 365 admin center → Agents → All → Requests** → approuve et active → l'agent apparaît dans « **Built by your org** » ; les **stratégies d'applications** de l'organisation contrôlent qui y accède.

⭐ **Réattribuer les permissions après publication :** nouvelle **identité d'agent** → portail Foundry : retrouver l'identité de l'application publiée → portail Azure : sur chaque ressource utilisée (**AI Search, stockage, Cosmos DB**) → **rôles RBAC à cette identité**. Sinon, des outils qui marchaient en dev **échouent après publication**.

**Mettre à jour un agent publié :** modifier → tester dans le playground → **republier** (nouveau package) → **Shared** : réimporter le package dans Teams ; **Organization** : **nouvelle approbation** possible selon les stratégies.

Questions types : « Échec de création du bot à la publication » → enregistrer **Microsoft.BotService** · « Où l'admin approuve-t-il ? » → **M365 admin center → Agents → Requests** · « Tailles d'icônes » → **32×32 et 192×192 PNG** · « Rôle pour publier » → **Azure AI Project Manager** ; « pour utiliser » → **Azure AI User**.

## 4. Avancé — Microsoft 365 Agents Toolkit
- Suite d'outils de dev = **extensions VS Code / Visual Studio**, pour les cas où la publication depuis le portail ne suffit pas.

**Quand l'utiliser :**
- **SSO personnalisé** (au-delà de la config Entra ID par défaut)
- **Middleware** : traitement, journalisation, transformation des messages entre Teams et l'agent Foundry
- **Multi-environnement** (dev / staging / prod)
- **Débogage avancé** dans l'IDE (traçage plus détaillé que le portail)
- **CI/CD** via **GitHub Actions** ou **Azure DevOps**

**Principe — application proxy :**
`Teams/Copilot → Azure Bot Service → Proxy App (Agents Toolkit + middleware) → Agent Foundry → réponse par le même chemin`
→ contrôle de chaque étape du flux, mais **complexité de déploiement** accrue.

**Mise en route :**
1. Extension **Microsoft 365 Agents Toolkit** → **Create a New Agent/App** → type **Custom Engine Agent**
2. Configurer l'appel à l'**endpoint de l'agent Foundry** + **authentification** (identifiants de l'agent) + middleware
3. Tester avec **Microsoft 365 Agents Playground** (environnement local qui **simule Teams**, en mode debug dans le navigateur)
4. Provisionner les ressources Azure → déployer le proxy → l'enregistrer dans Teams

**Comparatif :**
| | Publication directe (portail) | Proxy Agents Toolkit |
|---|---|---|
| Mise en place | minutes | heures à jours |
| Code | aucun | application proxy |
| Personnalisation | limitée | étendue |
| Débogage | portail Foundry | complet dans l'IDE |
| Pour | déploiements standard | besoins métier complexes |
→ La publication directe couvre **la majorité des cas** ; Toolkit = besoins **spécifiques identifiés**.

Questions types : « Journaliser / transformer chaque message entre Teams et l'agent » → **Agents Toolkit (middleware)** · « Tester l'agent en local sans Teams » → **Microsoft 365 Agents Playground** · « Type de projet » → **Custom Engine Agent** · « Déploiement via GitHub Actions avec dev/staging/prod » → **Agents Toolkit**.

## 5. Accéder aux données Microsoft 365 avec Work IQ
**Work IQ** = **CLI + serveur MCP** qui relie les assistants IA aux **données Microsoft 365 Copilot**, interrogeables en langage naturel (**préversion**).
| Données | Exemples |
|---|---|
| **E-mails** | chercher des messages, communications d'une personne |
| **Réunions** | agenda, notes et décisions de réunion |
| **Documents** | fichiers **SharePoint / OneDrive** |
| **Messages Teams** | résumer un canal, retrouver une conversation |
| **Personnes** | membres d'équipe, collaborateurs d'un projet |

**MCP — 3 primitives d'un serveur :** **Tools** (actions : chercher, envoyer) · **Resources** (sources de données à interroger) · **Prompts** (modèles de requêtes préconfigurés). L'agent **découvre** les tools/resources disponibles. Work IQ = serveur MCP **spécialisé M365**.

**2 modes :**
| Mode | Usage | Exemple |
|---|---|---|
| **CLI** | requêtes rapides, **scripts** | `workiq ask -q "What requirements did Sarah share about the authentication feature?"` |
| **Serveur MCP** | intégré à un assistant (ex. **GitHub Copilot dans VS Code**) qui décide seul quand l'interroger | `npx -y @microsoft/workiq mcp` |
→ mêmes données, mêmes permissions dans les deux modes.

**Installation :** `npm install -g @microsoft/workiq` (ou `npx -y @microsoft/workiq mcp`) · plugin GitHub Copilot CLI (`/plugin marketplace add github/copilot-plugins` puis `/plugin install workiq@copilot-plugins`) · config MCP de VS Code (`"command": "npx", "args": ["-y","@microsoft/workiq","mcp"], "tools": ["*"]`) · avant la 1re utilisation : **`workiq accept-eula`**.

**Prérequis :** **Node.js** · abonnement **M365 avec licence Copilot** · ⭐ **consentement administrateur** pour l'application Work IQ dans **Entra ID** (accès aux données de toute l'organisation → sinon, demander à l'IT).

**Sécurité (hérite du modèle M365 Copilot) :**
- accès **basé sur les permissions** : uniquement ce que l'utilisateur peut déjà voir
- **aucun stockage** des données M365 (récupération à la demande)
- accès via **Microsoft Graph** avec l'**identité authentifiée** de l'utilisateur → requêtes **auditables**, **stratégies de protection des données** appliquées
- **visibilité admin** : surveillance et contrôle de l'usage

Questions types : « Work IQ échoue pour un utilisateur non admin » → **consentement admin** dans Entra · « Un utilisateur peut-il voir un document qu'il n'a pas le droit d'ouvrir via Work IQ ? » → **non** (permissions de l'utilisateur, via Graph) · « Licence requise » → **M365 Copilot** · « 3 primitives MCP » → **Tools, Resources, Prompts**.

## 6. Tester et itérer l'agent intégré
**Tester au-delà du playground (dans Teams) :** affichage des réponses dans l'UI Teams · flux d'**authentification** · temps de réponse en production · **permissions de l'identité de l'agent publié**. + **plusieurs utilisateurs** (formulations différentes) + **plusieurs clients Teams** (bureau, web, mobile).

**Dépannage :**
| Symptôme | Causes | Solution |
|---|---|---|
| **L'agent ne répond pas** dans Teams | Bot Service arrêté / mal configuré ; réseau Teams ↔ agent | vérifier la ressource **Bot Service** (portail Azure) + ses **logs** ; vérifier la publication et le chargement du package |
| **Outils OK dans Foundry, KO dans Teams** | ⭐ **identité de l'agent publié** sans droits | trouver l'identité dans Foundry → **rôles RBAC** sur les ressources des outils |
| **Agent introuvable** | mauvaise **portée** ; **approbation admin** en attente ; **stratégie du tenant** bloquant les apps personnalisées | Shared → **lien direct** ; Organization → approbation dans le **M365 admin center** ; vérifier les paramètres d'apps personnalisées du tenant |
| **Réponses lentes** | instructions complexes ; outils sur de gros volumes ; latence réseau | simplifier les instructions ; optimiser les outils ; tester depuis d'autres réseaux |

**Surveillance après déploiement :**
- **Métriques Foundry** : volume et tendances des requêtes, **temps de réponse**, **taux d'erreur**, statistiques d'**appels d'outils**
- **Application Insights** (si intégré) : suivi de conversations individuelles, schémas d'erreurs, **latence de bout en bout**, **alertes** sur anomalies
- **Retours utilisateurs** : canal Teams ou e-mail dédié → revue régulière → priorisation

**Amélioration continue :** modifier dans Foundry → **republier** (portée Organization : nouvelle approbation possible) · garder une **checklist de tests** par agent avant chaque publication.

Questions types : « Fonctionne dans le playground, outil AI Search en erreur dans Teams » → **RBAC sur l'identité de l'agent publié** · « Alerte sur hausse d'erreurs / latence de bout en bout » → **Application Insights** · « Les utilisateurs du tenant ne voient pas l'agent publié en Organization » → **approbation admin en attente**.

## Compléments du lab Teams/Copilot
- Publication Copilot → l'agent devient une **extension Copilot** (plugin / declarative agent) → appel avec **`@Enterprise Knowledge Agent …`** ; **un seul flux** de publication pour Teams + Copilot.
- App scope du manifeste : **Personal** (chat individuel) / **Team** (canaux).
- **Erreur 400** à la publication directe → onglet **Download & customize** (si le compte peut publier des apps personnalisées).
- Supprimer l'agent → supprime aussi l'**Azure Bot Service** et les déploiements publiés ; désinstaller dans Teams (**Apps → Manage your apps → Uninstall**).

## Lab optionnel Work IQ (NON réalisé : tenant M365 + Global Admin + crédits Copilot) — résumé
**Prérequis :** facturation à l'usage en **crédits Copilot** · rôles **Foundry User** (dev + identité d'exécution de l'agent + utilisateurs OAuth) et **Foundry Project Manager** (créer la connexion) · **Global Administrator** (via **PIM, juste à temps**, puis désactivé) pour le principal de service et le consentement admin.

**Étapes :**
1. **Principal de service Work IQ** (une fois par tenant) : vérifier dans Entra → Enterprise applications (App ID `fdcc1f02-fc51-4226-8753-f668596af7f7`), sinon `az ad sp create --id fdcc1f02-fc51-4226-8753-f668596af7f7`
2. **Inscription d'application** Entra (single tenant) → API permissions → Work IQ → **Delegated : `WorkIQAgent.Ask`** → **Grant admin consent**
3. **Client secret** → copier la **Value** (pas le Secret ID ; affichée une seule fois) → **Key Vault** ; jamais dans git ni les logs ; rotation avant expiration
4. Foundry → **Tools → Connect a tool → Catalog → Work IQ MCP** → endpoint **`https://workiq.svc.cloud.microsoft/mcp`** + OAuth : client ID, secret, URL authorize/token/refresh `https://login.microsoftonline.com/{tenant-id}/oauth2/v2.0/...`, scopes **`offline_access fdcc1f02-…/WorkIQAgent.Ask`**
5. Copier l'**URL de redirection OAuth** de Foundry → app Entra → **Authentication → Web → Redirect URI**
6. Agent `workplace-intelligence-agent` + outil Work IQ → playground : **autoriser la connexion** → **approuver l'appel d'outil** → vérifier avec son agenda, ses e-mails, Teams

⭐ **3 niveaux d'accord :**
| Niveau | Qui / quand | Rôle |
|---|---|---|
| **Admin consent** | admin, une fois | approuve la **permission déléguée** de l'app |
| **Authorization** | utilisateur, connexion OAuth | **relie son compte** à la connexion |
| **Tool-call approval** | utilisateur, à chaque appel | **vérifie une requête** avant exécution |

- **Authentification déléguée uniquement** : les requêtes s'exécutent **en tant que l'utilisateur** qui a autorisé la connexion, avec ses permissions M365 ; **application-only non pris en charge**.
- Instructions sûres : lecture seule (« Don't create, send, update, or delete »), ne pas inventer, **distinguer un échec d'outil de l'absence de données**, citer les sources.
- Nettoyage : agent, connexion de l'outil, client secret, app registration dédiée ; **ne pas supprimer** le principal de service Work IQ du tenant ni les éléments partagés.

Questions types : « Type de permission Work IQ » → **déléguée `WorkIQAgent.Ask`** · « Work IQ en app-only (démon) ? » → **non pris en charge** · « Erreur redirect_uri à l'autorisation » → ajouter l'**URL de redirection OAuth de Foundry** dans l'app Entra · « Global Admin permanent ? » → **non, juste à temps via PIM**.
