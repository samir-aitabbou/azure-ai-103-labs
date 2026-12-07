# Parcours 5 — Extract insights from visual data on Azure (8 modules, 7 h)
1. Vision-enabled GenAI app (multimodal chat)   2. Generate images   3. Generate videos (Sora 2)
4. Analyze images with Content Understanding    5. Multimodal analysis (CU)   6. CU client app
7. Document Intelligence (OCR, prebuilt/custom models)   8. Knowledge mining with Azure AI Search

## Module 1 — Vision-enabled GenAI app
### Unité 1 — Intro
- Modèle MULTIMODAL : prompt = texte + image → réponse texte (raisonne sur l'image)
- Même API chat/responses ; le message contient un item texte ET un item image
- Différence avec la vision classique (SAM/ResNet entraînés) : LLM généraliste, sans entraînement
- Décrire / questionner une image → modèle vision ; extraire des champs → Content Understanding / Doc Intelligence

### Unité 2 — Vision model in the portal
- Il faut un modèle MULTIMODAL : Phi-4-multimodal-instruct (texte+image+audio), gpt-4.1, gpt-4.1-mini (déjà déployé chez moi)
- Test : chat playground → joindre une image locale + texte

### Unité 3 — Vision chat app
- Même technique qu'un chat texte ; message user MULTI-PARTIES (texte + image), content = liste
- Image : URL web OU fichier local → Base64 → data URL "data:image/jpeg;base64,{data}" (png…)
- Responses API : responses.create(model, input=[...]) ; role "developer" ; {"type":"input_text"} + {"type":"input_image","image_url": data_url} ; response.output_text
- ChatCompletions (modèles sans Responses, ex. Phi-4-multimodal) : chat.completions.create(model, messages=[...]) ; role "system" ;
  {"type":"text"} + {"type":"image_url","image_url":{"url": data_url}} ; response.choices[0].message.content

### Lab — image-chat-app (repo mslearn-ai-vision, Labfiles/gen-ai-vision/python)
- Modèle réutilisé : gpt-4.1-mini (multimodal, déjà déployé) au lieu de gpt-5.2
- .env : ENDPOINT=https://ai103-samir-resource.openai.azure.com/openai/v1 (Azure OpenAI, PAS le project endpoint)
- Client OpenAI standard + jeton Entra : get_bearer_token_provider(cred, "https://ai.azure.com/.default") → api_key=token_provider()
- responses.create : role developer + user [input_text, input_image]
- Étape 1 : URL web (orange) ; étape 2 : fichier local → Base64 data URL → "dragon fruit / pitaya" reconnu
- Pas d'historique : chaque prompt est indépendant

## Module 2 — Generate images with AI
- Inverse du module 1 : prompt TEXTE → IMAGE originale
- Modèles : famille gpt-image (DALL-E = génération précédente) ; API images.generate
- Playground Images dans Foundry ; intégration via SDK / REST
- Disponibilité par région + quota propre ; chaque image est facturée
### Unité 1 — Intro
- gpt-image-1 : description en langage naturel → image originale
- Usages : illustrations / photos réalistes (articles, marketing), logos, toute image descriptible
### Unité 2 — Image-generation models
- Familles : OpenAI gpt-image-1 (série) ; Black Forest Labs FLUX
- Catalogue Foundry : filtre par tâche d'inférence "text to image"
- Images ORIGINALES générées à partir de l'entraînement ≠ recherche dans un catalogue d'images
### Unité 3 — Playground
- Playground du modèle : prompt + taille (resolution) + image de référence (selon le support du modèle)
### Unité 4 — Client app
- client.images.generate(model=<déploiement gpt-image ou FLUX>, prompt, n, size="1024x1024")
- Réponse : img_results.data[i].b64_json → base64.b64decode → écrire en binaire (.png)
- Inverse du module 1 : on DÉCODE l'image reçue (module 1 : on ENCODE l'image envoyée)

