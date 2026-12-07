"""Étape 7 : client asynchrone — requêtes en parallèle vs séquentielles."""
import asyncio
import os
import time
from dotenv import load_dotenv, find_dotenv
from openai import AsyncOpenAI
from azure.identity.aio import DefaultAzureCredential, get_bearer_token_provider

load_dotenv(find_dotenv())
MODEL = os.environ["MODEL_DEPLOYMENT"]

PROMPTS = [
    "Explique l'informatique quantique en 1 phrase.",
    "Résume les avantages de l'I/O asynchrone en 1 phrase.",
    "Définis le machine learning en 1 phrase.",
]

async def main():
    credential = DefaultAzureCredential()   # version async (azure.identity.aio)
    token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
    client = AsyncOpenAI(base_url=os.environ["AZURE_OPENAI_ENDPOINT"], api_key=token_provider)

    async def ask(prompt):
        r = await client.responses.create(model=MODEL, input=prompt, max_output_tokens=60)
        return r.output_text

    await ask("Bonjour")   # échauffement : récupère le jeton une fois (exclu du chrono)

    # A. Séquentiel : l'une après l'autre
    t = time.time()
    for p in PROMPTS:
        await ask(p)
    seq = time.time() - t

    # B. Parallèle : les 3 en même temps
    t = time.time()
    results = await asyncio.gather(*(ask(p) for p in PROMPTS))
    par = time.time() - t

    for p, out in zip(PROMPTS, results):
        print(f"Q : {p}\nR : {out}\n")
    print(f"Séquentiel : {seq:.2f} s")
    print(f"Parallèle  : {par:.2f} s")

    await client.close()
    await credential.close()

asyncio.run(main())