## Module 3 — Generate videos (Sora 2)
- Prompt texte → vidéo MP4 ; modèle Sora 2 (OpenAI) dans Foundry
- Objectifs : déployer, tester dans le playground, générer + REMIXER en Python (SDK Azure OpenAI)
- Génération longue → à vérifier : modèle asynchrone (créer une tâche → attendre → télécharger)
- Disponibilité vérifiée : sora-2 (2025-12-08) GlobalStandard en swedencentral
### Unité 1 — Intro
- Sora 2 : vidéo depuis (1) prompt texte, (2) image de référence, (3) REMIX d'une vidéo existante
- Apprendre à écrire des prompts vidéo efficaces ; app Python avec le SDK OpenAI
### Unité 3 — Generate video from a prompt
- ASYNCHRONE : soumettre → récupérer quand prêt (1-5 min)
- Params : prompt (seul obligatoire) | model sora-2 / sora-2-pro | size 1280x720 ou 720x1280 | seconds 4/8/12 (défaut 4)
  | input_reference (JPEG/PNG/WebP, 1re image, MÊME résolution que la vidéo) | remix_video_id
- Clips courts plus fiables (2×4 s > 1×8 s)
- Playground : onglet Playground, Generate, "View code" (exemples cURL) ; filtre de modération → pas de vidéo si contenu nuisible
- Prompt = brief de chef opérateur : cadrage, sujet, action en étapes, lumière/palette, style (dès le début) ; dialogue entre guillemets
- Remix : ID de la vidéo + prompt décrivant UN changement précis ("same shot, switch to 85mm lens")
### Unité 4 — Generate video in Python (SDK OpenAI)
- Pattern 3 étapes : create → poll → download
  video = client.videos.create(model="sora-2", prompt=..., size="1280x720", seconds="4")   # seconds en STRING
  while video.status not in ["completed","failed","cancelled"]: time.sleep(20); video = client.videos.retrieve(video.id)
  client.videos.download_content(video.id, variant="video").write_to_file("output.mp4")
- Image de référence : input_reference=open("img.png","rb") ; même résolution ; VISAGES HUMAINS REJETÉS
- Remix : client.videos.remix(video_id="video_abc123", prompt="un seul changement")
- Statuts : queued | in_progress | completed | failed (→ video.error) | cancelled
- Limites : 2 tâches simultanées max ; vidéo téléchargeable 24 h ; modération du contenu
- ⚠ Réalité 12/2026 : Sora 2 + Videos API retirés (OpenAI 24/09/2026, Azure sora-2 2025-12-08 retiré/déprécié) → lab non exécutable,
  erreur "ServiceModelDeprecated" au déploiement. Code complété gardé dans 03-video-gen/exercise pour révision. Contenu examen inchangé.
- ✅ Module 3 (Generate videos / Sora 2) : assessment passed — 06/12
## Module 4 — Analyze images with Content Understanding
- 6 unités (~43 min) : intro | what is CU | analyze images | lab (CU Studio + Python) | assessment | summary
- CU = contenu (image/doc/audio/vidéo) → données STRUCTURÉES via un ANALYZER (champs : description, tags…) ; s'appuie sur modèles génératifs déployés
- Endpoint CU = https://<ressource>.services.ai.azure.com (RESSOURCE, ni projet ni openai.azure.com)
### Unité 1 — Introduction
- CU = IA générative → contenu non structuré (images, docs) → données structurées
- On définit un SCHÉMA (données voulues) → le service extrait
- Sortie : automatisation, analytics, search
- Analyzers : PREBUILT (Microsoft) ou CUSTOM (ton schéma)
### Unité 2 — What is Content Understanding?
- CU = Foundry Tool, IA générative → docs/images/vidéo/audio → sortie structurée ; "straight-through processing"
- Bénéfices : process unifié | schéma sans prompt engineering | multi-modèles + cross-validation | confidence + grounding (↓ revue humaine) | classification + routage vers analyzers
- Pipeline : Inputs → Analyzer → Content extraction (OCR, transcription, layout) → Field extraction (clé-valeur, schéma)
  → Confidence (0-1/champ) → Grounding (région source) → Output : MARKDOWN (search/RAG) | JSON (automatisation)
- Analyzers : PREBUILT (facture, reçu, call center) | CUSTOM (schéma métier)
  Config : type de base (document/image/audio/vidéo) + modèles IA + field schema + options (confidence, segmentation)
- Use cases : IDP (factures, contrats, claims) | Search & RAG (figure descriptions, layout) | agents (inputs standardisés) | analytics
- RAI : Azure AI Content Safety intégré ; face description = attributs faciaux ; biométrie → notice + consentement
### Unité 3 — Analyze images with CU
- Formats : JPEG, PNG, BMP, TIFF, HEIF, PDF (pas WebP/GIF dans la liste)
- Prebuilt : prebuilt-image (général + figure description) | prebuilt-receipt | prebuilt-invoice | prebuilt-idDocument
- Schéma : baseAnalyzerId "prebuilt-image" + fieldSchema.fields{ Nom: {type, method, description, enum?} }
  method : EXTRACT (tel quel) | CLASSIFY (enum prédéfini) | GENERATE (créé, ex. description)
- SDK : pip install azure-ai-contentunderstanding
  client = ContentUnderstandingClient(endpoint, credential=AzureKeyCredential(key) | DefaultAzureCredential(), api_version="2025-11-01")
  poller = client.begin_analyze(analyzer_id=..., inputs=[AnalysisInput(data=bytes)]) ; result = poller.result()   # LRO
- Résultat contents[] : markdown (search/RAG) | fields (valueString + confidence) | source (grounding D(page,x1,y1..x4,y4))
  champ generate → pas de confidence/source dans l'exemple
- Confidence : ≥0.9 auto | 0.7-0.9 revue humaine si critique | <0.7 vérif manuelle → router low-confidence vers humain
- Qualité : résolution, lumière/contraste, sujet unique, image droite
### Lab — Analyze images with CU
- CU Studio : contentunderstanding.ai.azure.com → Settings → Add resource (+ auto-deploy required models)
- Projet "Extract content and field with custom schema" (+ storage account obligatoire, container auto)
- Template Image Analysis / Start from scratch ; champs Description (String, Generate), Tags (List of Strings, Generate)
- Run analysis → Build analyzer (nom = analyzer_id) → onglet Code Example (endpoint + clé ; on utilise Entra)
- App : ENDPOINT=https://<ressource>.services.ai.azure.com/ ; DefaultAzureCredential ; begin_analyze → poller.result()
  result.contents[0].fields["Description"].value_string ; fields["Tags"].value_array → tag.value_string
- Entra → rôle data-plane requis (Cognitive Services User / Azure AI User)
- Ressources lab : storage stai103cu* (nom dans ~/azureAi/04-vision/.cu-storage-name) → à supprimer après module 6
- ✅ Lab CU images OK (06/12) : analyzer image_describer (Description + Tags, Generate) créé sur 1 image (lion)
  → généralise à girafe/éléphant sans entraînement ; Tags = value_array → value_string ; Entra OK via Foundry User
- Usage : descriptions/tags = métadonnées pour indexation/recherche d'images
- ✅ Module 4 (Analyze images with CU) : assessment passed — 06/12
## Module 5 — Multimodal analysis with Content Understanding
- 7 unités (~1 h) : intro | what is CU | create analyzer | use the API (REST) | lab multimodal (40 min) | assessment | summary
- Différence M4 : toutes modalités (doc/image/audio/vidéo) + consommation via API REST
### Unité 1 — Introduction
- Problème : info enfermée dans docs/images/vidéos/audio ; extraction laborieuse + multiples technologies selon le format
- CU = service MULTIMODAL unique → analyzers IA pour extraire depuis (presque) tout format
### Unité 2 — What is Azure CU? (M5)
- Service IA générative, dispo via Microsoft Foundry → nécessite une ressource Foundry
- Développer/gérer via : portail Foundry | Content Understanding Studio | API CU
- Modalités : DOCUMENTS/forms (facture → paiement) | IMAGES (graphiques, défauts produits, objets/personnes)
  | AUDIO (résumé de calls, sentiment client, données de messages vocaux) | VIDÉO (points clés réunions, résumé, activité surveillance)
- Un seul service + process de dev cohérent pour toutes les modalités
- BYOM (Bring Your Own Model) : connecter ses propres déploiements Foundry aux analyzers custom → qualité / latence / coût
### Unité 3 — Create a CU analyzer
- Process : 1) ressource Foundry 2) schéma (échantillon + template) 3) build analyzer 4) utiliser sur nouveau contenu
- IA générative → données d'entraînement MINIMALES (schéma par l'exemple) ; labeling explicite possible (documents) pour améliorer
- Portail Foundry = seulement certains PREBUILT ; analyzers CUSTOM → Content Understanding STUDIO
- Projet CU Studio provisionne : STORAGE + KEY VAULT (credentials/clés) ; régions supportées uniquement
- Templates + types de champs dépendent du TYPE DE CONTENU ; documents : options barcodes + formules
- Test à tout moment → valeurs extraites + sortie JSON
- Build → accessible via l'ENDPOINT de la ressource Foundry ; affiner → nouvelles VERSIONS nommées
### Unité 4 — Use the CU API (REST)
- Endpoint ressource Foundry + clé (header Ocp-Apim-Subscription-Key) ou Entra (Authorization: Bearer) ; clés dans portail Azure/Foundry
- ASYNC : POST {ep}/contentunderstanding/analyzers/{analyzer}:analyze?api-version=2025-11-01  body {"inputs":[{"url":"..."}]}
  → headers Operation-Id + Operation-Location ; body {"id":..., "status":"NotStarted"}
  → GET {ep}/contentunderstanding/analyzerResults/{operationId}?api-version=2025-11-01 (poll jusqu'à Succeeded/Failed) → JSON
- URL → :analyze ; fichier binaire direct → :analyzeBinary
- Confidence + grounding seulement si option estimateFieldSourceAndConfidence activée
- SDK begin_analyze()/poller.result() = ce même POST + GET en boucle
### Lab M5 — Extract information from multimodal content (Studio, pas de code)
- Régions CU : Australia East, East US, East US 2, Japan East, North Europe, South Central US, Southeast Asia,
  SWEDEN CENTRAL, UK South, West Europe, West US, West US 3
- Prebuilt dans Foundry (Build > Services > Playgrounds) : Document Layout Analyzer / OCR-Read
  → SANS modèle génératif ; Read = mots, paragraphes, formules, barcodes ; Layout = + tables, figures, structure, hyperlinks, annotations
  → n'extraient PAS de champs custom (montant, vendor)
- Custom analyzers → CU Studio ; Add resource + auto-deploy GPT-4.1, GPT-4.1-mini, text-embedding-3-large ; storage blob requis
- Upload → classification + template recommandé (Invoice / Image / Audio / Video analysis)
- Suggest = champs proposés depuis l'échantillon (REMPLACE le schéma) ; method Auto ; types String/Integer/Number/List of Strings/List of objects (icône table → sous-champs)
- Audio/Vidéo : "Get transcription preview" ; Vidéo = champs extraits PAR SEGMENT
- Champ absent du contenu → non trouvé (slide-2 sans catégories)
- Analyzers : invoiceanalyzer, slideanalyzer, voicemailanalyzer, meetinganalyzer
- ✅ Module 5 (Multimodal analysis with CU) — 07/12
## Module 6 — Create a CU client application
- 7 unités (~1 h) : intro | prepare API | create analyzer (API) | analyze content | lab Python (40 min) | assessment | summary
- Différence : analyzer CRÉÉ et CONSOMMÉ par le code (schéma JSON → PUT analyzer → POST :analyze → GET results)
### Unité 1 — Introduction (M6)
- Clients CU via SDK Python OU API REST → soumettre un fichier à un analyzer + traiter les résultats
### Unité 2 — Prepare to use the CU API
- Ressource Foundry : créée dans le portail Azure OU via un projet Foundry (inclut la ressource + outils visuels)
- Connexion : ENDPOINT ressource + une des CLÉS (portail Azure ou home du projet Foundry) ; ou SDK Foundry + Entra ID → détails de connexion
- SDK : pip install azure-ai-contentunderstanding (Python ≥ 3.9) ; REST depuis tout langage
- PRÉREQUIS : déploiements par défaut GPT-4.1 + GPT-4.1-mini + text-embedding-3-large (portail ou API, PATCH /contentunderstanding/defaults)
- Defaults CU réels : prebuilt-analyzer-completion + completion-mini → gpt-4.1-mini ; prebuilt-analyzer-embedding → text-embedding-3-large-354233
  (mapping MODÈLE → NOM DE DÉPLOIEMENT ; nom libre)
### Unité 3 — Create a CU analyzer (API)
- Studio recommandé ; API = soumettre une définition JSON
- Définition : description | baseAnalyzerId (prebuilt-document / prebuilt-image…) | config.returnDetails
  | fieldSchema.fields {Nom:{type, method, description}} | models {completion: gpt-4.1, embedding: text-embedding-3-large}
- extract = valeur présente telle quelle (nom, email sur carte) ; generate = valeur déduite
- SDK : client.begin_create_analyzer(nom, body=def) → poller.result() → result.analyzer_id
- REST : PUT {ep}/contentunderstanding/analyzers/{nom}?api-version=2025-11-01 (headers Ocp-Apim-Subscription-Key + Content-Type json)
  → header Operation-Location → GET en boucle tant que status == "Running"
- PUT = créer (ressource nommée) ; POST :analyze = analyser
- ⚠ Ma ressource : pas de gpt-4.1 → mettre gpt-4.1-mini dans "models" au lab
### Unité 4 — Analyze content
- Entrée : URL (:analyze, inputs[].url) ou binaire (.pdf/.png/.mp3/.mp4 → :analyzeBinary) ; ASYNC → operation ID
- SDK : begin_analyze(analyzer_id, inputs=[AnalysisInput(url=...)]) → poller.result() (polling AUTO) → result.contents[0].fields → field_data.value
- REST : POST .../analyzers/{nom}:analyze → json()["id"] → GET .../analyzerResults/{id} tant que "Running" → "Succeeded"
  → result_json["result"]["contents"][i]["fields"][X]["valueString"] (valueNumber/valueArray/valueObject selon type)
- Résultat dépend : type de contenu + schéma + contenu du fichier
- contents[i] : markdown | fields | kind ("document") | start/endPageNumber | unit (pixel) | pages[] (words, lines, angle, width/height) | paragraphs[] | sections[]
- Champ : type, valueString, spans (offset/length dans le markdown), confidence, source (grounding D(page,coords))
- ✅ Lab M6 OK (07/12) : businesscardanalyzer créé par SDK ; biz-card-2 → Contoso Ltd. / Marie Duartes / Customer Advisor / marie@contoso.com / 555-010-9876
- allow_replace=True → recréer/écraser un analyzer existant du même ID
- Observé : valeurs toutes justes mais confidence 0.48–0.90 (gpt-4.1-mini, pas d'exemples labellisés)
  → confidence ≠ exactitude ; seuils → 4/5 champs en revue humaine ; source D(1, 4 coins x,y px) cohérent avec la mise en page
- 8 unités (~1 h 11) : intro | what is DI | DI Studio | prebuilt models | custom models | lab (30 min) | assessment | summary
- DI = OCR + deep learning → texte, key-value pairs, tables, données structurées (documents/formulaires uniquement)
- DI vs CU : DI spécialisé docs, modèles custom ENTRAÎNÉS (labels) ; CU génératif, multimodal, schéma par l'exemple + generate/classify
### Unité 1 — Introduction (DI)
- DI = service cloud dans Foundry ; OCR + deep learning → texte, key-value pairs, tables, données structurées
- Scénario : milliers de factures/reçus/formulaires fiscaux → automatiser (↓ effort, ↑ précision)
- 3 familles : PREBUILT (types courants) | DOCUMENT ANALYSIS (Read/Layout, extraction générale) | CUSTOM (entraînés sur ses formulaires)
### Unité 2 — What is Azure DI?
- OCR + deep learning → texte, key-value pairs, SELECTION MARKS (cases à cocher), tables ; bounding boxes (coords relatives à la page) → JSON qui préserve les relations
- Modèles pré-entraînés sur des milliers de formulaires → haute précision sans expertise/compute/long training
- 3 catégories : DOCUMENT ANALYSIS (Read = texte + langue ; Layout = + tables, structure, selection marks)
  | PREBUILT (facture, reçu, fiscal, ID… sans training) | CUSTOM (données labellisées)
- Custom : TEMPLATE (layout FIXE, rapide, pas cher) | NEURAL (layouts VARIABLES, + précis) | COMPOSED (plusieurs modèles, un ID) | CLASSIFIER (type de doc → routage)
- Accès : REST | SDK Python/C#/Java/JS | DI Studio | portail Foundry
- Ressource : Foundry (multi-service, 1 endpoint + 1 clé) | Document Intelligence (mono-service)
- Inputs : JPEG, PNG, BMP, PDF (texte/scanné), TIFF (+ Office pour Read) ; < 500 Mo (S0) / < 4 Mo (F0)
  ; images 50x50 → 10 000x10 000 px ; PDF < 17x17 pouces (A3) ; PDF non protégé par mot de passe
### Unité 3 — Document Intelligence Studio (documentintelligence.ai.azure.com)
- Projets : document analysis (Read/Layout) | prebuilt | custom (label, train, test + custom classifiers)
- Prebuilt : ressource DI/Foundry → choisir modèle → endpoint + clé → upload/URL → champs + confidence
- Custom : ressource → ≥ 5-6 formulaires dans Blob → CORS sur le storage → projet (container + ressource) → label → train (métriques) → test sur doc NON vu
- Studio génère auto : ocr.json (OCR) | labels.json (étiquettes) | fields.json (champs)
- Add-ons : high resolution | formulas | font properties | barcodes | searchable PDF | QUERY FIELDS (langage naturel) | key-value pairs (layout) ; certains premium
### Unité 4 — Use prebuilt models (DI)
- READ (prebuilt-read) : texte imprimé + MANUSCRIT, langue par ligne, handwritten vs printed ; base OCR de TOUS les modèles ; param `pages` (plage PDF/TIFF) ; docs sans structure
- LAYOUT (prebuilt-layout) : Read + selection marks + tables (cellules fusionnées, row/col index, bbox) + structure ; option keyValuePairs ; docs inclinés
- General document = DÉPRÉCIÉ (2023-10-31-preview) → key-value pairs via Layout
- Prebuilt : Invoice | Receipt (+ reçus hôtel 1 page) | Bank statement | Check | Pay stub | Credit card | Contract
  | US tax (Unified, W-2, 1098, 1099, 1040) | Mortgage US (1003, 1004, 1005, 1008, Closing disclosure)
  | ID document (permis US, ID/permis UE, passeports) | Health insurance card US | Marriage certificate
- ID document → données personnelles : consentement + conformité légale
- Sorties : texte | key-value pairs | selection marks | tables | fields (ensemble FIXE par type)
- Toujours vérifier qu'un prebuilt existe avant de faire du custom
### Unité 5 — Train and use custom models (DI)
- Custom = apprentissage SUPERVISÉ (labelliser des exemples)
- TEMPLATE : layout FIXE (questionnaires, formulaires admin) ; minutes ; pas cher ; 100+ langues ; KVP, selection marks, tables, régions, signatures
- NEURAL : deep learning ; semi/non structuré, layouts VARIABLES ; + précis ; + long/cher ; moins de langues ; champs qui se chevauchent, signature, confiance table/ligne/cellule
- → commencer par template, passer à neural si précision insuffisante / formats variables
- CLASSIFIER = identifie le TYPE de doc avant extraction (routage) ; COMPOSED = plusieurs modèles custom sous UN ID (classe en interne + renvoie l'extraction)
- Training API : Blob container avec ocr.json (1/formulaire) + fields.json (UN seul) + labels.json (1/formulaire) → URL SAS du container → Build model → Get model (model ID) ; ≥ 5-6 exemples
- Usage : DocumentIntelligenceClient(endpoint, AzureKeyCredential) → begin_analyze_document(model_id, AnalyzeDocumentRequest(url_source=...)) → .result() → analyzeResult (+ pages[])
  C# : AnalyzeDocumentAsync(WaitUntil.Completed, modelId, fileUri) → operation.Value ; pip azure-ai-documentintelligence
- ✅ prebuilt-invoice : CONTOSO LTD. (0.936) / MICROSOFT CORPORATION (0.892) / $110.0 (0.93, valueCurrency) — confiance > CU (modèle spécialisé)
- ✅ Lab DI OK (07/12) : custom TEMPLATE ai103-forms-template (5 formulaires labellisés) → 15 champs, 12 à 0.99
  doc_type = "modelId:docType" ; document.confidence 0.832 ; CompanyAddress 0.604 (zone déborde sur "Phone:") ; Signature 0.624
- Comparaison confiance : CU sans exemple 0.48-0.90 < DI prebuilt 0.89-0.94 < DI template layout fixe 0.99
- 9 unités (~1 h 08) : intro | what is AI Search | indexer | AI skills | search | knowledge store | lab | assessment | summary
- Azure AI Search = "Foundry IQ (Azure AI Search)" dans le portail
- Lab : tier FREE + enrichissement IA gratuit (max 20 docs) ; Import data depuis Blob ; skills (locations…) ; Search explorer (select, filter) ; client Python
- Knowledge store EXCLU du lab (wizard actuel) mais au programme → théorie
### Unité 1 — Introduction (AI Search)
- AI Search = cloud : extraire, enrichir, explorer des données de multiples sources
- Déroulé : data sources + index → indexation → AI skills (langue, key phrases, analyse d'images) → requêtes/filtres full-text → knowledge store (persister l'enrichi)
### Unité 2 — What is Azure AI Search?
- Cloud : indexer + interroger, haute échelle ; docs structurés / semi / non structurés
- Capacités : indexer (multi-sources) | enrichir (AI skills) | knowledge store (analyse + intégration)
- Index contient : texte OCR/inféré d'images, entités + key phrases (text analytics), infos dérivées des skills
- Usages : ENTERPRISE SEARCH (sites/apps) | RAG (index VECTORIELS → grounding) | KNOWLEDGE MINING (insights + données fines → analytics)
### Unité 3 — Extract data with an indexer
- DATA SOURCE (blob, DB…) → INDEXER (pipeline d'enrichissement, DOCUMENT CRACKING, doc JSON hiérarchique) → INDEX (requêtable)
- Doc : metadata_storage_name, metadata_author, content | normalized_images (option indexer → entrée des skills image) | sorties des skills (Language…)
- Skill CONTEXT = niveau de la hiérarchie (ex. /document/normalized_images/* → OCR par image)
- Chaînage : sortie d'un skill = entrée d'un autre ; MERGE skill = content + texte OCR → merged_content
- FIELD MAPPINGS (champs source) : implicites (même nom) ou explicites (renommer, fonction)
- OUTPUT FIELD MAPPINGS (sorties skills) : TOUJOURS explicites, depuis leur chemin hiérarchique → champ index
### Unité 4 — Enrich with AI skills
- Indexer → SKILLSET appliqué dans l'ordre, chaque skill affine le document
- BUILT-IN (Vision + Language) : langue | entités (lieux…) | key phrases | traduction | PII (extraire/masquer) | OCR | captions + tags d'images
- Accès Foundry Tools : ressource restreinte incluse (≤ 20 docs) OU attacher une ressource Foundry Tools (MÊME RÉGION que Search)
- CUSTOM skills = logique perso, souvent wrapper (ex. Azure Function → modèle Document Intelligence pour champs de formulaire)
### Unité 5 — Search an index
- Attributs : KEY (unique) | SEARCHABLE (full-text) | FILTERABLE | SORTABLE | FACETABLE | RETRIEVABLE (défaut oui)
- Lucene : SIMPLE (basique) | FULL (regex, filtres complexes) → queryType
- Params : search | queryType | searchFields (où chercher) | select (champs renvoyés) | searchMode ANY (ou) / ALL (et)
- Traitement : 1) parsing (term, "phrase", préfixe air*) 2) lexical (minuscules, stopwords, racine, mots composés) 3) retrieval 4) scoring TF/IDF
- Filtre : Simple → search=London+author='Reviewer' ; Full → search=London + $filter=author eq 'Reviewer' (OData, SENSIBLE À LA CASSE)
- Facets : search=* & facet=author → puis $filter=author eq '...'
- Tri : défaut = pertinence ; $orderby=last_modified desc (champ sortable)
### Unité 6 — Knowledge store
- Persister l'enrichi HORS index ; défini DANS LE SKILLSET (knowledgeStore + connexion Azure Storage)
- PROJECTIONS : OBJECTS (JSON → blob, ETL) | TABLES (relationnel → Azure Table Storage, analyse/reporting Power BI) | FILES (images extraites → blob)
- Générées/persistées à chaque exécution de l'indexer ; Shaper skill pour mettre en forme avant projection
### Lab M8 — Knowledge mining (AI Search)
- Service ai103-samir-search (FREE, swedencentral) ; blob privé documents (6 PDF Margie's Travel)
- Import data → Blob → keyword search → enrichments : key phrases | entities (Persons, Locations) | text from images (tags, categorize) ; ressource Foundry Tools gratuite (≤ 20 docs)
- Mappings : title retrievable/filterable/SORTABLE/searchable ; locations/persons/keyPhrases searchable+filterable ; size/last_modified filterable+sortable
- Advanced : semantic ranker ; schedule Once ; prefix margies-index → data source + index + skillset + indexer
- Search explorer JSON : search, count (@odata.count), select, filter (OData lt)
- App : SearchClient(endpoint, index, AzureKeyCredential(QUERY KEY = lecture seule)) ; search(search_text, select, order_by, include_total_count) ; get_count()
- Clés Search : ADMIN (gestion, écriture) vs QUERY (lecture seule, côté client)
EOFcat >> ~/azureAi/04-vision/NOTES.md << 'EOF'
### Lab M8 — Knowledge mining (AI Search)
- Service ai103-samir-search (FREE, swedencentral) ; blob privé documents (6 PDF Margie's Travel)
- Import data → Blob → keyword search → enrichments : key phrases | entities (Persons, Locations) | text from images (tags, categorize) ; ressource Foundry Tools gratuite (≤ 20 docs)
- Mappings : title retrievable/filterable/SORTABLE/searchable ; locations/persons/keyPhrases searchable+filterable ; size/last_modified filterable+sortable
- Advanced : semantic ranker ; schedule Once ; prefix margies-index → data source + index + skillset + indexer
- Search explorer JSON : search, count (@odata.count), select, filter (OData lt)
- App : SearchClient(endpoint, index, AzureKeyCredential(QUERY KEY = lecture seule)) ; search(search_text, select, order_by, include_total_count) ; get_count()
- Clés Search : ADMIN (gestion, écriture) vs QUERY (lecture seule, côté client)
- ✅ Lab M8 OK (07/12) : "flights" → 1 doc (Margies Travel Company Info) ; locations/persons/keyPhrases générés par skills
  NER imparfait : "Accommodation", "Visas" classés comme locations ; count = include_total_count (@odata.count)
